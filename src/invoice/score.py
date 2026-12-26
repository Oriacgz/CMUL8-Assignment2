"""Score DEV or explicitly authorized frozen predictions without opening scans or source annotations."""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from scipy.optimize import linear_sum_assignment

from .normalize import normalize
from .prediction_bundle import bundle
from .runtime import ROOT, partition
from .references import DEV_FILE, FIELDS, dev_partition, write_jsonl

KNOWN_BAD = {
    ("hmfk0009", "invoice_date", "12315"),
    ("fjvp0060", "amount_due", "1,66667"),
}


def dev_reference_path(path):
    """Reject a held-out path before attempting any file read."""
    if path.stem.casefold() == "test":
        raise argparse.ArgumentTypeError(
            "Refusing test-split references without --allow-test."
        )
    if path.resolve() != DEV_FILE.resolve() or DEV_FILE.is_symlink():
        raise argparse.ArgumentTypeError("Only data/references/dev.jsonl is permitted")
    return DEV_FILE


def iou(a, b):
    left, top = max(a[0], b[0]), max(a[1], b[1])
    right, bottom = min(a[2], b[2]), min(a[3], b[3])
    intersection = max(0, right-left) * max(0, bottom-top)
    area = sum((x2-x1)*(y2-y1) for x1, y1, x2, y2 in (a, b))
    return intersection / (area - intersection)


def location_matches(ref, pred):
    if pred.get("page") != ref["page"] or pred.get("box") is None:
        return False
    w, h = pred["image_width"], pred["image_height"]
    x1, y1, x2, y2 = pred["box"]
    if not (math.isfinite(w) and math.isfinite(h) and
            0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h):
        return False
    # Cross-multiply to compare at a common resolution without rounding pixels.
    def scaled(box, width, height):
        return [v * scale for v, scale in zip(box, (width, height, width, height))]
    return iou(scaled(ref["box"], w, h),
               scaled(pred["box"], ref["image_width"], ref["image_height"])) >= 0.50


def match(refs, preds, joint):
    """Maximum cardinality, independent of prediction order or repeated values."""
    if not refs or not preds:
        return set(), set()
    edges = [[r["normalized_value"] == p["normalized_value"]
              and (not joint or location_matches(r, p)) for p in preds] for r in refs]
    rows, cols = linear_sum_assignment(edges, maximize=True)
    pairs = [(int(i), int(j)) for i, j in zip(rows, cols) if edges[i][j]]
    return {i for i, _ in pairs}, {j for _, j in pairs}


def metrics(counts):
    tp, fp, fn = (counts[k] for k in ("correct", "incorrect", "missed"))
    return dict(correct=tp, incorrect=fp, missed=fn,
                precision=tp/(tp+fp) if tp+fp else 0,
                recall=tp/(tp+fn) if tp+fn else 0,
                f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)


def index_predictions(records, ids, documents=False):
    indexed = defaultdict(list)
    seen = set()
    for row in records:
        doc = row["id"]
        if doc not in ids:
            raise ValueError("Prediction outside DEV references")
        if documents:
            if doc in seen or set(row["fields"]) != set(FIELDS):
                raise ValueError(f"Duplicate document or incorrect fields for {doc}")
            seen.add(doc)
            entries = [dict(field=k, value=v) for k, v in row["fields"].items()]
        else:
            entries = [row]
        for entry in entries:
            field, raw = entry["field"], entry["value"]
            if field not in FIELDS or (raw is not None and not isinstance(raw, str)):
                raise ValueError(f"Invalid prediction for {doc}")
            if raw is None or not raw.strip():
                continue
            value, flags = normalize(field, raw)
            indexed[doc, field].append(dict(entry, normalized_value=value, flags=flags))
    return indexed


def score(documents, proposals, extractions=None):
    ids = {d["id"] for d in documents}
    if len(ids) != len(documents):
        raise ValueError("Repeated reference ID")
    grounded = index_predictions(proposals, ids)
    values = grounded if extractions is None else index_predictions(extractions, ids, True)
    sources = {"value": values, "joint": grounded}
    results, disagreements = summarize(documents, sources)
    filtered = []
    excluded = []
    for doc in documents:
        keep = []
        for ref in doc["references"]:
            key = (doc["id"], ref["field"], ref["raw_text"])
            if key in KNOWN_BAD:
                excluded.append(dict(id=key[0], field=key[1], raw_text=key[2]))
            else:
                keep.append(ref)
        unknown = [f for f in FIELDS if not any(r["field"] == f for r in keep)]
        filtered.append(dict(doc, references=keep, unknown=unknown))
    alternate, _ = summarize(filtered, sources)
    results["excluding_known_bad_references"] = dict(excluded=excluded, **alternate)
    return results, disagreements


def summarize(documents, sources):
    values, grounded = sources["value"], sources["joint"]
    slices = ("ambiguous", "unparseable", "multipage")
    buckets = {key: {mode: {f: Counter() for f in FIELDS} for mode in sources}
               for key in ("all", *slices)}
    unknown = {f: Counter(documents=0, value_predictions=0, joint_predictions=0) for f in FIELDS}
    flags = Counter()
    flag_hits = {mode: Counter() for mode in sources}
    disagreements = []
    for doc in documents:
        doc_id = doc["id"]
        by_field = defaultdict(list)
        for r in doc["references"]:
            by_field[r["field"]].append(r)
            flags.update(r["flags"])
        if set(by_field) != set(FIELDS) - set(doc["unknown"]) or set(doc["unknown"]) - set(FIELDS):
            raise ValueError(f"Inconsistent field coverage for {doc_id}")
        issues = []
        for field in FIELDS:
            refs = by_field[field]
            key = doc_id, field
            if not refs:
                unknown[field].update(documents=1, value_predictions=len(values[key]),
                                      joint_predictions=len(grounded[key]))
                continue
            groups = ["all"]
            if doc["page_count"] > 1:
                groups.append("multipage")
            for flag in ("ambiguous", "unparseable"):
                if any(flag in r["flags"] for r in refs):
                    groups.append(flag)
            for mode, source in sources.items():
                preds = source[key]
                matched, used = match(refs, preds, mode == "joint")
                for i in matched:
                    flag_hits[mode].update(refs[i]["flags"])
                for group in groups:
                    buckets[group][mode][field].update(correct=len(matched),
                        incorrect=len(preds)-len(used), missed=len(refs)-len(matched))
                if len(matched) != len(refs) or len(used) != len(preds):
                    issues.append(dict(field=field, metric=mode,
                        missed=[r for i, r in enumerate(refs) if i not in matched],
                        incorrect=[p for j, p in enumerate(preds) if j not in used]))
        if issues:
            disagreements.append(dict(id=doc_id, disagreements=issues))

    reports = {}
    for group, modes in buckets.items():
        reports[group] = {
            mode: dict(per_field={field: metrics(c) for field, c in counts.items()},
                       micro=metrics(sum(counts.values(), Counter())))
            for mode, counts in modes.items()
        }
    flagged = {}
    for flag in ("ambiguous", "unparseable", "out_of_observed_range",
                 "multiple_periods", "trailing_letters", "literal_none"):
        flagged[flag] = dict(references=flags[flag],
                             **{m+"_matched": hits[flag] for m, hits in flag_hits.items()})
    results = dict(documents=len(documents), multipage_documents=sum(
        d["page_count"] > 1 for d in documents), documents_with_disagreements=len(disagreements),
        value_source="proposals" if values is grounded else "extractions",
        unknown=unknown, unknown_total=sum(v["documents"] for v in unknown.values()),
        reference_flags=flagged, **reports)
    return results, disagreements


def read_jsonl(path):
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def evaluate(docs, proposals, extractions, output, split):
    result, issues = score(docs, proposals, extractions)
    result["split"] = split
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    write_jsonl(output / "disagreements.jsonl", issues)
    print(json.dumps({m: report["micro"] for m, report in result["all"].items()}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--references", type=lambda p: dev_reference_path(Path(p)))
    parser.add_argument("--proposals", type=Path)
    parser.add_argument("--extractions", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--allow-test", action="store_true")
    parser.add_argument("--predictions-hash")
    args = parser.parse_args()
    if args.allow_test:
        if not args.predictions_hash or any((args.references, args.proposals, args.extractions, args.output)):
            parser.error("--allow-test requires --predictions-hash and fixed paths only")
        split = partition("test")
        ids = split.pop("ids")
        digest, sets = bundle(ROOT / "artifacts/test", ids, requested=args.predictions_hash)
        split["predictions_sha256"] = digest
        source = ROOT / "data/references/test.jsonl"
        if source.resolve() != source:
            parser.error("Refusing redirected references")
        docs = list(read_jsonl(source))
        if sorted(d["id"] for d in docs) != sorted(ids):
            parser.error("TEST reference inventory mismatch")
        for name, (rows, proposals) in sets.items():
            evaluate(docs, proposals, rows, ROOT / "reports/test" / name, split)
        return
    if args.predictions_hash is not None or not args.proposals or not args.output:
        parser.error("DEV requires --proposals and --output without --predictions-hash")
    split = dev_partition()
    docs = list(read_jsonl(dev_reference_path(args.references or DEV_FILE)))
    if sorted(d["id"] for d in docs) != sorted(split.pop("ids")):
        raise ValueError("References must cover the exact frozen DEV inventory")
    extractions = read_jsonl(args.extractions) if args.extractions else None
    evaluate(docs, read_jsonl(args.proposals), extractions, args.output, split)


if __name__ == "__main__":
    main()

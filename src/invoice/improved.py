"""Offline improved-v1 ranking and optional improved-v2 filtering on frozen DEV OCR."""
import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from itertools import groupby
from math import exp, hypot
from time import perf_counter

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold

from .baseline import OCR, candidates, span
from .normalize import normalize_date, normalize
from .runtime import ROOT, FIELDS, dev_partition, write_jsonl

VERSION = "improved-v1"
FILTERED = "improved-v2"
RULE = dict(k=1, minimum=.25, page_one=True)
OUT = ROOT / "artifacts/dev/improved"
REPORT = ROOT / "reports/dev/improved"
AMOUNT = re.compile(r"\$?[+-]?(?:\d[\d,.]*|\.\d+)(?:CR|T)?", re.I)
IDENTIFIER = re.compile(r"#?[A-Za-z0-9][A-Za-z0-9./_-]*")
TYPES = {"date": ("invoice_date",), "amount": ("total_amount", "amount_due"),
         "id": ("invoice_number", "purchase_order_number")}


def load_pages(doc_id, split):
    doc = json.loads((OCR / f"{doc_id}.json").read_bytes())
    pages = doc["pages"]
    if doc["id"] != doc_id or split != doc["split"] or split["partition"] != "dev":
        raise ValueError("Unexpected OCR provenance")
    if (doc["status"] != "completed" or not pages or
            [p["page"] for p in pages] != list(range(1, doc["page_count"] + 1))):
        raise ValueError("Incomplete OCR")
    return pages


def typed_values(parts):
    """Retain alternative types and word boundaries, independent of labels."""
    raw = " ".join(parts).strip(" :;|")
    compact = "".join(raw.split())
    if compact.upper() == "NONE":
        yield "id", raw
    if not re.search(r"\d", compact):
        return
    if "unparseable" not in normalize_date(raw)[1]:
        yield "date", raw
    if AMOUNT.fullmatch(compact):
        yield "amount", raw
    if IDENTIFIER.fullmatch(compact) and all(
            len(p) <= 4 or not p.isalpha() for p in parts):
        yield "id", raw


def generate(doc_id, page):
    """Try 1â€“5 adjacent words (including split date separators) on each OCR line."""
    index = 0
    for _, words in groupby(page["words"], lambda w: w["line"]):
        line = list(words)
        for i in range(len(line)):
            for j in range(i, min(i + 5, len(line))):
                if j > i:
                    x, y, _, b = line[j]["box"]
                    if x - line[j-1]["box"][2] > 1.5 * (b-y):
                        break
                chunk = line[i:j+1]
                for kind, value in typed_values([w["text"] for w in chunk]):
                    for field in TYPES[kind]:
                        index += 1
                        yield dict(id=doc_id, field=field, value=value, page=page["page"],
                                   box=span(chunk), image_width=page["image_width"],
                                   image_height=page["image_height"], rule_version=VERSION,
                                   proposal_id=f"{VERSION}-{doc_id}-p{page['page']}-{index}",
                                   ocr_confidence=round(sum(w["confidence"] for w in chunk)/len(chunk), 3))


def padded(p, factor):
    """OCR boxes hug glyphs. Expand by a fraction of text height and clip."""
    x, y, r, b = p["box"]
    pad = round((b-y) * factor)
    return dict(p, box=[max(0, x-pad), max(0, y-pad), min(p["image_width"], r+pad),
                        min(p["image_height"], b+pad)])


def features(p, anchors):
    field, raw = p["field"], p["value"]
    x, y, r, b = p["box"]
    w, h = p["image_width"], p["image_height"]
    money = field in ("total_amount", "amount_due")
    identifier = field.endswith("_number")
    text = "".join(raw.split())
    right = below = nearby = other = related = 0.
    for label, phrase, (l, t, a, d) in anchors:
        if x < a and r > l and y < d and b > t:
            continue
        dy = abs((y+b-t-d)/2)
        dx = max(l-r, x-a, 0)
        proximity = exp(-hypot(dx/w, dy/h)*6)
        same = x >= a and dy <= max(b-y, d-t)*.8
        under = y >= d and dx < w*.06
        across = exp(-max(0, x-a)/w*3) if same else 0.
        down = exp(-((y-d)/h*22 + dx/w*10)) if under else 0.
        if label == field:
            right, below = max(right, across), max(below, down)
            nearby = max(nearby, proximity)
        elif money and label in ("total_amount", "amount_due"):
            related = max(related, across, down)
        else:
            other = max(other, across, down)
    cents = bool(re.search(r"\.\d{2}(?:CR|T)?$", text, re.I))
    fmt = (float(cents) + .4*("$" in text) if money else
           float((4 <= len(text) <= 14 and not cents and text.count("/") < 2)
                 or text.upper() == "NONE") if identifier else 1.)
    return (right, below, nearby, related, other, fmt, r/w, b/h if money else 1-y/h,
            float(p["page"] == 1), max(0, p["ocr_confidence"])/100,
            float(" " in raw and identifier), float(cents), float("$" in text),
            min(len(text), 20)/20, min(1., (b-y)*65/h), float(text.isdigit()))


def hand_score(p, f):
    right, below, near, related, other, fmt, x, position, first, conf, merged = f[:11]
    money = p["field"] in ("total_amount", "amount_due")
    z = (4*right + 3.5*below + 1.5*near + 2*related - other + 2.5*fmt +
         (1.5 if money else .4)*x + 2*position + 4*first + conf - 1.6*merged - 10)
    return 1/(1+exp(-z))


def featured(doc_id, page):
    anchors, _ = candidates(page)
    for p in generate(doc_id, page):
        yield p, features(p, anchors)


def winners(rows):
    """Highest confidence per field, then earliest page and OCR order on ties."""
    best = {}
    for p in rows:
        field = p["field"]
        if field not in best or p["confidence"] > best[field]["confidence"]:
            best[field] = p
    return best


def extraction(doc_id, best):
    return dict(id=doc_id, filename=f"{doc_id}.pdf",
                fileurl=f"https://www.industrydocuments.ucsf.edu/docs/{doc_id}",
                fields={f: best[f]["value"] if f in best else None for f in FIELDS})


def design(ids, split, docs, rows, features):
    """Use only the frozen DEV partition. Unknown fields get no training label."""
    if sorted(d["id"] for d in docs) != sorted(ids):
        raise ValueError("Reference inventory mismatch")
    partition = json.loads(subprocess.check_output([sys.executable, str(ROOT / "scripts/validate_split.py"),
                           "--partition", "dev", "--dev-groups"]))
    if partition["ids"] != ids or partition["manifest_sha256"] != split["manifest_sha256"]:
        raise ValueError("Fold inventory or split hash mismatch")
    groups = partition["groups"]
    truth = defaultdict(set)
    for d in docs:
        for r in d["references"]:
            truth[d["id"], r["field"]].add(r["normalized_value"])
    X = np.asarray(features)
    labels = np.array([int(normalize(p["field"], p["value"])[0] in truth[p["id"], p["field"]])
                       if (p["id"], p["field"]) in truth else -1 for p in rows])
    folds = {}
    for n, (_, valid) in enumerate(GroupKFold(5).split(ids, groups=[groups[i] for i in ids])):
        folds.update({ids[j]: n for j in valid})
    fold = np.array([folds[p["id"]] for p in rows])
    fields = np.array([p["field"] for p in rows])
    return X, labels, fold, fields, folds


def cross_fit(matrix, weight=None):
    """Predict each document with a model trained outside its entire group."""
    X, labels, fold, fields, _ = matrix
    models = {}
    prob = np.full(len(labels), np.nan)
    for n in range(5):
        for field in FIELDS:
            train = (fold != n) & (fields == field) & (labels >= 0)
            valid = (fold == n) & (fields == field)
            model = LogisticRegression(class_weight=weight, max_iter=1000)
            model.fit(X[train], labels[train])
            models[f"{n}:{field}"] = dict(intercept=model.intercept_[0].item(),
                                          weights=model.coef_[0].tolist())
            if not valid.any():
                continue
            prob[valid] = model.predict_proba(X[valid])[:, 1]
    if not np.isfinite(prob).all():
        raise ValueError("Non-finite or missing out-of-fold score")
    return prob, models


def filter_candidates(rows, *, k, minimum, page_one):
    """Filter one PDF independently per field, preserving occurrence identity."""
    by_field = defaultdict(list)
    for p in rows:
        if p["confidence"] >= minimum:
            by_field[p["field"]].append(p)
    for field in FIELDS:
        eligible = by_field[field]
        if page_one:
            eligible = [p for p in eligible if p["page"] == 1] or eligible
        # Stable sort retains original page and OCR order for tied scores.
        yield from sorted(eligible, key=lambda p: -p["confidence"])[:k]


def archive_row(p):
    """Keep the original ranker's identifier as the stable occurrence key."""
    row = dict(p, record_type="candidate")
    row["candidate_id"] = row.pop("proposal_id")
    return row


def proposals_v2(rows):
    for p in filter_candidates(rows, **RULE):
        yield dict(p, rule_version=FILTERED, candidate_id=p["proposal_id"],
                   proposal_id=p["proposal_id"].replace(VERSION, FILTERED, 1))


def main():
    from .references import DEV_FILE
    from .score import read_jsonl
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=(VERSION, FILTERED), default=VERSION)
    version = parser.parse_args().version
    out = OUT.parent / FILTERED if version == FILTERED else OUT
    split = dev_partition()
    ids = split.pop("ids")
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    start = perf_counter()
    rows, vectors, errors = [], [], []
    pages = 0
    for key in ids:
        try:
            packet = load_pages(key, split)
            items = [item for page in packet for item in featured(key, page)]
            for p, f in items:
                rows.append(p)
                vectors.append(f)
            pages += len(packet)
        except Exception as exc:
            errors.append(dict(id=key, error=f"{type(exc).__name__}: {exc}"))
    write_jsonl(out / "errors.jsonl", errors)
    matrix = design(ids, split, list(read_jsonl(DEV_FILE)), rows, vectors)
    probabilities, models = cross_fit(matrix)
    grouped = defaultdict(list)
    for p, q in zip(rows, probabilities, strict=True):
        grouped[p["id"]].append(dict(padded(p, .2), confidence=float(q)))
    if version == FILTERED:
        write_jsonl(out / "candidates_archive.jsonl",
                    (archive_row(p) for i in ids for p in grouped[i]))
        grouped = {i: list(proposals_v2(grouped[i])) for i in ids}
    best = {i: winners(grouped[i]) for i in ids}
    write_jsonl(out / "extractions.jsonl", (extraction(i, best[i]) for i in ids))
    write_jsonl(out / "proposals.jsonl", (p for i in ids for p in grouped[i]))
    if version == VERSION:
        write_jsonl(out / "selected.jsonl", (p for i in ids for p in best[i].values()))
    summary = dict(rule_version=version, split=split, started=started, cpu_only=True,
                   attempted=len(ids), completed=len(ids)-len(errors), failed=len(errors),
                   pages=pages, proposals=sum(len(grouped[i]) for i in ids),
                   elapsed_seconds=round(perf_counter()-start, 4),
                   sklearn=sklearn.__version__, padding=.2, method="5-fold grouped out-of-fold logistic",
                   folds=matrix[-1], models=models)
    if version == FILTERED:
        summary.update(candidates=len(rows), filter_rule=RULE, ranker_version=VERSION)
    (out / "run.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    print({k: v for k, v in summary.items() if k not in ("models", "folds")})
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())

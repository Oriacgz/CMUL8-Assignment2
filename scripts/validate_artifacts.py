"""Validate DEV contracts and the four frozen TEST prediction files."""
import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from invoice.label_studio_import import PREFIX, TASKS, build, pixels
from invoice.references import DEV_FILE, FIELDS, ROOT, dev_partition
from invoice.runtime import partition
from invoice.review_changes import CHANGES, EXPORT, diff_tasks, regions

KINDS = ("extraction", "proposal", "reference", "task", "annotation", "change", "candidate")
DEV = ROOT / "artifacts/dev"
TEST_PREDICTIONS = {
    ROOT / "artifacts/test" / method / f"{kind}s.jsonl": kind
    for method in ("baseline", "final") for kind in ("extraction", "proposal")
}
KEYS = dict(extraction="id", proposal="proposal_id", reference="id",
            annotation="id", change="change_id", candidate="candidate_id")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_fields(schema):
    if isinstance(schema, list):
        for sub in schema:
            check_fields(sub)
    if isinstance(schema, dict):
        if "enum" in schema and "accepted" not in schema["enum"]:
            require(set(schema["enum"]) == set(FIELDS), "Field enum differs from chosen_fields.json")
        for sub in schema.values():
            check_fields(sub)


@lru_cache
def validator(kind):
    schema = json.loads((ROOT/"schemas"/f"{kind}.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    check_fields(schema)
    if kind == "extraction":
        fields = schema["properties"]["fields"]
        require(set(fields["properties"]) == set(fields["required"]) == set(FIELDS),
                "Extraction keys differ from chosen_fields.json")
    return Draft202012Validator(schema, format_checker=FormatChecker())


def bounds(box, size=None):
    x, y, r, b = box
    require(0 <= x < r and 0 <= y < b, f"invalid corner order {box}")
    if size:
        require(r <= size[0] and b <= size[1], f"box {box} outside {size}")


def doc_id(row):
    return row.get("document_id", row.get("id"))


def validate_record(kind, row):
    """Structural rules plus comparisons outside standard JSON Schema."""
    errors = [f"{e.json_path}: {e.message}" for e in validator(kind).iter_errors(row)]
    require(not errors, " | ".join(errors))
    if kind in ("proposal", "candidate"):
        require(row.get("id", doc_id(row)) == doc_id(row), "document ID aliases disagree")
        size = row["image_width"], row["image_height"]
        bounds(row["box"], size)
        if "anchor_box" in row:
            bounds(row["anchor_box"], size)
    elif kind == "reference":
        known = {r["field"] for r in row["references"]}
        require(set(row["unknown"]) == set(FIELDS)-known, "unknown fields disagree with labels")
        for ref in row["references"]:
            require(ref["page"] <= row["page_count"], "reference page outside document")
            bounds(ref["box"], (ref["image_width"], ref["image_height"]))
    elif kind in ("task", "annotation"):
        items = row["predictions"][0]["result"] if kind == "task" else row["result"]
        if items:
            size = items[0]["original_width"], items[0]["original_height"]
            for item in items:
                require((item["original_width"], item["original_height"]) == size, "mixed page sizes")
                v = item["value"]
                if "x" in v:
                    require(v["x"]+v["width"] <= 100.000001 and
                            v["y"]+v["height"] <= 100.000001, "rectangle outside page")
                    bounds(pixels(v, *size), size)
            paired = list(regions(items, size, original=kind == "task"))
            require(all(p["value"] is not None for p in paired), "missing region text")
    elif kind == "change":
        for side in ("before_box", "after_box"):
            if row[side] is not None:
                bounds(row[side])
        if row["action"] not in ("added", "rejected"):
            value = row["before_value"] != row["after_value"]
            box = row["before_box"] != row["after_box"]
            expected = {(False, False): "accepted", (True, False): "value_corrected",
                        (False, True): "box_corrected", (True, True): "value_and_box_corrected"}
            require(row["action"] == expected[value, box], "action inconsistent with before/after")


def strict_json(text):
    def invalid(token):
        raise ValueError(f"invalid numeric literal {token}")
    return json.loads(text, parse_constant=invalid)


def records(path, error):
    if path.suffix.lower() == ".jsonl":
        with path.open(encoding="utf-8-sig") as stream:
            for n, line in enumerate(stream, 1):
                try:
                    yield str(n), strict_json(line)
                except ValueError as exc:
                    error(f"{path}:{n}: {exc}")
    else:
        data = strict_json(path.read_text(encoding="utf-8-sig"))
        if isinstance(data, list):
            for n, row in enumerate(data):
                yield f"$[{n}]", row
        else:
            yield "$", data


class Audit:
    def __init__(self):
        split = dev_partition()
        self.ids = set(split.pop("ids"))
        self.split = split
        self.errors = 0
        self.pages = {}
        self.test_ids = None

    def error(self, message):
        self.errors += 1
        print(f"ERROR {message}", file=sys.stderr)

    def load(self, kind, path, cross=None):
        """JSONL locations are one-based lines. JSON arrays use JSON paths."""
        original = path.absolute()
        path = path.resolve()
        label = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        require(path.suffix.lower() in (".json", ".jsonl"), "Expected JSON or JSONL")
        held_out = original in TEST_PREDICTIONS
        if held_out:
            require(path == original and TEST_PREDICTIONS[path] == kind,
                    "Expected unredirected TEST prediction and matching kind")
            if self.test_ids is None:
                self.test_ids = set(partition("test")["ids"])
            ids = self.test_ids
        else:
            require(not any(part.lower() in ("test", "test.jsonl", "test.json", ".label-studio-data")
                            for part in path.parts), "DEV inputs only")
            ids = self.ids
        before = self.errors
        result = {}
        for loc, item in records(path, self.error):
            where = f"{label}:{loc}"
            wrapped = kind == "annotation" and isinstance(item, dict) and "annotations" in item
            if wrapped:
                if item.get("data", {}).get("document_id") not in self.ids:
                    self.error(f"{where}: not a DEV task")
                    continue
                rows = item["annotations"]
            else:
                rows = [item]
            for index, row in enumerate(rows):
                place = f"{where}.annotations[{index}]" if wrapped else where
                try:
                    validate_record(kind, row)
                    if kind == "task":
                        key = row["data"]["task_id"]
                    else:
                        key = row[KEYS[kind]]
                    require(key not in result, f"duplicate {key}")
                    if kind != "annotation":
                        doc = doc_id(row["data"] if kind == "task" else row)
                        require(doc in ids, f"unknown {'TEST' if held_out else 'DEV'} document {doc}")
                    if wrapped:
                        require(row["task"] == item["id"], "wrong annotation task")
                    if cross:
                        cross(row)
                    result[key] = row
                except (KeyError, ValueError, TypeError, IndexError) as exc:
                    self.error(f"{place}: {exc}")
        if held_out and kind == "extraction":
            self.coverage(str(label), result, ids)
        if not result and self.errors == before:
            self.error(f"{label}: no records")
        print(f"{'PASS' if self.errors == before else 'FAIL'} {label.as_posix()}  {len(result)} {kind}")
        return result

    def coverage(self, name, actual, expected):
        missing, extra = set(expected)-set(actual), set(actual)-set(expected)
        if missing or extra:
            self.error(f"{name}: missing={len(missing)} extra={len(extra)} "
                       f"examples={sorted(missing | extra)[:4]}")

    def inventory(self):
        for doc in sorted(self.ids):
            data = json.loads((DEV/"ocr"/f"{doc}.json").read_bytes())
            require(data["id"] == doc and data["split"] == self.split, f"OCR provenance {doc}")
            pages = data["pages"]
            require([p["page"] for p in pages] == list(range(1, data["page_count"]+1)),
                    f"OCR page inventory {doc}")
            self.pages[doc] = {p["page"]: (p["image_width"], p["image_height"]) for p in pages}
        print(f"PASS frozen DEV inventory: {len(self.pages)} documents, "
              f"{sum(map(len, self.pages.values()))} OCR page dimensions")

    def page(self, p):
        size = self.pages[doc_id(p)].get(p["page"])
        require(size == (p["image_width"], p["image_height"]), "wrong page or dimensions")

    def reference(self, row):
        require(len(self.pages[row["id"]]) == row["page_count"], "wrong reference page count")
        # References have their own raster. Compare coordinates in that frame,
        # as the scorer rescales to a common resolution before computing IoU.
        dimensions = {}
        for ref in row["references"]:
            size = ref["image_width"], ref["image_height"]
            require(dimensions.setdefault(ref["page"], size) == size,
                    "inconsistent reference dimensions on one page")
        for n, size in dimensions.items():
            if size != self.pages[row["id"]][n]:
                print(f"INFO {row['id']} p{n}: reference {size}, OCR {self.pages[row['id']][n]}")

    def all(self):
        self.validate_dev()
        for path, kind in TEST_PREDICTIONS.items():
            self.load(kind, path)
        if not self.errors:
            print("PASS cross-file coverage, fields, geometry, candidate, task and review links")

    def validate_dev(self):
        self.inventory()
        refs = self.load("reference", DEV_FILE, self.reference)
        self.coverage("references", refs, self.ids)
        proposal_ids = set()
        for folder in ("baseline", "improved", "improved-v2"):
            base = DEV/folder
            run = json.loads((base/"run.json").read_bytes())
            require(run["split"] == self.split and run["attempted"] == len(self.ids),
                    f"{base}: run inventory mismatch")
            extracts = self.load("extraction", base/"extractions.jsonl")
            self.coverage(folder, extracts, self.ids)

            def proposal(row):
                self.page(row)
                require(row.get("rule_version", row.get("model_version")) == run["rule_version"],
                        "proposal version differs from run")
                require(row["proposal_id"] not in proposal_ids, "proposal ID reused across runs")

            proposals = self.load("proposal", base/"proposals.jsonl", proposal)
            proposal_ids.update(proposals)
            if len(proposals) != run["proposals"]:
                self.error(f"{folder}: expected {run['proposals']} proposals, found {len(proposals)}")
            values = {(doc_id(p), p["field"], p["value"]) for p in proposals.values()}
            for doc, record in extracts.items():
                for field, value in record["fields"].items():
                    if value is not None and (doc, field, value) not in values:
                        self.error(f"{folder}/{doc}: no proposal for extracted {field}")
            if folder == "improved":
                v1 = proposals

                def selected(row):
                    require(v1.get(row["proposal_id"]) == row, "selected proposal differs from pool")
                winners = self.load("proposal", base/"selected.jsonl", selected)
                expected_values = {(doc, f, v) for doc, rec in extracts.items()
                                   for f, v in rec["fields"].items() if v is not None}
                actual = {(doc_id(p), p["field"], p["value"]) for p in winners.values()}
                if len(actual) != len(winners) or actual != expected_values:
                    self.error("selected proposals differ from improved-v1 extractions")
        base = DEV/"improved-v2"

        def candidate(row):
            self.page(row)
            expected = v1.get(row["candidate_id"])
            require(expected and row ==
                    {**{k: v for k, v in expected.items() if k != "proposal_id"},
                     "candidate_id": expected["proposal_id"], "record_type": "candidate"},
                    "archive differs from v1")

        archive = self.load("candidate", base/"candidates_archive.jsonl", candidate)
        self.coverage("archive", archive, v1)
        for pid, p in proposals.items():
            src = archive.get(p.get("candidate_id"))
            if not src or any(p.get(k) != v for k, v in src.items()
                              if k not in ("rule_version", "record_type")):
                self.error(f"v2 proposal {pid}: invalid candidate link")
        expected = {t["data"]["task_id"]: t for t in build(list(proposals.values()), render=False)}

        def task(row):
            data = row["data"]
            require(data["image"] == PREFIX+data["task_id"]+".png", "incorrect task image")
            require(row == expected.get(data["task_id"]), "task differs from v2 page or results")

        tasks = self.load("task", TASKS, task)
        self.coverage("task inventory", tasks, expected)
        self.load("annotation", EXPORT)
        if self.errors:
            self.load("change", CHANGES)
            return
        export = json.loads(EXPORT.read_bytes())
        require(len({t["id"] for t in export}) == len(export), "duplicate exported task ID")
        derived = diff_tasks(list(tasks.values()), export, self.ids)
        by_change = {c["change_id"]: c for c in derived}

        def change(c):
            require(c == by_change.get(c["change_id"]), "change differs from linked task or submission")
            for side in ("before_box", "after_box"):
                if c[side] is not None:
                    bounds(c[side], self.pages[c["document_id"]][c["page"]])

        saved = self.load("change", CHANGES, change)
        self.coverage("review changes", saved, by_change)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("kind", choices=KINDS, nargs="?")
    parser.add_argument("path", type=Path, nargs="?")
    args = parser.parse_args()
    if args.all and (args.kind or args.path) or not args.all and not (args.kind and args.path):
        parser.error("Use --all or KIND PATH")
    audit = Audit()
    try:
        if args.all:
            audit.all()
        else:
            audit.load(args.kind, args.path)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        audit.error(str(exc))
    print(f"{audit.errors} error(s)")
    return int(bool(audit.errors))


if __name__ == "__main__":
    raise SystemExit(main())

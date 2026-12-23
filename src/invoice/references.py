"""Convert first-page DEV annotations without enumerating the source directory."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from .normalize import normalize

ROOT = Path(__file__).resolve().parents[2]
DEV_FILE = ROOT / "data/references/dev.jsonl"
CHOICES = json.loads((ROOT / "artifacts/chosen_fields.json").read_text(encoding="utf8"))
LABELS = {x["dataset_label"]: x["name"] for x in CHOICES["chosen_fields"]}
FIELDS = tuple(LABELS.values())


def dev_partition():
    output = subprocess.check_output([
        sys.executable, str(ROOT / "scripts/validate_split.py"), "--partition", "dev"
    ], cwd=ROOT)
    split = json.loads(output)
    if split["partition"] != "dev" or len(set(split["ids"])) != 200 or len(split["ids"]) != 200:
        raise ValueError("Expected 200 distinct committed DEV IDs")
    return split


def convert(doc_id, annotation, pages):
    dims = annotation["image_dims"]
    height, width, *_ = json.loads(dims) if isinstance(dims, str) else dims
    refs = []
    known = set()
    for item in annotation["Fields"]:
        value = item["value"]
        field = LABELS.get(value["label"].casefold())
        if field is None:
            continue
        raw = value["tag"]
        normalized, flags = normalize(field, raw)
        box = [value["bbox"][k] for k in ("xmin", "ymin", "xmax", "ymax")]
        x1, y1, x2, y2 = box
        if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
            raise ValueError(f"Invalid reference box for {doc_id} {field}")
        refs.append(dict(field=field, raw_text=raw, normalized_value=normalized,
                         flags=flags, page=1, box=box, image_width=width, image_height=height))
        known.add(field)
    return dict(id=doc_id, page_count=pages, references=refs,
                unknown=[field for field in FIELDS if field not in known])


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8", newline="\n") as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=stream)


def main():
    import pymupdf

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", type=Path, required=True)
    args = parser.parse_args()
    split = dev_partition()
    rows = []
    for doc_id in split["ids"]:
        path = args.annotations / f"{doc_id}.json"
        if path.is_symlink():
            raise ValueError(f"Unexpected annotation symlink for {doc_id}")
        annotation = json.loads(path.read_text(encoding="utf-8-sig"))
        with pymupdf.open(ROOT / "data/raw" / f"{doc_id}.pdf") as pdf:
            rows.append(convert(doc_id, annotation, len(pdf)))
    write_jsonl(DEV_FILE, rows)
    print(json.dumps(dict(documents=len(rows), references=sum(len(r["references"]) for r in rows),
                          unknown=sum(len(r["unknown"]) for r in rows),
                          multipage=sum(r["page_count"] > 1 for r in rows))))


if __name__ == "__main__":
    main()

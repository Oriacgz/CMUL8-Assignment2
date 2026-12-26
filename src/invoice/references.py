"""Convert first-page DEV annotations without enumerating the source directory."""
import argparse
import json
from pathlib import Path

from .normalize import normalize
from .runtime import ROOT, LABELS, FIELDS, CHOICES, dev_partition, write_jsonl

DEV_FILE = ROOT / "data/references/dev.jsonl"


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

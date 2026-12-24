"""Render DEV pages and create or verify the immutable Label Studio import."""
import json
from collections import defaultdict

import pymupdf

from .references import FIELDS, ROOT, dev_partition
from .score import read_jsonl

VERSION = "improved-v2"
SOURCE = ROOT / "artifacts/dev" / VERSION
OUTPUT = ROOT / "artifacts/dev/label_studio"
TASKS = OUTPUT / "tasks.json"
PAGES = ROOT / "data/work/pages"
PREFIX = "/data/local-files/?d=pages/"


def load_proposals(split):
    run = json.loads((SOURCE / "run.json").read_bytes())
    if run["split"] != {k: split[k] for k in ("partition", "manifest_sha256", "manifest_commit")}:
        raise ValueError("Wrong split provenance")
    rows = list(read_jsonl(SOURCE / "proposals.jsonl"))
    if len(rows) != run["proposals"] or len({p["proposal_id"] for p in rows}) != len(rows):
        raise ValueError("Incomplete or duplicate proposals")
    for p in rows:
        if (p["id"] not in split["ids"] or p["rule_version"] != VERSION or
                p["field"] not in FIELDS or p["page"] < 1):
            raise ValueError("Invalid DEV proposal")
    return rows


def percent(box, w, h):
    x, y, r, b = box
    if not (0 <= x < r <= w and 0 <= y < b <= h):
        raise ValueError("Invalid pixel rectangle")
    return dict(x=100*x/w, y=100*y/h, width=100*(r-x)/w, height=100*(b-y)/h)


def pixels(value, w, h):
    x, y = value["x"], value["y"]
    return [round(x*w/100), round(y*h/100), round((x+value["width"])*w/100),
            round((y+value["height"])*h/100)]


def results(p):
    w, h = p["image_width"], p["image_height"]
    common = dict(id=p["proposal_id"], to_name="image", original_width=w,
                  original_height=h, image_rotation=0,
                  meta={k: p[k] for k in ("proposal_id", "candidate_id", "confidence")})
    yield dict(common, from_name="field", type="rectanglelabels",
               value=dict(**percent(p["box"], w, h), rotation=0, rectanglelabels=[p["field"]]))
    yield dict(common, from_name="value", type="textarea", value={"text": [p["value"]]})


def build(rows, render=True):
    groups = defaultdict(list)
    for p in rows:
        groups[p["id"], p["page"]].append(p)
    for (doc, page), proposals in sorted(groups.items()):
        key = f"{doc}_p{page}"
        filename = key + ".png"
        if render:
            with pymupdf.open(ROOT / "data/raw" / f"{doc}.pdf") as pdf:
                pix = pdf[page-1].get_pixmap(dpi=200, colorspace=pymupdf.csGRAY,
                                              alpha=False, annots=False)
                if any((p["image_width"], p["image_height"]) != (pix.width, pix.height)
                       for p in proposals):
                    raise ValueError(f"Image dimensions differ for {key}")
                pix.save(str(PAGES / filename))
        data = dict(task_id=key, document_id=doc, page=page, image=PREFIX+filename)
        prediction = dict(model_version=VERSION, result=[r for p in proposals for r in results(p)])
        yield dict(data=data, predictions=[prediction])


def save_once(path, tasks):
    encoded = (json.dumps(tasks, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    if path.exists():
        if json.loads(path.read_bytes()) != tasks:
            raise ValueError(f"Refusing to overwrite original import {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encoded)


def main():
    rows = load_proposals(dev_partition())
    PAGES.mkdir(parents=True, exist_ok=True)
    tasks = list(build(rows))
    save_once(TASKS, tasks)
    print(f"{len(tasks)} tasks, {len(rows)} regions, {len({p['id'] for p in rows})} DEV PDFs")


if __name__ == "__main__":
    main()

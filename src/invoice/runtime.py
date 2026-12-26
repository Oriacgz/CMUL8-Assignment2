import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHOICES = json.loads((ROOT / "artifacts/chosen_fields.json").read_text(encoding="utf8"))
LABELS = {x["dataset_label"]: x["name"] for x in CHOICES["chosen_fields"]}
FIELDS = tuple(LABELS.values())


def partition(name):
    output = subprocess.check_output([
        sys.executable, str(ROOT / "scripts/validate_split.py"), "--partition", name
    ], cwd=ROOT)
    split = json.loads(output)
    count = {"dev": 200, "test": 150}[name]
    if split["partition"] != name or len(set(split["ids"])) != count or len(split["ids"]) != count:
        raise ValueError("Invalid frozen partition")
    return split


def dev_partition():
    return partition("dev")


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8", newline="\n") as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=stream)

FEATURES = ["right", "below", "nearby", "related", "other", "format", "right_edge",
            "vertical_position", "page_one", "ocr_confidence", "identifier_space",
            "cents", "dollar", "length", "height", "digits"]
MODEL = ROOT / "artifacts/final/model.json"

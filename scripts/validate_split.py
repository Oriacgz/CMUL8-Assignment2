"""Check the pre-split inventory and serve one partition to a separate process."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "data/split.json"
SHA256 = "89252b3a45efdb679dffc8385fd492a7e7db50e0c15ea9d6ffc92b026ec63686"


def validate(split, ids, groups):
    if set(split) != {"seed", "dev", "test"} or split["seed"] != 20261223:
        raise ValueError("Unexpected fields or seed")
    if len(ids) != 350 or len(set(ids)) != 350:
        raise ValueError("Expected 350 unique inventory IDs")
    for key, size in (("dev", 200), ("test", 150)):
        names = split[key]
        if not isinstance(names, list) or len(names) != size or len(set(names)) != size:
            raise ValueError(f"Expected {size} unique {key} IDs")
    dev, test = set(split["dev"]), set(split["test"])
    if dev & test or dev | test != set(ids):
        raise ValueError("Overlap or incomplete inventory coverage")
    if sorted(x for g in groups for x in g) != sorted(ids):
        raise ValueError("Group inventory mismatch")
    if any(not g or (set(g) & dev and set(g) & test) for g in groups):
        raise ValueError("Empty or split duplicate group")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def check(committed=True):
    raw = (ROOT / MANIFEST).read_bytes()
    split = json.loads(raw)
    ids = (ROOT / "data/invoice-ids.txt").read_text(encoding="utf-8-sig").split()
    groups = json.loads((ROOT / "artifacts/duplicates/final_groups.json").read_text())
    validate(split, ids, groups)
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Manifest differs from the frozen SHA-256")
    if committed and git("show", "HEAD:" + MANIFEST) != raw:
        raise ValueError("Manifest differs from committed version")
    return split


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--partition", choices=["dev", "test"])
    args = parser.parse_args()
    split = check()
    commit = git("log", "-1", "--format=%H", "--", MANIFEST).decode().strip()
    result = {"manifest_sha256": SHA256, "manifest_commit": commit}
    if args.partition:
        result.update(partition=args.partition, ids=split[args.partition])
    else:
        result.update(dev=len(split["dev"]), test=len(split["test"]))
    print(json.dumps(result))

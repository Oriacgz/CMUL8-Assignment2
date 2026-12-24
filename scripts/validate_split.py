"""Validate split v2 and expose only one committed partition to downstream code."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "data/split_manifest_v2.json"
SHA256 = "b32f838d63f9b1d2304616afabe761c064ef02561e62364948f0a5983cebbcf6"
PAIRS = set("fflw0037 frkk0024 fspb0030 ghfk0010 gnfk0009 gqgl0036 hjfp0094 "
            "kfkh0042 msnp0115 nkxd0060 nlbw0181 pmgh0144 sfyx0118 tngn0205".split())
FAMILIES = set("fflb0108 fklk0189 fqwm0045 fzdw0051 gspv0105".split())


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def units():
    ids = (ROOT / "data/invoice-ids.txt").read_text(encoding="utf-8-sig").split()
    groups = read("artifacts/duplicates/proposed_groups.json")
    if len(ids) != 350 or len(set(ids)) != 350 or sorted(ids) != sorted(
        i for g in groups for i in g
    ):
        raise ValueError("Invalid inventory or candidate coverage")
    if ({g[0] for g in groups if len(g) == 2} != PAIRS
            or {g[0] for g in groups if len(g) > 2} != FAMILIES):
        raise ValueError("Unexpected candidate groups")
    unit = {i: g[0] if len(g) == 2 else i for g in groups for i in g}
    family = {i: g[0] if len(g) > 2 else None for g in groups for i in g}
    return unit, family


def validate(rows):
    unit, family = units()
    if len(rows) != 350 or sorted(r["id"] for r in rows) != sorted(unit):
        raise ValueError("Expected all 350 inventory IDs exactly once")
    sides = {k: sorted(r["id"] for r in rows if r["split"] == k) for k in ("dev", "test")}
    dev, test = set(sides["dev"]), set(sides["test"])
    if len(dev) != 200 or len(test) != 150 or dev & test or dev | test != set(unit):
        raise ValueError("Expected disjoint 200/150 partitions covering the inventory")
    for r in rows:
        i = r["id"]
        if r["group"] != unit[i] or r["features"]["layout_family"] != family[i]:
            raise ValueError(f"Incorrect unit or layout for {i}")
        if (i in dev) != (unit[i] in dev):
            raise ValueError(f"Split pair {unit[i]}")
    for f in FAMILIES:
        members = {i for i in family if family[i] == f}
        if not members & test or not members & dev or len(members & dev) != round(len(members)*4/7):
            raise ValueError(f"Family coverage failed for {f}")
    return sides


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def check(committed=True):
    raw = (ROOT / MANIFEST).read_bytes()
    sides = validate(json.loads(raw))
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected v2 SHA-256")
    if committed and git("show", "HEAD:" + MANIFEST) != raw:
        raise ValueError("Manifest differs from HEAD")
    return sides


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev-features", action="store_true", help="Include DEV review strata")
    parser.add_argument("--dev-groups", action="store_true",
                        help="Include only DEV grouping keys for cross-validation")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--partition", choices=["dev", "test"])
    mode.add_argument("--preview", action="store_true", help="Validate before commit without serving IDs")
    args = parser.parse_args()
    if args.dev_features and args.partition != "dev":
        parser.error("--dev-features requires --partition dev")
    if args.dev_groups and args.partition != "dev":
        parser.error("--dev-groups requires --partition dev")
    split = check(committed=not args.preview)
    commit = None if args.preview else git("log", "-1", "--format=%H", "--", MANIFEST).decode().strip()
    result = {"manifest_sha256": SHA256, "manifest_commit": commit}
    if args.partition:
        result.update(partition=args.partition, ids=split[args.partition])
        if args.dev_features:
            # Family labels are source document IDs, sometimes from the held-out side.
            aliases = {f: f"layout-{n}" for n, f in enumerate(sorted(FAMILIES), 1)}
            result["features"] = {}
            for row in read(MANIFEST):
                if row["id"] in split["dev"]:
                    features = row["features"]
                    result["features"][row["id"]] = dict(
                        features, layout_family=aliases.get(features["layout_family"]))
        if args.dev_groups:
            unit, _ = units()
            result["groups"] = {i: unit[i] for i in split["dev"]}
    else:
        result.update(dev=len(split["dev"]), test=len(split["test"]), unique=350,
                      overlap=0, missing=0, split_pairs=0, intact_pairs=len(PAIRS),
                      proportional_families_on_both_sides=len(FAMILIES))
    print(json.dumps(result))

"""Select a varied, deterministic review sample. No reviewer decisions."""
import json
import subprocess
import sys
from collections import defaultdict

from .label_studio_import import OUTPUT, TASKS, load_proposals
from .normalize import normalize
from .references import DEV_FILE, ROOT
from .score import iou, read_jsonl


def cases(doc, baseline, proposals, pages):
    refs = defaultdict(list)
    for ref in doc["references"]:
        if ref["page"] in pages:
            refs[ref["field"]].append(ref)
    evidence = {}
    for field, labels in refs.items():
        values = {r["normalized_value"] for r in labels}
        raw = baseline[field]
        if raw is not None:
            correct = normalize(field, raw)[0] in values
            evidence["baseline_correct" if correct else "baseline_wrong"] = field
        hits = [p for p in proposals if p["field"] == field]
        if not hits:
            evidence["missing"] = field
        for p in hits:
            value = normalize(field, p["value"])[0]
            if value not in values:
                evidence["wrong_value"] = field
                continue
            overlaps = []
            for ref in labels:
                if ref["normalized_value"] == value and ref["page"] == p["page"]:
                    sx = p["image_width"]/ref["image_width"]
                    sy = p["image_height"]/ref["image_height"]
                    box = [v*s for v, s in zip(ref["box"], (sx, sy, sx, sy))]
                    overlaps.append(iou(box, p["box"]))
            if overlaps:
                best = max(overlaps)
                kind = "correct_joint" if best >= .5 else "low_iou"
                evidence[kind] = dict(field=field, page=p["page"], iou=round(best, 5))
    return evidence


def select(pool):
    """Cover strata and comparison cases first, then diversify combinations."""
    required = {"baseline_correct", "baseline_wrong", "correct_joint",
                "wrong_value", "missing", "low_iou"}
    def tags(row):
        return {f"family={row['layout_family'] or 'other'}", f"pages={row['page_bucket']}",
                f"quality={row['quality_bucket']}"} | set(row["evidence"])
    target = required | set().union(*(tags(r) for r in pool))
    chosen, seen, combos, counts = [], set(), set(), set()
    remaining = sorted(pool, key=lambda row: row["id"])
    def combo(r):
        return r["layout_family"], r["quality_bucket"], r["page_bucket"]
    def priority(r):
        return (len(tags(r)-seen), combo(r) not in combos, r["page_count"] not in counts,
                len(r["task_ids"]) > 1, len(r["evidence"]))
    while len(chosen) < 12:
        pick = max(remaining, key=priority)
        remaining.remove(pick)
        additions = sorted(tags(pick)-seen)
        reason = "Adds " + ", ".join(additions) if additions else (
            f"Additional example of {pick['layout_family'] or 'other layouts'}, "
            f"{pick['quality_bucket']} quality, page count {pick['page_count']}, "
            f"covering {', '.join(sorted(pick['evidence']))}")
        chosen.append(dict(pick, reason=reason))
        seen.update(tags(pick))
        counts.add(pick["page_count"])
        combos.add(combo(pick))
    if target - seen:
        raise ValueError(f"Uncovered review criteria: {target-seen}")
    return chosen


def main():
    split = json.loads(subprocess.check_output([sys.executable, str(ROOT/"scripts/validate_split.py"),
                                                "--partition", "dev", "--dev-features"]))
    proposals = defaultdict(list)
    for p in load_proposals(split):
        proposals[p["id"]].append(p)
    tasks = defaultdict(dict)
    for task in json.loads(TASKS.read_bytes()):
        data = task["data"]
        tasks[data["document_id"]][data["page"]] = data["task_id"]
    baseline = {r["id"]: r["fields"] for r in read_jsonl(ROOT/"artifacts/dev/baseline/extractions.jsonl")}
    docs = {d["id"]: d for d in read_jsonl(DEV_FILE)}
    if not (set(split["ids"]) == set(docs) == set(baseline) == set(split["features"])
            and set(tasks) == set(proposals)):
        raise ValueError("DEV inventory mismatch")
    pool = []
    for key, pages in tasks.items():
        evidence = cases(docs[key], baseline[key], proposals[key], pages)
        pool.append(dict(id=key, task_ids=list(pages.values()), evidence=evidence,
                         **split["features"][key]))
    picks = select(pool)
    report = dict(split={k: split[k] for k in ("manifest_commit", "manifest_sha256", "partition")},
                  method="Greedy coverage of review cases and DEV strata, then diversity and ID ties.",
                  note="Automated DEV reference comparisons for sampling only. Review outcomes pending.",
                  documents=picks)
    (OUTPUT/"review_manifest.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    for p in picks:
        print(p["id"], p["layout_family"], p["page_count"], p["quality_bucket"],
              len(p["task_ids"]), p["reason"])


if __name__ == "__main__":
    main()

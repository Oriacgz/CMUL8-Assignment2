"""Diff submitted Label Studio DEV regions against the immutable import."""
import json
from collections import Counter, defaultdict

from .label_studio_import import OUTPUT, TASKS, VERSION, pixels
from .normalize import normalize
from .references import DEV_FILE, FIELDS, ROOT, dev_partition, write_jsonl
from .score import read_jsonl, location_matches

EXPORT = OUTPUT / "reviewed_export.json"
CHANGES = OUTPUT / "changes.jsonl"
REPORT = ROOT / "reports/dev/label_studio"
ACTIONS = ("accepted", "rejected", "value_corrected", "box_corrected",
           "value_and_box_corrected", "added")


def regions(results, size, original=False):
    """Pair by region ID within a snapshot. Use metadata across snapshots."""
    pairs = defaultdict(dict)
    for entry in results:
        pair = pairs[entry["id"]]
        kind = entry["type"]
        if kind in pair or kind not in ("rectanglelabels", "textarea"):
            raise ValueError(f"Duplicate or unexpected control on {entry['id']}")
        pair[kind] = entry
    for rid, pair in pairs.items():
        rect = pair["rectanglelabels"]
        value = rect["value"]
        if (rect["original_width"], rect["original_height"]) != size or (
                rect.get("image_rotation", 0) or value.get("rotation", 0)):
            raise ValueError(f"Incompatible geometry for {rid}")
        field, = value["rectanglelabels"]
        if field not in FIELDS:
            raise ValueError(f"Unexpected field {field}")
        box = pixels(value, *size)
        if not (0 <= box[0] < box[2] <= size[0] and 0 <= box[1] < box[3] <= size[1]):
            raise ValueError(f"Invalid box on {rid}")
        text = pair.get("textarea", {}).get("value", {}).get("text", [])
        if len(text) > 1 or (text and not isinstance(text[0], str)):
            raise ValueError(f"Invalid transcription on {rid}")
        links = {(e.get("meta") or {}).get("proposal_id") for e in pair.values()} - {None, ""}
        if len(links) > 1 or (original and not links):
            raise ValueError(f"Conflicting or missing proposal metadata on {rid}")
        yield dict(region_id=rid, proposal_id=next(iter(links), None), field=field,
                   value=text[0] if text else None, box=box, manual=rect.get("origin") == "manual")


def action_for(old, new):
    if old is None:
        return "added"
    if new is None:
        return "rejected"
    text = old["value"] != new["value"]
    box = old["box"] != new["box"]
    if text and box:
        return "value_and_box_corrected"
    if text:
        return "value_corrected"
    return "box_corrected" if box else "accepted"


def compare(original, task, annotation):
    data = original["data"]
    key = data["task_id"]
    prediction, = original["predictions"]
    if prediction["model_version"] != VERSION:
        raise ValueError(f"Wrong model on {key}")
    first = next(r for r in prediction["result"] if r["type"] == "rectanglelabels")
    size = first["original_width"], first["original_height"]
    originals = list(regions(prediction["result"], size, original=True))
    before = {p["proposal_id"]: p for p in originals}
    if len(before) != len(originals):
        raise ValueError(f"Repeated source proposal on {key}")
    by_region = {p["region_id"]: p["proposal_id"] for p in originals}
    matched, additions = {}, []
    for p in regions(annotation["result"], size):
        pid, rid = p["proposal_id"], p["region_id"]
        if not pid and rid not in by_region and p["manual"]:
            additions.append(p)
            continue
        if (pid not in before or pid in matched or by_region.get(rid, pid) != pid
                or before[pid]["field"] != p["field"]):
            raise ValueError(f"Unlinked or ambiguous proposal on {key}, region {rid}, "
                             f"proposal {pid or by_region.get(rid)}")
        matched[pid] = p

    def record(old, new):
        p = new or old
        return dict(change_id=f"{key}:{annotation['id']}:{p['region_id']}",
                    task_id=key, document_id=data["document_id"], page=data["page"],
                    field=p["field"], proposal_id=p["proposal_id"],
                    label_studio_task_id=task["id"], annotation_id=annotation["id"],
                    region_id=p["region_id"], action=action_for(old, new),
                    before_value=old and old["value"], before_box=old and old["box"],
                    after_value=new and new["value"], after_box=new and new["box"])

    return ([record(old, matched.get(pid)) for pid, old in before.items()] +
            [record(None, new) for new in additions])


def diff_tasks(tasks, export, ids):
    source = {t["data"]["task_id"]: t for t in tasks}
    if len(source) != len(tasks):
        raise ValueError("Duplicate task key")
    changes, submitted = [], set()
    for task in export:
        data = task["data"]
        key = data["task_id"]
        if (data["document_id"] not in ids or key not in source or
                any(data[k] != v for k, v in source[key]["data"].items())):
            raise ValueError(f"Unknown or mismatched DEV task {key}")
        for a in task["annotations"]:
            if a.get("was_cancelled") or a.get("ground_truth"):
                continue
            if a.get("task", task["id"]) != task["id"] or a["id"] in submitted:
                raise ValueError(f"Invalid annotation link on {key}")
            submitted.add(a["id"])
            changes.extend(compare(source[key], task, a))
    if len({c["change_id"] for c in changes}) != len(changes):
        raise ValueError("Duplicate change ID")
    return changes


def reference_check(change, refs, size):
    """Compare both states with same-field references on the same page."""
    field = change["field"]
    labels = [r for r in refs if r["field"] == field and r["page"] == change["page"]]

    def check(side):
        box = change[side+"_box"]
        if box is None or not labels:
            return None
        value = normalize(field, change[side+"_value"])[0]
        equal = [r for r in labels if value == r["normalized_value"]]
        pred = dict(page=change["page"], image_width=size[0], image_height=size[1], box=box)
        return dict(value_match=bool(equal), box_match=any(location_matches(r, pred) for r in labels),
                    joint_match=any(location_matches(r, pred) for r in equal))

    return dict(change_id=change["change_id"], field=field, action=change["action"],
                references=[r["raw_text"] for r in labels], before=check("before"), after=check("after"))


def main():
    split = dev_partition()
    ids = set(split.pop("ids"))
    tasks = json.loads(TASKS.read_bytes())
    export = json.loads(EXPORT.read_bytes())
    changes = diff_tasks(tasks, export, ids)
    docs = list(read_jsonl(DEV_FILE))
    if sorted(d["id"] for d in docs) != sorted(ids):
        raise ValueError("DEV reference inventory mismatch")
    refs = {d["id"]: d["references"] for d in docs}
    sizes = {}
    for task in tasks:
        p = task["predictions"][0]["result"][0]
        sizes[task["data"]["task_id"]] = p["original_width"], p["original_height"]
    checks = [reference_check(c, refs[c["document_id"]], sizes[c["task_id"]]) for c in changes]
    missing = []
    for key in sorted({c["task_id"] for c in changes}):
        reviewed = [c for c in changes if c["task_id"] == key]
        for aid in sorted({c["annotation_id"] for c in reviewed}):
            current = [c for c in reviewed if c["annotation_id"] == aid]
            retained = {c["field"] for c in current if c["after_box"] is not None}
            for ref in refs[current[0]["document_id"]]:
                if ref["page"] == current[0]["page"] and ref["field"] not in retained:
                    missing.append(dict(task_id=key, annotation_id=aid, field=ref["field"],
                                        reference=ref["raw_text"]))
    counts = Counter(c["action"] for c in changes)
    final = [t["after"] for t in checks if t["after"] is not None]
    summary = dict(tasks_reviewed=len({c["task_id"] for c in changes}),
                   annotations=len({c["annotation_id"] for c in changes}),
                   actions={a: counts[a] for a in ACTIONS}, unlinked_proposals=[],
                   final_labeled=len(final), matching_values=sum(t["value_match"] for t in final),
                   matching_joint=sum(t["joint_match"] for t in final),
                   final_unknown=sum(c["after_box"] is not None and not t["references"]
                                     for c, t in zip(changes, checks)))
    # Unresolved links raise before either file is written. Never infer an edit by proximity.
    write_jsonl(CHANGES, changes)
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT/"reference_comparison.json").write_text(json.dumps(
        dict(split=split, summary=summary, missing_fields=missing, comparisons=checks),
        indent=2)+"\n", encoding="utf8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

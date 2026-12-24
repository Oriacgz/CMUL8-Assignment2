# %% [markdown]
# Rank frozen DEV candidates. Select by normalized micro value F1, with selected
# joint F1 as tie-breaker. Compare padding separately using all proposals.
# Only the selected-box diagnostic depends on ranking for joint evaluation.
# The unchanged official scorer still sees every proposal.
# DEV run on 2026-12-24, F1 percentages (value / selected joint):
# baseline 58.90 / 40.57, hand raw 61.43 / 40.00, hand padded 61.43 / 51.90,
# unweighted logistic 65.24 / 53.81, balanced logistic 64.60 / 53.33.
# All-proposal joint F1 at 0%, 20%, 35% padding was 2.17, 2.79, 2.75.
# The regression in precision is retained. See reports/dev/improved/experiments.json
# for per-field scores, fold assignments and the complete geometry sweep.

# %%
import json
import subprocess
import sys
from datetime import datetime
from collections import defaultdict

from invoice.improved import REPORT, featured, hand_score, padded, load_pages, winners, extraction
from invoice.references import DEV_FILE, FIELDS, ROOT, dev_partition
from invoice.score import read_jsonl, score, index_predictions, summarize

split = dev_partition()
ids = split.pop("ids")
docs = list(read_jsonl(DEV_FILE))
assert sorted(d["id"] for d in docs) == sorted(ids)
started = datetime.now().astimezone().isoformat(timespec="seconds")
rows, features = [], []
for key in ids:
    for page in load_pages(key, split):
        for p, f in featured(key, page):
            rows.append(dict(p, confidence=hand_score(p, f)))
            features.append(f)

# %%
def evaluate(proposals):
    grouped = defaultdict(list)
    for p in proposals:
        grouped[p["id"]].append(p)
    selected = {i: winners(grouped[i]) for i in ids}
    records = [extraction(i, selected[i]) for i in ids]
    hits = [p for best in selected.values() for p in best.values()]
    return score(docs, hits, records)[0]["all"]


def display(name, result):
    print(name, {k: round(v["micro"]["f1"], 5) for k, v in result.items()})


base = json.loads((ROOT / "reports/dev/baseline/results.json").read_bytes())
assert base["split"] == split
trials = {"baseline": base["all"]}
display("baseline (all boxes)", trials["baseline"])
trials["hand_raw"] = evaluate(rows)
display("hand (selected boxes)", trials["hand_raw"])

# %% [markdown]
# Padding is a DEV geometry sweep. Cache normalization, then change boxes alone.
# All candidates remain eligible for matching, even when the ranker scores them poorly.

# %%
indexed = index_predictions(rows, set(ids))
geometry = {}
for factor in (0., .2, .35):
    boxes = defaultdict(list, {k: [padded(p, factor) for p in ps] for k, ps in indexed.items()})
    summary, issues = summarize(docs, {"value": defaultdict(list), "joint": boxes})
    geometry[str(factor)] = summary["all"]["joint"]
    display(f"all padding {factor}", {"joint": geometry[str(factor)]})
    del boxes, issues
pad = float(max(geometry, key=lambda k: geometry[k]["micro"]["f1"]))
del indexed
rows = [padded(p, pad) for p in rows]
trials["hand"] = evaluate(rows)
display("hand padded (selected boxes)", trials["hand"])

# %% [markdown]
# A separate logistic model per field learns normalized value matches.
# Keep entire PDFs and duplicate pairs in the same fold. Unknowns contribute no
# training labels. Evaluate all DEV predictions out of fold, including unknowns
# which the scorer excludes. No validation labels are used to score candidates.

# %%
from invoice.improved import design, cross_fit

matrix = design(ids, split, docs, rows, features)
folds = matrix[-1]
for name, weight in [("logistic", None), ("balanced", "balanced")]:
    prob, _ = cross_fit(matrix, weight)
    ranked = [dict(p, confidence=float(q)) for p, q in zip(rows, prob)]
    trials[name] = evaluate(ranked)
    if name == "logistic":
        logistic = ranked
    display(name + " (selected boxes)", trials[name])

# %% [markdown]
# Paired diagnostic: reconstruct the baseline winner using its original tie order.
# Check against every saved extraction. Count recovered B1 and low-IoU references
# using the same normalized text and page overlap rules as the scorer.

# %%
import csv
from collections import Counter
from invoice.score import location_matches

old = list(read_jsonl(ROOT / "artifacts/dev/baseline/proposals.jsonl"))
assert all(p["id"] in ids for p in old)
old.sort(key=lambda p: (p["page"] != 1, p["distance"], p["page"],
                        p["box"][1], p["box"][0], p["proposal_id"]))
chosen = {}
for p in old:
    chosen.setdefault((p["id"], p["field"]), p)
records = list(read_jsonl(ROOT / "artifacts/dev/baseline/extractions.jsonl"))
assert all(chosen.get((d["id"], f), {}).get("value") == d["fields"][f]
           for d in records for f in FIELDS)
baseline_selected = score(docs, chosen.values(), records)[0]["all"]
new = index_predictions(logistic, set(ids))
refs = {(d["id"], r["field"], r["normalized_value"]): r for d in docs for r in d["references"]}
recovered = defaultdict(Counter)
with (ROOT / "reports/dev/error_analysis/reference_errors.csv").open(encoding="utf-8-sig") as f:
    for event in csv.DictReader(f):
        key = (event["id"], event["field"])
        ref = refs[*key, event["normalized"]]
        group = event["cause"]
        if group == "wrong_box_or_page":
            group = event["location"]
        pool = new[key]
        top = winners(pool).get(key[1])
        same = [p for p in pool if p["normalized_value"] == ref["normalized_value"]]
        recovered[group].update(n=1, selected=int(top in same),
            joint_selected=int(top in same and location_matches(ref, top)),
            joint_any=int(any(location_matches(ref, p) for p in same)))
print("Baseline selected", baseline_selected["joint"]["micro"])
print(dict(recovered))

# %%
best = max(("hand", "logistic", "balanced"), key=lambda k: tuple(
    trials[k][m]["micro"]["f1"] for m in ("value", "joint")))
print("Chosen", best, "padding", pad)
REPORT.mkdir(parents=True, exist_ok=True)
(REPORT / "experiments.json").write_text(json.dumps(dict(split=split, started=started,
    finished=datetime.now().astimezone().isoformat(timespec="seconds"),
    folds=folds, padding=pad, chosen=best, all_proposal_joint=geometry,
    baseline_selected=baseline_selected, logistic_recovery=recovered,
    baseline_all_proposals=trials.pop("baseline"), selected_box_trials=trials), indent=2)+"\n",
    encoding="utf8")

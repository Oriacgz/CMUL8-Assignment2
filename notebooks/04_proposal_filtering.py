# %% [markdown]
# DEV proposal filtering with saved out-of-fold scores
# Run with uv run python notebooks/04_proposal_filtering.py.
# Compare top-K, inclusive minimum scores and their combinations. Page preference
# restricts each field to page 1 if it has a passing candidate, otherwise all pages.
# Maximize official joint F1, then value F1, then minimize review occurrences.
# Use the first exact tie (no page preference first). Scores are DEV selections.

# %%
import json
from datetime import datetime
from collections import defaultdict
from itertools import product

from invoice.improved import OUT, REPORT, extraction, filter_candidates, winners
from invoice.references import DEV_FILE, dev_partition
from invoice.score import read_jsonl, score

started = datetime.now().astimezone().isoformat(timespec="seconds")
split = dev_partition()
ids = split.pop("ids")
docs = list(read_jsonl(DEV_FILE))
run = json.loads((OUT / "run.json").read_bytes())
assert sorted(d["id"] for d in docs) == sorted(ids)
assert run["split"] == split and set(run["folds"]) == set(ids)
assert run["method"] == "5-fold grouped out-of-fold logistic"
assert set(run["folds"].values()) == set(range(5))
pool = defaultdict(list)
seen = set()
for p in read_jsonl(OUT / "proposals.jsonl"):
    assert p["id"] in ids and p["rule_version"] == "improved-v1"
    assert 0 <= p["confidence"] <= 1 and p["proposal_id"] not in seen
    seen.add(p["proposal_id"])
    pool[p["id"]].append(p)
assert len(seen) == run["proposals"]

# %% [markdown]
# Count all occurrences for review workload, including unknown fields. Recompute
# the single extraction from passing proposals for each trial, including abstentions.

# %%
def trial(k, minimum, page_one):
    rule = dict(k=k, minimum=minimum, page_one=page_one)
    kept, records = [], []
    for key in ids:
        rows = list(filter_candidates(pool[key], **rule))
        kept.extend(rows)
        records.append(extraction(key, winners(rows)))
    metrics = score(docs, kept, records)[0]["all"]
    return dict(rule=rule, count=len(kept), per_doc=len(kept)/len(ids),
                joint=metrics["joint"]["micro"], value=metrics["value"]["micro"])


trials = [trial(*params) for params in product(
    (1, 2, 3, 5, None), (0., .1, .25, .5, .75), (False, True))]
best = max(trials, key=lambda r: (r["joint"]["f1"], r["value"]["f1"], -r["count"]))
original = json.loads((REPORT / "results.json").read_bytes())["all"]
control = next(r for r in trials if r["rule"] == dict(k=None, minimum=0., page_one=False))
assert all(control[m] == original[m]["micro"] for m in ("joint", "value"))

# %%
target = REPORT.parent / "improved-v2"
target.mkdir(exist_ok=True)
table = ["| K | Minimum | Prefer p1 | Count | Per PDF | Joint P | Joint R | Joint F1 | Value F1 |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
for r in trials:
    a, j = r["rule"], r["joint"]
    table.append(f'| {a["k"] or "all"} | {a["minimum"]} | {a["page_one"]} | {r["count"]} | '
                 f'{r["per_doc"]:.3f} | {j["precision"]:.2%} | {j["recall"]:.2%} | '
                 f'{j["f1"]:.2%} | {r["value"]["f1"]:.2%} |')
print("\n".join(table))
print("Best", best)
(target / "filtering.md").write_text("# DEV proposal filtering\n\n" + "\n".join(table)+"\n", encoding="utf8")
(target / "filtering.json").write_text(json.dumps(dict(started=started, split=split,
    finished=datetime.now().astimezone().isoformat(timespec="seconds"), trials=trials,
    chosen=best), indent=2)+"\n", encoding="utf8")

# %% [markdown]
# Measured 2026-12-24 on 200 DEV documents. Review workload includes unknowns.
# | K | Minimum | Prefer p1 | Count | Per PDF | Joint P | Joint R | Joint F1 | Value F1 |
# |---|---|---|---:|---:|---:|---:|---:|---:|
# | 1 | 0.0 | False | 965 | 4.825 | 55.30% | 52.40% | 53.81% | 65.24% |
# | 1 | 0.0 | True | 965 | 4.825 | 55.79% | 52.86% | 54.29% | 64.76% |
# | 1 | 0.1 | False | 761 | 3.805 | 60.47% | 51.78% | 55.79% | 67.61% |
# | 1 | 0.1 | True | 761 | 3.805 | 60.83% | 52.09% | 56.12% | 67.11% |
# | 1 | 0.25 | False | 661 | 3.305 | 65.03% | 49.15% | 55.99% | 67.43% |
# | 1 | 0.25 | True | 661 | 3.305 | 65.24% | 49.30% | 56.16% | 66.73% |
# | 1 | 0.5 | False | 476 | 2.380 | 71.43% | 40.19% | 51.43% | 60.14% |
# | 1 | 0.5 | True | 476 | 2.380 | 71.70% | 40.34% | 51.63% | 60.14% |
# | 1 | 0.75 | False | 238 | 1.190 | 79.10% | 24.57% | 37.50% | 41.98% |
# | 1 | 0.75 | True | 238 | 1.190 | 79.10% | 24.57% | 37.50% | 41.98% |
# | 2 | 0.0 | False | 1855 | 9.275 | 32.99% | 58.73% | 42.25% | 65.24% |
# | 2 | 0.0 | True | 1848 | 9.240 | 33.54% | 59.35% | 42.86% | 64.76% |
# | 2 | 0.1 | False | 1277 | 6.385 | 41.04% | 57.34% | 47.84% | 67.61% |
# | 2 | 0.1 | True | 1262 | 6.310 | 42.07% | 57.81% | 48.70% | 67.11% |
# | 2 | 0.25 | False | 1031 | 5.155 | 47.82% | 54.25% | 50.83% | 67.43% |
# | 2 | 0.25 | True | 1006 | 5.030 | 49.65% | 54.40% | 51.92% | 66.73% |
# | 2 | 0.5 | False | 612 | 3.060 | 59.53% | 42.97% | 49.91% | 60.14% |
# | 2 | 0.5 | True | 591 | 2.955 | 62.28% | 43.12% | 50.96% | 60.14% |
# | 2 | 0.75 | False | 261 | 1.305 | 74.09% | 25.19% | 37.60% | 41.98% |
# | 2 | 0.75 | True | 258 | 1.290 | 75.12% | 25.19% | 37.73% | 41.98% |
# | 3 | 0.0 | False | 2698 | 13.490 | 23.91% | 60.90% | 34.34% | 65.24% |
# | 3 | 0.0 | True | 2674 | 13.370 | 24.38% | 61.21% | 34.87% | 64.76% |
# | 3 | 0.1 | False | 1637 | 8.185 | 33.81% | 59.04% | 42.99% | 67.61% |
# | 3 | 0.1 | True | 1591 | 7.955 | 35.20% | 59.20% | 44.15% | 67.11% |
# | 3 | 0.25 | False | 1250 | 6.250 | 41.25% | 55.02% | 47.15% | 67.43% |
# | 3 | 0.25 | True | 1194 | 5.970 | 44.07% | 55.18% | 49.00% | 66.73% |
# | 3 | 0.5 | False | 648 | 3.240 | 56.80% | 43.28% | 49.12% | 60.14% |
# | 3 | 0.5 | True | 616 | 3.080 | 60.34% | 43.28% | 50.41% | 60.14% |
# | 3 | 0.75 | False | 262 | 1.310 | 73.76% | 25.19% | 37.56% | 41.98% |
# | 3 | 0.75 | True | 259 | 1.295 | 74.77% | 25.19% | 37.69% | 41.98% |
# | 5 | 0.0 | False | 4340 | 21.700 | 15.55% | 62.44% | 24.90% | 65.24% |
# | 5 | 0.0 | True | 4288 | 21.440 | 16.03% | 63.06% | 25.56% | 64.76% |
# | 5 | 0.1 | False | 2082 | 10.410 | 27.79% | 60.12% | 38.01% | 67.61% |
# | 5 | 0.1 | True | 1963 | 9.815 | 30.17% | 60.43% | 40.25% | 67.11% |
# | 5 | 0.25 | False | 1450 | 7.250 | 36.99% | 55.80% | 44.49% | 67.43% |
# | 5 | 0.25 | True | 1357 | 6.785 | 40.63% | 55.95% | 47.07% | 66.73% |
# | 5 | 0.5 | False | 660 | 3.300 | 55.75% | 43.43% | 48.83% | 60.14% |
# | 5 | 0.5 | True | 623 | 3.115 | 59.79% | 43.43% | 50.31% | 60.14% |
# | 5 | 0.75 | False | 262 | 1.310 | 73.76% | 25.19% | 37.56% | 41.98% |
# | 5 | 0.75 | True | 259 | 1.295 | 74.77% | 25.19% | 37.69% | 41.98% |
# | all | 0.0 | False | 55243 | 276.215 | 1.43% | 64.14% | 2.79% | 65.24% |
# | all | 0.0 | True | 22863 | 114.315 | 3.14% | 64.14% | 5.98% | 64.76% |
# | all | 0.1 | False | 3341 | 16.705 | 19.17% | 60.59% | 29.12% | 67.61% |
# | all | 0.1 | True | 2537 | 12.685 | 24.98% | 60.59% | 35.38% | 67.11% |
# | all | 0.25 | False | 1730 | 8.650 | 32.44% | 56.11% | 41.11% | 67.43% |
# | all | 0.25 | True | 1508 | 7.540 | 38.25% | 56.11% | 45.49% | 66.73% |
# | all | 0.5 | False | 663 | 3.315 | 55.42% | 43.43% | 48.70% | 60.14% |
# | all | 0.5 | True | 623 | 3.115 | 59.79% | 43.43% | 50.31% | 60.14% |
# | all | 0.75 | False | 262 | 1.310 | 73.76% | 25.19% | 37.56% | 41.98% |
# | all | 0.75 | True | 259 | 1.295 | 74.77% | 25.19% | 37.69% | 41.98% |

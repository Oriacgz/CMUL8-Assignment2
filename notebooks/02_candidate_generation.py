# %% [markdown]
# Candidate coverage before ranking
# Count every field assignment, including proposals for unknown fields, across all pages.
# Use one-to-one normalized matching per document and field. Joint coverage also requires
# the reference page and IoU >= 0.50. No keywords or score thresholds in generation.

# %%
import csv
import json
from collections import Counter
from datetime import datetime

from invoice.improved import REPORT, generate, load_pages
from invoice.references import DEV_FILE, FIELDS, ROOT, dev_partition
from invoice.score import index_predictions, match, read_jsonl

split = dev_partition()
ids = split.pop("ids")
docs = list(read_jsonl(DEV_FILE))
assert sorted(d["id"] for d in docs) == sorted(ids)
started = datetime.now().astimezone().isoformat(timespec="seconds")

# %%
baseline = index_predictions(read_jsonl(ROOT / "artifacts/dev/baseline/proposals.jsonl"), set(ids))
with (ROOT / "reports/dev/error_analysis/category_b.csv").open(encoding="utf-8-sig") as f:
    b1 = [r for r in csv.DictReader(f) if r["cause"].startswith("B1")]
assert all(r["id"] in ids for r in b1)
counts = {field: Counter() for field in FIELDS}
for doc in docs:
    key = doc["id"]
    candidates = index_predictions((p for page in load_pages(key, split)
                                    for p in generate(key, page)), {key})
    for field, row in counts.items():
        refs = [r for r in doc["references"] if r["field"] == field]
        preds = candidates[key, field]
        old = baseline[key, field]
        row.update(refs=len(refs), candidates=len(preds), old_count=len(old),
                   old_hits=len(match(refs, old, False)[0]),
                   hits=len(match(refs, preds, False)[0]),
                   grounded=len(match(refs, preds, True)[0]))
        for r in b1:
            if r["id"] == key and r["field"] == field:
                row.update(b1=1, recovered=int(any(p["normalized_value"] == r["normalized"]
                                                   for p in preds)))

# %%
counts["micro"] = sum(counts.values(), Counter())
for field, row in counts.items():
    row["recall"] = row["hits"] / row["refs"]
    row["per_doc"] = row["candidates"] / len(ids)
    print(field, dict(row))
REPORT.mkdir(parents=True, exist_ok=True)
(REPORT / "coverage.json").write_text(json.dumps(dict(started=started, split=split,
    documents=len(ids), counts=counts), indent=2) + "\n", encoding="utf8")

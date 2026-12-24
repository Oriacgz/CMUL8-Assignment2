# DEV comparison · baseline-v1 and improved-v1

On 200 DEV PDFs, normalized value F1 rose **58.90% → 65.24%**. All-proposal joint
F1 fell **31.61% → 2.79%**. The new ranker is useful for selecting one value,
but the full pool is too noisy to present as review suggestions without filtering.

Both approaches use the same saved OCR (308 pages), the same 647 reference
occurrences and the same scorer. Both completed and scored 200 of 200 PDFs with
zero failures. CPU only, no GPU memory used. Shared OCR took 157.5985 s.
Baseline extraction took 0.3238 s. Improved generation, five-fold fitting,
prediction and JSONL export took 2.0423 s, excluding scoring.

## Candidate coverage before ranking

Every page contributes spans of one to five consecutive OCR words on one line,
stopping at a gap over 1.5 times the next word height. The box is the union of
the words. Try parseable dates, numeric amounts and digit-bearing identifiers
or literal NONE. Punctuation, format and span limits can still miss valid text.
Count each eligible field assignment separately, even for unknown fields.

| Field | Baseline hits | New hits / refs | Recall | Candidates per PDF | B1 recovered |
|---|---:|---:|---:|---:|
| invoice_number | 120 | 138/191 | 72.25% | 81.29 | 15/15 |
| invoice_date | 116 | 141/196 | 71.94% | 2.27 | 24/24 |
| total_amount | 76 | 112/132 | 84.85% | 55.68 | 34/34 |
| amount_due | 37 | 68/82 | 82.93% | 55.68 | 27/27 |
| purchase_order_number | 12 | 21/46 | 45.65% | 81.29 | 9/9 |
| micro | 361 | 480/647 | 74.19% | 276.21 | 109/109 |

## Normalized values

C/I/M denotes correct, incorrect and missed. P/R/F1 are percentages.

| Field | Baseline C/I/M | Baseline P/R/F1 | Improved C/I/M | Improved P/R/F1 |
|---|---:|---:|---:|---:|
| invoice_number | 112/58/79 | 65.88/58.64/62.05 | 120/71/71 | 62.83/62.83/62.83 |
| invoice_date | 108/33/88 | 76.60/55.10/64.09 | 126/36/70 | 77.78/64.29/70.39 |
| total_amount | 63/26/69 | 70.79/47.73/57.01 | 94/38/38 | 71.21/71.21/71.21 |
| amount_due | 37/4/45 | 90.24/45.12/60.16 | 58/24/24 | 70.73/70.73/70.73 |
| purchase_order_number | 11/25/35 | 30.56/23.91/26.83 | 13/33/33 | 28.26/28.26/28.26 |
| micro | 331/146/316 | 69.39/51.16/58.90 | 411/202/236 | 67.05/63.52/65.24 |

## Joint · all proposals, official

C/I/M denotes correct, incorrect and missed. P/R/F1 are percentages.

| Field | Baseline C/I/M | Baseline P/R/F1 | Improved C/I/M | Improved P/R/F1 |
|---|---:|---:|---:|---:|
| invoice_number | 82/305/109 | 21.19/42.93/28.37 | 124/15878/67 | 0.77/64.92/1.53 |
| invoice_date | 88/140/108 | 38.60/44.90/41.51 | 129/315/67 | 29.05/65.82/40.31 |
| total_amount | 38/115/94 | 24.84/28.79/26.67 | 86/3855/46 | 2.18/65.15/4.22 |
| amount_due | 29/20/53 | 59.18/35.37/44.27 | 56/6237/26 | 0.89/68.29/1.76 |
| purchase_order_number | 8/78/38 | 9.30/17.39/12.12 | 20/2412/26 | 0.82/43.48/1.61 |
| micro | 245/658/402 | 27.13/37.87/31.61 | 415/28697/232 | 1.43/64.14/2.79 |

## Joint · selected boxes only, diagnostic

C/I/M denotes correct, incorrect and missed. P/R/F1 are percentages.

| Field | Baseline C/I/M | Baseline P/R/F1 | Improved C/I/M | Improved P/R/F1 |
|---|---:|---:|---:|---:|
| invoice_number | 76/94/115 | 44.71/39.79/42.11 | 103/88/88 | 53.93/53.93/53.93 |
| invoice_date | 82/59/114 | 58.16/41.84/48.66 | 115/47/81 | 70.99/58.67/64.25 |
| total_amount | 34/55/98 | 38.20/25.76/30.77 | 66/66/66 | 50.00/50.00/50.00 |
| amount_due | 28/13/54 | 68.29/34.15/45.53 | 44/38/38 | 53.66/53.66/53.66 |
| purchase_order_number | 8/28/38 | 22.22/17.39/19.51 | 11/35/35 | 23.91/23.91/23.91 |
| micro | 228/249/419 | 47.80/35.24/40.57 | 339/274/308 | 55.30/52.40/53.81 |

## What changed

- Candidate recall rose from 361/647 to 480/647. All 109 previously missed B1
  values appeared in the pool. The winner matched 67, with 50 also grounded.
  Of the 95 baseline low-IoU errors, 77 now had a grounded candidate and 69
  had a grounded winner. None of the four wrong-page cases had a grounded winner.
- Comparing the same pool, padding each edge by 20% of text height raised joint
  hits from 323 to 415. Increasing padding to 35% reduced them to 409. A wider
  box can cover more of a loose reference but also increases union area.
- Hand weights scored 61.43% value F1. With those winners fixed, padding raised
  selected joint F1 from 40.00% to 51.90%. Unweighted logistic reached 65.24%
  and 53.81%. Balanced classes gave 64.60% and 53.33%. We chose one variant by
  micro value F1. Hand weights did better on amount_due alone (71.95% vs 70.73%).
- Total amount and amount due gained 31 and 21 correct values. Broader eligibility
  also reduced abstention. On labeled fields the scorer saw 613 winners versus
  477 and 202 incorrect versus 146, reducing precision from 69.39% to 67.05%.
  Purchase orders remain difficult with only 21/46 references in the pool.
- The official joint scorer matches each reference once at the correct page
  and IoU >= 0.50. It scores all occurrences, including alternative spans and
  repeated or later-page values, against page-one labels. Of 55,243 proposals,
  29,112 were on labeled fields and 28,697 were false positives. Ranking cannot
  remove these when every proposal is retained. The selected diagnostic compares
  one winning box on both sides using the baseline's original tie order.

## Scope and reproduction

The field-specific logistic models use keyword geometry, page position and number,
format, word merging, size and OCR confidence. Each confidence is the model's
uncalibrated probability of matching a normalized value, not box correctness.
Choose the highest score with ties in page and OCR order. No threshold is applied.
Unknown fields are excluded from training and scoring. All five folds keep
PDFs and duplicate pairs together. These are out-of-fold DEV estimates with
geometry and variant selection on DEV. The saved 25 fold models are for this
experiment only. No independent test claim is made.

Run from the repository root with the frozen DEV references and saved OCR.

```sh
uv run python notebooks/02_candidate_generation.py
uv run python notebooks/03_candidate_ranking.py
uv run python -m invoice.improved
uv run python -m invoice.score --proposals artifacts/dev/improved/proposals.jsonl --extractions artifacts/dev/improved/extractions.jsonl --output reports/dev/improved
```

See [coverage](improved/coverage.json), [variants and selected boxes](improved/experiments.json),
[baseline](baseline/results.json), [improved](improved/results.json),
[disagreements](improved/disagreements.jsonl) and [run metadata](../../artifacts/dev/improved/run.json).

## Improved-v2 · DEV proposal filtering

[All 50 rules](improved-v2/filtering.md) use identical grouped out-of-fold scores.
We maximize official joint micro F1, breaking ties by value F1, then fewer
proposals. Workload is the number of suggested occurrences per PDF, including
unknown fields. It excludes the time needed to find missing fields.

| Version | Proposals | Per PDF | Joint P | Joint R | Joint F1 | Value P | Value R | Value F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline-v1 | 1,159 | 5.795 | 27.13% | 37.87% | 31.61% | 69.39% | 51.16% | 58.90% |
| improved-v1 (all) | 55,243 | 276.215 | 1.43% | 64.14% | 2.79% | 67.05% | 63.52% | 65.24% |
| improved-v2 | 661 | 3.305 | 65.24% | 49.30% | 56.16% | 77.51% | 58.58% | 66.73% |

Each pair below shows value F1 / official joint F1.

| Field | Baseline-v1 | Improved-v1 (all) | Improved-v2 |
|---|---:|---:|---:|
| invoice_number | 62.05% / 28.37% | 62.83% / 1.53% | 65.26% / 58.01% |
| invoice_date | 64.09% / 41.51% | 70.39% / 40.31% | 68.99% / 63.19% |
| total_amount | 57.01% / 26.67% | 71.21% / 4.22% | 72.22% / 51.59% |
| amount_due | 60.16% / 44.27% | 70.73% / 1.76% | 70.20% / 55.63% |
| purchase_order_number | 26.83% / 12.12% | 28.26% / 1.61% | 28.07% / 24.56% |

The chosen rule keeps one candidate per field at confidence ≥ 0.25 and prefers
eligible first-page occurrences. The first-page preference reflects the DEV
reference coverage. The 0.10 alternative with the same preference retained
18 more joint matches and 24 more correct values at the cost of 100 additional
suggestions. Its joint F1 was only 0.04 percentage points lower. This is a
workload decision on DEV, with no evidence of a reliable difference beyond DEV.
Because we selected the best of 50 filtering combinations using DEV out-of-fold scores, DEV joint F1 is likely optimistic, and the 0.10 and 0.25 thresholds were effectively tied.

The filtered run completed and scored 200/200 PDFs (308 pages, zero failures,
3.6069 s on CPU using saved OCR). 195 PDFs had proposals and five had none.
Four suggestions came from later pages. Of 661 suggestions, 172 were on unknown
fields. The 489 scored predictions yielded 379/110/268 correct/incorrect/missed
values and 319/170/328 joint matches/errors/misses. Against v1, precision rose
but joint recall fell from 64.14% to 49.30%. Value F1 decreased for invoice date,
amount due and purchase order. Filtering can withhold correct values as well as
incorrect ones. Keep the complete candidate archive separate from review tasks.

```sh
uv run python notebooks/04_proposal_filtering.py
uv run python -m invoice.improved --version improved-v2
uv run python -m invoice.score --proposals artifacts/dev/improved-v2/proposals.jsonl --extractions artifacts/dev/improved-v2/extractions.jsonl --output reports/dev/improved-v2
```

[Trials](improved-v2/filtering.json) · [Scores](improved-v2/results.json) ·
[Disagreements](improved-v2/disagreements.jsonl) · [Run](../../artifacts/dev/improved-v2/run.json)

# Invoice extraction and grounded proposals

## What was compared

**Baseline-v1** looks for field keywords and selects the nearest compatible OCR span to the right or below. It retains competing proposals. **Final improved-v2** generates spans independently of keywords, ranks them with a logistic model per field, pads their boxes and filters the suggestions. Both use the same OCR within each comparison.

| Checkpoint | Git tag | Commit |
|---|---|---|
| Frozen split | `split-v2-frozen` | `b22a82df1f9a360f19d63612f59dcc8f8ce28f58` |
| Baseline rules | `baseline-v1` | `81c76edce346864e53f40bb607acdb354299be5a` |
| Final model and prediction code | `solution-v1-frozen` | `d3a2b8948934172274e618e3e10f0adb0c3953cd` |

[Inference](../artifacts/test/run.json) ran at `5a48403b4376e33f872d4bc66d762efd649f531b`. Both prediction sets were committed together at `ded0aea` before the scoring-start commit `43de97f`. The saved scores are from `88c4124`.

| Artifact | SHA-256 |
|---|---|
| [Split manifest](../data/split_manifest_v2.json) | `b32f838d63f9b1d2304616afabe761c064ef02561e62364948f0a5983cebbcf6` |
| [Full-DEV ranker](../artifacts/final/model.json) | `786545ee6d827fe2b538ea8484f3ea447173e1a6c01e100fc0c1b7a1fbe99cbe` |
| [Combined prediction files](../artifacts/test/predictions.sha256) | `d745d3b4a56455b9ee6f533daa060d2c4f6ff1bae58f570d47e7609e8d42673a` |

**Value** scores the selected normalized text for each labeled field. **Joint** scores every submitted proposal and requires the right normalized value, the right page and box IoU of at least 0.50. Each reference can match once. An unmatched prediction counts as incorrect and an unmatched reference as missed, so a wrong answer can contribute to both. Unlabeled fields are unknown and excluded. Micro scores pool counts across fields. Percentages below are rounded from saved scores.

## DEV findings

### Why the baseline missed values

The [baseline classification](dev/error_analysis/counts.json) assigns one category per affected reference. Misreads are likely OCR character errors. B1 means the normalized value was in the correct page's OCR but never proposed. B2 means no matching OCR text was found after separating likely misreads. A wrong selection means the correct candidate existed. A location error means the chosen value was right but its box or page failed.

| Field | Misread | B1 | B2 | Wrong selection | Box or page |
|---|---:|---:|---:|---:|---:|
| invoice_number | 37 | 15 | 19 | 8 | 34 |
| invoice_date | 28 | 24 | 28 | 8 | 25 |
| total_amount | 9 | 34 | 13 | 13 | 29 |
| amount_due | 9 | 27 | 9 | 0 | 8 |
| purchase_order_number | 7 | 9 | 18 | 1 | 3 |

### Which changes helped

- **Generate before ranking.** Of [109 B1 cases](dev/error_analysis/category_b_counts.csv), 90 were single words and 19 required merging. Allowing adjacent words on the same line without requiring a nearby keyword recovered all 109 in the pool. [Candidate coverage](dev/improved/coverage.json) rose from 361/647 to 480/647. The ranker selected 67 of those B1 values correctly and grounded 50. Finding text and choosing the right occurrence remained separate problems.
- **Rank competing spans.** The [DEV experiments](dev/improved/experiments.json) compared hand weights with out-of-fold logistic ranking using keyword proximity, position, format and OCR confidence. Value F1 rose from 61.43% with hand weights to 65.24% with unweighted logistic ranking. Class balancing reached 64.60%. The final model used all 200 DEV documents after selection.
- **Pad tight OCR boxes.** In the same candidate pool, adding 20% of text height at each edge raised joint hits from 323 to 415. At 35% padding, hits fell to 409. Padding cannot repair a wrong page.
- **Check units.** On DEV document `kthk0189`, [OCR](../artifacts/dev/ocr/kthk0189.json) reads `TOTAL GROSS WI 11864.00 KGS`. The [filtered prediction](dev/improved-v2/disagreements.jsonl) used that weight for `total_amount` instead of `60000.00`. A strong keyword and decimal format can still identify the wrong quantity.

### Why filtering was needed

| DEV run | Proposals | Value F1 | Joint precision | Joint recall | Joint F1 |
|---|---:|---:|---:|---:|---:|
| [baseline-v1](dev/baseline/results.json) | 1,159 | 58.90% | 27.13% | 37.87% | 31.61% |
| [improved-v1, all candidates](dev/improved/results.json) | 55,243 | 65.24% | 1.43% | 64.14% | 2.79% |
| [improved-v2, filtered](dev/improved-v2/results.json) | 661 | 66.73% | 65.24% | 49.30% | 56.16% |

Sending every candidate to review increased coverage but flooded the joint metric with unmatched boxes. Filtering recovered precision and reduced review volume at a cost in joint recall. The full candidate archive stayed separate.

The [50 saved trials](dev/improved-v2/filtering.md) crossed top-K limits of 1, 2, 3, 5 or unlimited with confidence floors of 0, 0.10, 0.25, 0.50 or 0.75 and page-one preference on or off. The selected rule keeps at most one suggestion per field per document, requires confidence of at least 0.25 and prefers eligible first-page occurrences. With the same preference, 0.10 yielded 56.12% joint F1 and 761 suggestions versus 56.16% and 661 at 0.25. The scores were effectively tied. Selecting the best out-of-fold result on DEV makes the DEV estimate optimistic.

### What reviewers changed

The [Label Studio review](dev/label_studio/review_findings.md) covered seven deliberately selected tasks. Of 16 proposals, reviewers retained ten unchanged, removed three, edited one value and moved two boxes. They also drew 13 missing regions. On `qzmg0129`, correcting purchase order `276A` to `216A` restored a joint match. On `jhnk0189`, repositioning the `80000.00` total fixed its grounding.

Review did not resolve every disagreement. On `jhnk0189`, the submitted invoice number `0362` omitted the prefix in `ATT/0362`. On `lhxp0073`, the reviewer chose a table date rather than the header date. Of 22 labeled final regions, 17 matched the reference value and 13 also matched location. Four other regions had no reference. This small targeted sample cannot estimate review accuracy or time savings.

## TEST results

Both approaches completed and scored all 150 documents with zero failures. The [shared CPU-only run](../artifacts/test/run.json) took 220.36 seconds. Peak inference memory was not recorded. Baseline returned 814 proposals and final returned 481. No predictions were regenerated or tuned after scoring. Neither saved secondary view excluded any known-bad reference, so the scores below apply to both views.

### Value results

#### [Baseline-v1](test/baseline/results.json)

| Field | Precision | Recall | F1 | Correct | Incorrect | Missed |
|---|---:|---:|---:|---:|---:|---:|
| invoice_number | 67.74% | 57.53% | 62.22% | 84 | 40 | 62 |
| invoice_date | 77.55% | 51.70% | 62.04% | 76 | 22 | 71 |
| total_amount | 57.45% | 29.67% | 39.13% | 27 | 20 | 64 |
| amount_due | 90.00% | 41.54% | 56.84% | 27 | 3 | 38 |
| purchase_order_number | 30.00% | 23.08% | 26.09% | 9 | 21 | 30 |
| **Micro** | 67.78% | 45.70% | 54.59% | 223 | 106 | 265 |

#### [Final improved-v2](test/final/results.json)

| Field | Precision | Recall | F1 | Correct | Incorrect | Missed |
|---|---:|---:|---:|---:|---:|---:|
| invoice_number | 80.41% | 53.42% | 64.20% | 78 | 19 | 68 |
| invoice_date | 86.21% | 68.03% | 76.05% | 100 | 16 | 47 |
| total_amount | 71.25% | 62.64% | 66.67% | 57 | 23 | 34 |
| amount_due | 90.00% | 69.23% | 78.26% | 45 | 5 | 20 |
| purchase_order_number | 61.54% | 20.51% | 30.77% | 8 | 5 | 31 |
| **Micro** | 80.90% | 59.02% | 68.25% | 288 | 68 | 200 |

### Joint results

#### [Baseline-v1](test/baseline/results.json)

| Field | Precision | Recall | F1 | Correct | Incorrect | Missed |
|---|---:|---:|---:|---:|---:|---:|
| invoice_number | 24.60% | 41.78% | 30.96% | 61 | 187 | 85 |
| invoice_date | 35.87% | 44.90% | 39.88% | 66 | 118 | 81 |
| total_amount | 24.14% | 23.08% | 23.60% | 21 | 66 | 70 |
| amount_due | 52.63% | 30.77% | 38.83% | 20 | 18 | 45 |
| purchase_order_number | 12.64% | 28.21% | 17.46% | 11 | 76 | 28 |
| **Micro** | 27.80% | 36.68% | 31.63% | 179 | 465 | 309 |

#### [Final improved-v2](test/final/results.json)

| Field | Precision | Recall | F1 | Correct | Incorrect | Missed |
|---|---:|---:|---:|---:|---:|---:|
| invoice_number | 73.20% | 48.63% | 58.44% | 71 | 26 | 75 |
| invoice_date | 76.72% | 60.54% | 67.68% | 89 | 27 | 58 |
| total_amount | 50.00% | 43.96% | 46.78% | 40 | 40 | 51 |
| amount_due | 66.00% | 50.77% | 57.39% | 33 | 17 | 32 |
| purchase_order_number | 38.46% | 12.82% | 19.23% | 5 | 8 | 34 |
| **Micro** | 66.85% | 48.77% | 56.40% | 238 | 118 | 250 |

### What helped and what hurt

Micro value F1 rose from **54.59% to 68.25%** and joint F1 from **31.63% to 56.40%**. The largest value gains came from amounts. Correct totals rose from 27 to 57. Amount-due recall rose from 41.54% to 69.23% while precision stayed at 90.00%.

Both identifiers traded recall for precision. Invoice-number recall fell from 57.53% to 53.42% and purchase-order recall from 23.08% to 20.51%. The final system returned fewer wrong identifiers, but it also recovered fewer correct ones. Purchase-order joint recall fell from 28.21% to 12.82%. The comparison measures the combined changes and cannot isolate the effect of filtering on TEST.

### Failure modes in saved disagreements

Examples come from the [baseline](test/baseline/disagreements.jsonl) and [final](test/final/disagreements.jsonl) files. The records establish the mismatches. Explanations about the scanned text are hypotheses unless supported by separate evidence.

| Document | Field | Evidence and interpretation |
|---|---|---|
| `fklk0189`, `fqxk0189` | total_amount | Both systems chose `11864.00` against `62000.00` and `60000.00`, respectively. The same number appears as gross weight on the matching DEV layout. Weight confusion is plausible here. |
| `fklk0189` | invoice_date | Final found `25/07/2000` near the bottom of the page. The reference marks the same date near the top. The value passed and the joint match failed. |
| `fjmp0115` | purchase_order_number | Both returned `#0563` for `#056B`. The final box overlaps the reference. This is consistent with an OCR character misread. |
| `sgbx0063` | invoice_number | Both returned `DRIO060057615` for `DR7060057615`. The final and reference boxes nearly coincide. Box adjustment alone would leave the transcription wrong. |
| `ffcy0002` | invoice_number | Both missed `17795` without selecting another number. The disagreement alone cannot distinguish an OCR omission from a ranking or filtering failure. |

### Limits of the comparison

- [Split validation](../artifacts/analysis/split_validation.json) confirms all five named layout families appear on both sides. This measures performance with layout overlap. An unassigned document does not establish a previously unseen layout.
- Only 39 purchase-order references contribute to the TEST scores. A few additional matches or misses can move recall substantially. Unknown fields are excluded, so precision does not describe every suggestion a reviewer sees.
- The [reference convention](../DATA_CONTRACTS.md) covers page one only. OCR uses all pages, but later occurrences cannot demonstrate correctness against a later-page label. This limits conclusions about multipage extraction.
- DEV selection and the seven targeted reviews limit conclusions about generalization and reviewer workload. The shared runtime cannot establish separate inference speeds or peak RAM.

## Review priorities and future work

Use proposals to navigate directly to likely dates and amounts. Check the unit and nearby label before accepting a total. Compare repeated dates against the header, verify identifier prefixes and ambiguous characters, and search for missing purchase orders even when no box appears. A blank prediction is not evidence that the invoice lacks the field.

In a future DEV experiment, test unit-aware ranking around gross and net weights, compare alternate OCR readings inside identifier boxes, and measure the recall cost of withholding low-confidence identifiers. Track suggestions per document alongside joint F1. Use a fresh held-out sample for any revised system and a randomly selected, timed review sample to measure manual effort.

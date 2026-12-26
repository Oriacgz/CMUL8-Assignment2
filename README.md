# CMUL8 Assignment 02 · Invoice extraction and review

Extract five fields from 350 scanned invoices and show reviewers the page and box behind each suggestion. The comparison tests whether ranking and filtering OCR spans improves on keyword matching.

**Start with the [comparison report](reports/comparison.md)** for per-field results and failure examples. Use the [process log](PROCESS.md) to audit the order of decisions and the [data contracts](DATA_CONTRACTS.md) to interpret individual records.

## Results at a glance

On the same 150 TEST invoices, the frozen final approach improved both micro F1 scores while producing fewer suggestions.

| Run | Value F1 | Joint F1 | Proposals |
|---|---:|---:|---:|
| [Baseline-v1](reports/test/baseline/results.json) | 54.59% | 31.63% | 814 |
| [Final improved-v2](reports/test/final/results.json) | 68.25% | 56.40% | 481 |

Value scoring compares the normalized document-level answer. Joint scoring checks every proposal for the correct normalized value, page and box IoU ≥ 0.50. Each reference can match once. Unlabeled fields are unknown and excluded. Both methods completed all 150 documents without failures, sharing [233 pages of CPU OCR in a 220.36-second run](artifacts/test/run.json).

**Limits.** The final approach lost recall on both identifiers. Purchase orders have only 39 TEST labels. DEV tuning included 50 filtering combinations, and all five named layout families appear in both partitions. Unassigned invoices do not establish performance on unseen layouts. References cover page one only. Seven deliberately selected review tasks cannot establish time savings. Peak inference RAM was not recorded.

## Chosen fields

[Field decisions](artifacts/chosen_fields.json) count documents with a label among 200 DEV invoices. The first four fields were the most frequently labeled.

| Output field | Dataset label | DEV documents | Reason |
|---|---|---:|---|
| `invoice_number` | `invoice_number` | 191 | Frequently labeled identifier |
| `invoice_date` | `invoice_date` | 195 | Most frequently labeled field |
| `total_amount` | `total_amount` | 132 | Tests repeated and competing amounts alongside amount due |
| `amount_due` | `amount_due` | 82 | Tests distinguishing the outstanding amount from the invoice total |
| `purchase_order_number` | `purchase_order` | 46 | Second identifier with fewer labels and noisier metrics |

Tax was excluded to limit scope (43 DEV documents). Due date was too sparse to measure (31).

## Setup and first checks

Use Git, uv and [Python 3.11](.python-version) from the repository root. The [project](pyproject.toml) and [lockfile](uv.lock) define the Python environment. The recorded workflow used Windows and CPU-only processing. Installed RAM and peak inference RAM are not recorded.

These checks use committed artifacts. They need no PDFs, local OCR installation or Label Studio server.

```powershell
uv sync --locked
uv run python scripts/validate_split.py
uv run python scripts/validate_artifacts.py --all
```

The [artifact validator](scripts/validate_artifacts.py) checks DEV contracts and cross-file links, plus the four TEST extraction and proposal files. It does not validate TEST references or recompute scores.

To regenerate OCR, install Tesseract 5.5.6 separately with English data and put its executable on PATH. The [recorded build](artifacts/dev/ocr/run.json) is `5.5.6.20261219`.

```powershell
uv run tesseract --version
uv run tesseract --list-langs
```

## Repository map

| Location | Reviewer entry points |
|---|---|
| [notebooks/](notebooks/) | Percent-format Python notebooks for [baseline errors](notebooks/01_baseline.py), [generation](notebooks/02_candidate_generation.py), [ranking](notebooks/03_candidate_ranking.py) and [filtering](notebooks/04_proposal_filtering.py) |
| [src/invoice/](src/invoice/) | [Downloader](src/invoice/download.py), [OCR](src/invoice/ocr.py), [baseline](src/invoice/baseline.py), [improved models](src/invoice/improved.py), [normalization](src/invoice/normalize.py), [converter](src/invoice/references.py) and [scorer](src/invoice/score.py) |
| [schemas/](schemas/) | Draft 2020-12 contracts for [extractions](schemas/extraction.schema.json), [proposals](schemas/proposal.schema.json), [candidates](schemas/candidate.schema.json), [references](schemas/reference.schema.json), [tasks](schemas/task.schema.json), [annotations](schemas/annotation.schema.json) and [changes](schemas/change.schema.json). See [tests](tests/). |
| [data/](data/) | [Invoice IDs](data/invoice-ids.txt), [frozen manifest](data/split_manifest_v2.json), [DEV references](data/references/dev.jsonl) and [TEST references](data/references/test.jsonl). Local PDFs and rendered pages are outside Git. |
| [artifacts/](artifacts/) | [Download failures](artifacts/download_log.jsonl), [duplicate screening](artifacts/duplicates/README.md), [split evidence](artifacts/analysis/), [DEV OCR](artifacts/dev/ocr/), [dry run](artifacts/dev/dry_run/run.json), [final model](artifacts/final/model.json) and [TEST run](artifacts/test/run.json) |
| [reports/](reports/) | [DEV comparison](reports/dev/comparison.md), [error classification](reports/dev/error_analysis/counts.json), [coverage](reports/dev/improved/coverage.json), [ranking trials](reports/dev/improved/experiments.json), [filtering trials](reports/dev/improved-v2/filtering.md) and [held-out comparison](reports/comparison.md) |
| [evidence/](evidence/) | [Label Studio screenshots and captions](evidence/label_studio/README.md) and [review findings](reports/dev/label_studio/review_findings.md) |
| Pending deliverables | `agent_traces/` and `evidence/DEMO.md` have no committed files yet. The [implementation plan](IMPLEMENTATION_PLAN.md) describes the expected session exports and walkthrough. |

### Saved outputs

| Partition and approach | Document values | Grounded occurrences | Scores | Errors |
|---|---|---|---|---|
| DEV baseline-v1 | [Extractions](artifacts/dev/baseline/extractions.jsonl) | [Proposals](artifacts/dev/baseline/proposals.jsonl) | [Results](reports/dev/baseline/results.json) | [Disagreements](reports/dev/baseline/disagreements.jsonl) |
| DEV improved-v1 | [Extractions](artifacts/dev/improved/extractions.jsonl) | [Proposals](artifacts/dev/improved/proposals.jsonl) | [Results](reports/dev/improved/results.json) | [Disagreements](reports/dev/improved/disagreements.jsonl) |
| DEV improved-v2 | [Extractions](artifacts/dev/improved-v2/extractions.jsonl) | [Proposals](artifacts/dev/improved-v2/proposals.jsonl) | [Results](reports/dev/improved-v2/results.json) | [Disagreements](reports/dev/improved-v2/disagreements.jsonl) |
| TEST baseline-v1 | [Extractions](artifacts/test/baseline/extractions.jsonl) | [Proposals](artifacts/test/baseline/proposals.jsonl) | [Results](reports/test/baseline/results.json) | [Disagreements](reports/test/baseline/disagreements.jsonl) |
| TEST final improved-v2 | [Extractions](artifacts/test/final/extractions.jsonl) | [Proposals](artifacts/test/final/proposals.jsonl) | [Results](reports/test/final/results.json) | [Disagreements](reports/test/final/disagreements.jsonl) |

Run details include the [baseline](artifacts/dev/baseline/run.json), [improved-v1](artifacts/dev/improved/run.json), [improved-v2](artifacts/dev/improved-v2/run.json) and [TEST error file](artifacts/test/errors.jsonl). See the [B1/B2 audit](reports/dev/error_analysis/category_b.md) and [selected v1 proposals](artifacts/dev/improved/selected.jsonl) for diagnostics.

The [DEV candidate archive](artifacts/dev/improved-v2/candidates_archive.jsonl) retains the full pool. Only filtered improved-v2 proposals went to review. The [DEV review artifacts](artifacts/dev/label_studio/) preserve the original import separately from the submitted export.

## Frozen split

[Manifest v2](data/split_manifest_v2.json) · [Selection rationale](data/split_rationale.md) · [Validation record](artifacts/analysis/split_validation.json)

- Tag `split-v2-frozen`, commit `b22a82df1f9a360f19d63612f59dcc8f8ce28f58`
- Manifest SHA-256 `b32f838d63f9b1d2304616afabe761c064ef02561e62364948f0a5983cebbcf6`

In [v1](data/split_manifest.json), [14 of 19 candidate groups crossed partitions](artifacts/analysis/template_overlap.json), including nine of 14 pairs. The revision preceded extraction. [Screening](src/invoice/duplicates.py) used file hashes, perceptual hashes and ink similarity. See the [candidate groups](artifacts/duplicates/proposed_groups.json) and [reviewed groups](artifacts/duplicates/final_groups.json). After [visual review](artifacts/duplicates/visual_review.md), v2 kept every pair together as a precaution and stratified individual invoices in the five larger families across both sides.

The [allocation](scripts/create_split_v2.py) used fixed seed `20261224` once to break ties. It constrained totals to 200 DEV and 150 TEST and balanced layout, page count and [first-page quality](artifacts/analysis/quality_features.json) from sharpness, contrast and brightness. No annotation values or model results informed selection.

The [loader](src/invoice/runtime.py) calls the [split validator](scripts/validate_split.py), which checks the pinned hash, committed bytes, coverage and group constraints before returning the requested partition. [Prediction](src/invoice/predict_test.py) rejects IDs outside its allowed set before PDF access. [Bundle validation](src/invoice/prediction_bundle.py) checks exact inventories, field definitions and proposal membership. TEST scoring requires both saved prediction sets and an explicit matching hash before reading references.

## Frozen solution

- `baseline-v1` at `81c76edce346864e53f40bb607acdb354299be5a` selects compatible spans to the right of or below keyword anchors.
- `solution-v1-frozen` at `d3a2b8948934172274e618e3e10f0adb0c3953cd` uses improved-v2. It ranks OCR spans, pads each box edge by 20% of text height and keeps at most one proposal per field per document at confidence ≥ 0.25, preferring eligible page-one occurrences.
- The [final training command](src/invoice/train_final.py) fit all 200 DEV documents after out-of-fold selection. [Model SHA-256](artifacts/final/model.sha256) `786545ee6d827fe2b538ea8484f3ea447173e1a6c01e100fc0c1b7a1fbe99cbe`.

### Recorded sequence

Times below use UTC+05:30 from [PROCESS.md](PROCESS.md) and Git commit metadata.

| Event | Local time |
|---|---|
| Original split committed, `732a251` | 2026-12-23 00:08:15 |
| V2 split committed and frozen, `b22a82d` | 2026-12-23 11:16:34 |
| First DEV extraction experiment | 2026-12-23 18:08:18 |
| Solution freeze commit, `d3a2b89` | 2026-12-26 17:13:40 |
| First TEST inference started, `5a48403` | 2026-12-26 17:15:45 |
| First TEST reference file created and scoring started, `43de97f` | 2026-12-26 17:29:11 |

Predictions were committed at `ded0aea` before the scoring-start entry. The exact first annotation read was not timestamped separately. The recorded reference time marks file creation and scoring start.

## Models and licenses

| Component | Version and role | Parameters and data | License |
|---|---|---|---|
| Tesseract | 5.5.6.20261219, English word OCR at 200 DPI, PSM 3 | Parameter count not recorded. [OCR configuration](src/invoice/ocr.py) requests `eng`. The expected file is `eng.traineddata`. Its build and checksum are not recorded. | Apache-2.0 for the engine. Installed language file license not recorded. |
| Baseline and candidate rules | Project code for anchors, spans and filtering | No learned weights | Project license not recorded |
| Logistic-regression ranker | Project-trained improved-v2 with scikit-learn 1.9.1 | [85 learned parameters](artifacts/final/model.json) across five models, each with 16 coefficients and one intercept | Model license not recorded |

The [4B limit](IMPLEMENTATION_PLAN.md) applies per document-processing model, including vision components. Coding agents assisted with code and are outside the document-processing pipeline. The extraction and ranking logic uses no neural model or paid API. The OCR engine mode was not pinned, so the repository cannot establish that Tesseract itself used no neural component.

## Reproduce the runs

Use a separate checkout for regeneration and scoring. These commands write to fixed paths and can replace saved outputs. Reviewing the linked results requires no rerun.

### DEV processing

The downloader reads the complete inventory into `data/raw/`. For reference conversion, the example assumes the `annotation/` directory from a [salesforce/inv-cdip clone](https://github.com/salesforce/inv-cdip) under `$HOME/Documents/inv-cdip`. The converter CLI is DEV-only.

```powershell
uv run python -m invoice.download
uv run python -m invoice.references --annotations "$HOME/Documents/inv-cdip/annotation"
uv run python -m invoice.ocr --all-dev
uv run python -m invoice.baseline
uv run python -m invoice.improved --version improved-v1
uv run python -m invoice.improved --version improved-v2
```

### DEV scoring

The saved predictions and references suffice. Include both files so value scores use the selected extraction and joint scores use proposals.

```powershell
uv run python -m invoice.score --proposals artifacts/dev/baseline/proposals.jsonl --extractions artifacts/dev/baseline/extractions.jsonl --output reports/dev/baseline
uv run python -m invoice.score --proposals artifacts/dev/improved/proposals.jsonl --extractions artifacts/dev/improved/extractions.jsonl --output reports/dev/improved
uv run python -m invoice.score --proposals artifacts/dev/improved-v2/proposals.jsonl --extractions artifacts/dev/improved-v2/extractions.jsonl --output reports/dev/improved-v2
```

### Full-DEV fit and frozen TEST inference

The first command refits the ranker. The dry run uses three training documents to check execution. The last command was used for the frozen run and refuses to overwrite existing prediction directories. It is unnecessary for scoring the committed files.

```powershell
uv run python -m invoice.train_final
uv run python -m invoice.predict_test --dry-run-dev
uv run python -m invoice.predict_test --run-test
```

### TEST scoring

The [aggregate SHA-256](artifacts/test/predictions.sha256) covers both extractions and both proposal files. This command reads the committed TEST references and writes both [baseline](reports/test/baseline/) and [final](reports/test/final/) reports.

```powershell
uv run python -m invoice.score --allow-test --predictions-hash d745d3b4a56455b9ee6f533daa060d2c4f6ff1bae58f570d47e7609e8d42673a
```

## Label Studio import and review

On a fresh clone, `uv run python -m unittest discover -s tests -v` gives **52 passed and 1 skipped**
unless page images have been rendered. Proposal uniqueness is always checked before the image
check can skip. With the downloaded PDFs in `data/raw/`, run `uv run python -m invoice.label_studio_import`
to render the DEV pages with proposals at 200 DPI in `data/work/pages/`. This works without a
Label Studio server.

Follow the [local setup guide](label_studio/README.md) for the separate Label Studio 1.23.2 environment. For a read-only review, start with the [screenshots](evidence/label_studio/), [submitted export](artifacts/dev/label_studio/reviewed_export.json) and [change records](artifacts/dev/label_studio/changes.jsonl).

1. Supply the DEV PDFs. Render proposal pages to `data/work/pages/`, verify the [original tasks](artifacts/dev/label_studio/tasks.json) and prepare the [review subset](artifacts/dev/label_studio/review_manifest.json). Run the integration tests after rendering.

```powershell
uv run python -m invoice.label_studio_import
uv run python -m invoice.review_manifest
uv run python -m unittest discover -s tests -v
```

2. In PowerShell at the repository root, enable local serving only for the review workspace and start the server.

```powershell
$env:LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED = 'true'
$env:LABEL_STUDIO_LOCAL_FILES_DOCUMENT_ROOT = (Resolve-Path .\data\work).Path
$env:LABEL_STUDIO_BASE_DATA_DIR = Join-Path $PWD '.label-studio-data'
uv run --no-sync --no-env-file .\.label-studio-venv\Scripts\label-studio.exe start --port 8080
```

3. Create a project, paste the [labeling XML](label_studio/labeling_config.xml) and add the absolute `data/work/pages` directory as local source storage without syncing. Import `tasks.json` once and enable improved-v2 predictions. Expect 199 page tasks from 195 PDFs and 661 suggestions.
4. Check each suggested value and box against the scan. Remove incorrect suggestions and add missed regions. The manifest selected 12 documents. The saved export contains seven submitted tasks. Export new work to a separate native JSON file and preserve the original import and submitted evidence.
5. The [change-log command](src/invoice/review_changes.py) compares the fixed import and reviewed export and regenerates the changes and [reference comparison](reports/dev/label_studio/reference_comparison.json).

```powershell
uv run python -m invoice.review_changes
```

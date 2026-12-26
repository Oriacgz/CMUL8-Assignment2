# CMUL8-Assignment2

## System dependencies

Use Python 3.11, uv, Git and Tesseract OCR with English language data.
The DEV benchmark uses Tesseract `5.5.6.20261219` with Leptonica `1.87.0`.
Install Tesseract separately and put its executable on PATH. Check with
`uv run tesseract --version` and `uv run tesseract --list-langs`.

## Invoice split v2

The [v2 manifest](data/split_manifest_v2.json) assigns 200 development PDFs (308 pages) and 150 test PDFs (233 pages). The [selection rationale](data/split_rationale.md) records both manifest hashes, the revision before extraction, seed 20261224 and coverage.

- [Candidate groups](artifacts/duplicates/proposed_groups.json) and [visual review](artifacts/duplicates/visual_review.md) informed the grouping rules. All 14 pairs stay intact. Five layout families span both partitions.
- [First-page image metrics](artifacts/analysis/quality_features.json) supply quality buckets for the [one-time allocation](scripts/create_split_v2.py). Do not regenerate the split.
- [Process log](PROCESS.md) records the original freeze and revision. [V1](data/split_manifest.json) is historical.

From the repository root, run `python scripts/validate_split.py --preview` for pre-commit checks. After committing, run `python scripts/validate_split.py` to verify v2 against Git and print its commit and SHA-256. Use `python scripts/validate_split.py --partition dev` as a separate process to supply only development IDs and provenance. Reserve the test partition for frozen evaluation.

## Chosen fields

[Field definitions](artifacts/chosen_fields.json) use lowercase dataset labels. Counts are documents with a label out of 200 DEV documents.

| Field | Dataset label | DEV count | Reason |
|---|---|---:|---|
| `invoice_number` | `invoice_number` | 191 | One of the four most frequently labeled fields. |
| `invoice_date` | `invoice_date` | 195 | One of the four most frequently labeled fields. |
| `total_amount` | `total_amount` | 132 | One of the top four by label frequency. Tests repeated and competing amounts with `amount_due`. |
| `amount_due` | `amount_due` | 82 | One of the top four by label frequency. Tests repeated and competing amounts with `total_amount`. |
| `purchase_order_number` | `purchase_order` | 46 | Adds a second identifier with fewer labels, so its metrics will be noisier. |
| Not chosen | `total_tax_amount` | 43 | Excluded to limit scope. |
| Not chosen | `due_date` | 31 | Too sparse to measure. |

"Unlabeled" means unknown, not absent.

## DEV references and scoring

The annotation directory is the `annotation/` folder in a clone of [salesforce/inv-cdip](https://github.com/salesforce/inv-cdip). With that clone at `$HOME/Documents/inv-cdip` and the PDFs under `data/raw/`, run the first command below from this project root to regenerate `data/references/dev.jsonl` using only the frozen DEV IDs. Scoring uses saved JSONL files and requires no OCR or original annotations.

```powershell
uv run python -m invoice.references --annotations "$HOME/Documents/inv-cdip/annotation"
uv run python -m invoice.score --proposals artifacts/dev/baseline/proposals.jsonl --extractions artifacts/dev/baseline/extractions.jsonl --output reports/dev/baseline
uv run python -m unittest discover -s tests -v
```

The scoring command assumes predictions have been saved at those paths. Omit `--extractions` to evaluate proposal occurrences for both metrics. [DEV references](data/references/dev.jsonl) preserve all 647 labels and mark 354 document-field combinations unknown.

[Scoring rules and input formats](DATA_CONTRACTS.md#scoring-saved-predictions) cover one-to-one matching, unknown exclusions and page-1 coverage. Value scores use exact normalized values. Joint scores also require the correct page and box IoU ≥ 0.50. Unmatched predictions count as false positives and unmatched references as false negatives. Results include per-field precision, recall, F1 and counts, plus ambiguous date, unparseable and multipage breakdowns. The output directory contains `results.json` and `disagreements.jsonl`.

Use `all` for primary results and `excluding_known_bad_references.all` for the secondary view with 645 references. Both use the same predictions. The scorer accepts only the DEV reference path and does not enable test evaluation.

## Preserved DEV baseline

[OCR run](artifacts/dev/ocr/run.json) · [Extraction run](artifacts/dev/baseline/run.json) · [Selected values](artifacts/dev/baseline/extractions.jsonl) · [All candidates](artifacts/dev/baseline/proposals.jsonl) · [Results](reports/dev/baseline/results.json) · [Disagreements](reports/dev/baseline/disagreements.jsonl)

To reproduce in a separate checkout with the original PDFs available, run `uv run python -m invoice.ocr --all-dev` then `uv run python -m invoice.baseline`. These commands write to the fixed DEV output paths. The OCR command without the flag processes only the five benchmark PDFs. Use the scoring command above to evaluate saved outputs. See [baseline rules](DATA_CONTRACTS.md#preserved-dev-baseline-baseline-v1) for selection and page precedence.

## Validate saved DEV artifacts

From the repository root, run the [validator](scripts/validate_artifacts.py)
after `uv sync --locked`. No scans, inference or live Label Studio server are needed.

```sh
uv run python scripts/validate_artifacts.py --all
uv run python scripts/validate_artifacts.py extraction artifacts/dev/improved-v2/extractions.jsonl
uv run python scripts/validate_artifacts.py proposal artifacts/dev/improved-v2/proposals.jsonl
uv run python scripts/validate_artifacts.py candidate artifacts/dev/improved-v2/candidates_archive.jsonl
uv run python scripts/validate_artifacts.py reference data/references/dev.jsonl
uv run python scripts/validate_artifacts.py task artifacts/dev/label_studio/tasks.json
uv run python scripts/validate_artifacts.py annotation artifacts/dev/label_studio/reviewed_export.json
uv run python scripts/validate_artifacts.py change artifacts/dev/label_studio/changes.jsonl
```

Use `uv run python scripts/validate_artifacts.py <kind> <path>` for a DEV
JSON object, array or JSONL file. For native exports, `annotation` validates
each nested annotation. Failures return a nonzero exit code and identify
JSONL lines or JSON array positions. [Schemas](schemas/) use Draft 2020-12.
See [complete DEV records](DATA_CONTRACTS.md#validated-dev-examples).

Use `--all` for cross-file checks. It covers every file of these kinds across
baseline-v1, improved-v1 and improved-v2, including selected proposals and the
candidate archive. It checks frozen DEV coverage, run counts, page geometry,
chosen fields and links through the review changes. It uses saved OCR page
dimensions and run summaries as supporting metadata. Diagnostic reports,
screenshots and runtime logs are outside these record schemas.

## Final ranker and prediction controls

`uv run python -m invoice.train_final` refits improved-v2 on all 200 DEV documents
and writes the full-precision model and SHA-256 sidecar under `artifacts/final/`.
`uv run python -m invoice.predict_test --dry-run-dev` uses the first three frozen
DEV IDs and fresh OCR under `artifacts/dev/dry_run/`. This checks execution and
file integrity only. These documents participated in fitting.

Reserve the following commands for the authorized held-out run.

1. Run `uv run python -m invoice.predict_test --run-test` once. Both methods share
   fresh CPU OCR. Inspect `artifacts/test/run.json` and `errors.jsonl`. Failed
   documents retain an all-null extraction for the affected method. Existing
   prediction directories block another run.
2. Record `artifacts/test/predictions.sha256` before accessing references. It hashes
   compact sorted JSON mapping each relative path (baseline and final, each with
   extractions.jsonl and proposals.jsonl) to the SHA-256 of its exact bytes.
3. Only after separate scoring authorization and provision of
   `data/references/test.jsonl`, run
   `uv run python -m invoice.score --allow-test --predictions-hash <recorded-sha256>`.
   The scorer validates both inventories and checks the supplied and saved hashes
   before reading references. It writes both reports under `reports/test/`.

# Process log

## Split and evaluation timeline

All times are UTC+05:30. Commit times mark when files entered Git.

- 23 Dec 2026, 00:08:15 - Original split (v1) committed in `732a251`. V2 was frozen at 11:16:34 in `b22a82d`, before extraction. Both times appear in the split log below.
- 26 Dec 2026, 17:13:40 - Solution frozen at `d3a2b89` (`solution-v1-frozen`). Time reconstructed from Git.
- 26 Dec 2026, 17:15:45 - First TEST inference started. Both prediction sets were saved by 17:24:34, when `ded0aea` committed them (commit time reconstructed from Git).
- 26 Dec 2026 - The exact first TEST reference access time was not recorded. At 17:24:43 the log still reported references unopened. At 17:29:11 it recorded creation of the first TEST reference file and the start of scoring.
- After evaluation, only documentation changed. No tuning, reruns or changes to the solution, predictions, references or scores are recorded.

## Day 1 (Tue 22 Dec)
- Start Time: 11:41:02 PM
- Plan: set up uv project, download 350 PDFs, group duplicates, commit split manifest, write loader with checks


### Dependency export and PDF downloader
- Checked pyproject.toml and the 350 inventory entries with Get-Content. Exported pins with `uv export --cache-dir .venv/uv-cache --offline --locked --no-emit-project --no-hashes -o requirements.txt` after default cache permission errors. Tesseract is a separate system dependency.

- Tested the zlfd0006 PDF URL with curl.exe and Python requests. Both reported an expired TLS certificate. Kept certificate checks enabled. No bulk run.

- Ran an inline mock test with `.venv/Scripts/python.exe -` using a generated PDF, 503, HTML, 404 and timeouts. Verified retry limits, seven logged failures, cleanup and skipping a valid existing PDF. Verified `git check-ignore data/raw/example.pdf`.

- Next run `uv run --locked python src/invoice/download.py` once HTTPS works and check the summary before grouping duplicates.

### Verified UCSF download
- Windows SslStream and curl.exe confirmed a certificate date error on the previous host. Checked the public UCSF viewer's getBucketPath helper and confirmed the example with curl.exe -sSI on the current ucsf-idl-dataset S3 URL. Switched the downloader to that endpoint with TLS verification enabled.
- Ran `.venv/Scripts/python.exe src/invoice/download.py` in the project environment. Downloaded 350 PDFs in 115 seconds, zero skipped or failed. Preserved 59 earlier SSL errors in artifacts/download_log.jsonl.
- Used inline Python with PyMuPDF to compare filename stems against the inventory, validate all PDFs and open 541 pages with nonempty page rectangles. Confirmed data/raw is ignored by Git.

### Pre-split duplicate screening
- Ran .venv/Scripts/python.exe src/invoice/duplicates.py after exploring page hash and ink similarity ranges. Compared 61,075 pairs across 350 PDFs and 541 pages without OCR or annotations.
- Found zero byte-identical pairs, 137 full visual candidates and 39 partial candidates. Saved hashes, matched pages, thresholds and 286 proposed groups under artifacts/duplicates/. Conservatively grouped partial matches to limit leakage.
- Inline Python verified unique coverage, intact pair links and synthetic exact, reordered, partial and one-to-one matches. Review shared templates and large groups before freezing. No split created.

### Visual duplicate review
- Used .venv/Scripts/python.exe with local PyMuPDF contact sheets and enlarged headers for all 19 candidate groups. Compared transaction references, dates, items and supporting pages without annotations.
- All 176 flagged pairs were distinct. Shared forms, recurring bills and terms pages explained the matches. Saved artifacts/duplicates/visual_review.md, reviewed_pairs.csv and final_groups.json. Inline Python verified every flagged pair and all 350 IDs. No split assignment made.

## Wednesday 23 December 2026

### Split freeze | 2026-12-23 00:08:15 +05:30
- Ran .venv/Scripts/python.exe scripts/create_split.py with fixed seed 20261223. Used reviewed singleton groups and proportional layout and page-count strata. See data/split.md for rationale and limits.
- Checked deterministic reproduction and rejection of wrong counts, duplicates, overlap, unknown IDs and broken groups using inline Python.
- Committed the split with git commit at 732a251405b3fb402204bbd6768881f8310cc246. Ran .venv/Scripts/python.exe scripts/validate_split.py and checked --partition dev returned 200 IDs. Verified 200 dev and 150 test, SHA-256 89252b3a45efdb679dffc8385fd492a7e7db50e0c15ea9d6ffc92b026ec63686. No annotations accessed. Next use development only.

### Split documentation
- Ran .venv/Scripts/python.exe scripts/validate_split.py and inline Python to expand the frozen allocation into data/split_manifest.json. Verified 350 unique IDs and groups, exact assignment equality, seeded ordering and all eight stratum counts. Recorded the method and limits in data/split_rationale.md. No reallocation.

### Manifest verification
- Used inline Python with scripts.validate_split.check() to compare all 350 [manifest](data/split_manifest.json) rows against the frozen allocation, reviewed groups, layout families and page inventory. Every assignment and feature matched.
- Linked the [selection rationale](data/split_rationale.md) and expanded manifest from README.md. Kept data/split.json as the runtime source. Scan quality was not measured. No IDs moved.

## Day 02 (Wed 23 Dec)
## phase 1
- Start Time: 10:55:20 AM
- Plan to revise the split before extraction and verify pair and quality coverage.

### V2 split review
- Confirmed 14 of 19 candidate groups crossed partitions in v1. Kept all 14 pairs intact and distributed the five large layout families proportionally. No OCR, extraction, annotations or model results were used.
- Ran `.venv/Scripts/python.exe scripts/create_split_v2.py` once with seed 20261224. Used first-page grayscale quality ranks and page counts. See the [rationale and hashes](data/split_rationale.md).
- Ran `.venv/Scripts/python.exe scripts/validate_split.py --preview` and cross-checked quality buckets, group overlap and v1 bytes against Git with inline Python. All 350 PDFs accounted for, 200 dev and 150 test. No pairs crossed. Awaiting review before commit.

## Split freeze

- Original split commit `732a251` at 2026-12-23T00:08:15+05:30. The SHA-256 of `data/split.json` was `89252b3a45efdb679dffc8385fd492a7e7db50e0c15ea9d6ffc92b026ec63686`.
- In v1, 9 of 14 two-document candidate pairs crossed dev and test. We revised the split before any extraction experiment to keep these pairs together and stratify by image quality.
- V2 commit `b22a82df1f9a360f19d63612f59dcc8f8ce28f58` at 2026-12-23T11:16:34+05:30. The SHA-256 of `data/split_manifest_v2.json` is `b32f838d63f9b1d2304616afabe761c064ef02561e62364948f0a5983cebbcf6`.
- Ran `uv run python scripts/validate_split.py` and saved the [validation output](artifacts/analysis/split_validation.json). Both the commit and manifest hash matched.

Split frozen at 2026-12-23T11:16:34+05:30. First extraction experiment not started.

## Phase 2
- Start Time 6:07 PM 
- Plan: Define outputs and scoring 
        selection of valid fields (200 DEV annotations, 150 TEST annotations)ect 
        normalization for predictions and references. perform references and scoring 
        building and measuring OCR baseline



## Development annotation review
- 2026-12-23T18:08:18+05:30 First extraction experiment started (opening dev annotations).
- Ran the committed v2 loader with `python scripts/validate_split.py --partition dev` and used inline Python to count Fields[].value.label occurrences and distinct documents across the 200 returned IDs. One document has two invoice date labels. No test annotations accessed. Awaiting field selection.

## Field selection
- 2026-12-23T18:14:59+05:30 Selected five fields based on DEV label counts out of 200 documents. The four most frequently labeled were `invoice_number` (191), `invoice_date` (195), `total_amount` (132) and `amount_due` (82). The amount fields test repeated and competing amounts.
- Added `purchase_order_number` (46, dataset label `purchase_order`) as a second identifier. Fewer labels make its metrics noisier.
- Excluded `total_tax_amount` (43) to limit scope and `due_date` (31) because it was too sparse to measure. "Unlabeled" means unknown, not absent.

## Normalization

- 2026-12-23T18:40:04+05:30 Adopted shared normalization for predictions and references. Keep unparseable values as cleaned text with the `unparseable` flag. Never invent a value.
- Dates use `YYYY-MM-DD`. Match month names by their first three letters. For numeric dates, a component above 12 is the day. Otherwise use month-first and flag `ambiguous` when the components differ.
- Map years 00–49 to 2000–2049 and 50–99 to 1950–1999. DEV years span 1977–2003. Flag years outside 1970–2010 as `out_of_observed_range` without changing the date.
- Format amounts as two-decimal strings. Uppercase identifiers, preserve leading zeros, remove whitespace and strip a leading `#`. Keep literal `NONE` and flag it as `literal_none`.
- DEV had 647 chosen-field annotations. Of 196 date annotations, 195 parsed, including 51 ambiguous and 0 out of range. One date was unparseable. The two unparseable references were `12315` and `1,66667`. Document `hmfk0009` has two `invoice_date` labels.
- 42 of 200 DEV documents have multiple pages. Reference image dimensions indicate page 1 only.
- `uv run python -m unittest discover -s tests -v` ran 7 tests in 0.001s. All 7 passed, with 0 failures and 0 errors.
- Next steps are the reference converter, scorer and OCR baseline.

## DEV references and scoring

- 2026-12-23T18:58:03+05:30 Added the multiple_periods flag and verified the existing inclusive 1970–2010 range test.
- Ran `uv run python -m invoice.references --annotations "$HOME/Documents/inv-cdip/annotation"` via the frozen DEV loader. Converted 200 PDFs with 647 labeled occurrences, 354 unknown document-field combinations and 42 multipage PDFs. No OCR or source annotation edits.
- Scored each reference at most once and retained both hmfk0009 dates. Ran `uv run python -m unittest discover -s tests -v` with 17 passing tests. Checked `python -m invoice.score` through a uv-run fixture harness on the full DEV reference file. Perfect proposal F1 was 1.0 and empty proposal F1 was 0 for both metrics. These fixtures measure scorer behavior only.
- Verified the scorer refused the test reference path before opening a file. Confirmed the perfect fixture split metadata against the frozen tag. Added the secondary view excluding two specific references and reran the suite with uv run. All 19 tests passed. The unchanged perfect fixture matched all 645 retained references with one extra prediction in the secondary view.

### DEV OCR benchmark

- 2026-12-23T23:24:06+05:30 Ran `uv run tesseract --version` and `uv run python -m invoice.ocr` on main using the frozen DEV loader. Tesseract 5.5.6.20261219, 200 DPI, English, PSM 3, CPU only, one OpenMP thread.
- Started 2026-12-23T23:23:35+05:30. Four random DEV IDs (seed 7) plus one four-page DEV packet. Completed 5/5 PDFs and 8/8 pages in 6.8771 seconds with 0 failures. Verified 1021 word boxes and confidence values using explicit UTF-8 after the Windows default decoder failed. Estimated 265 seconds for 308 pages. Full run pending approval.

### DEV baseline-v1

- 2026-12-23T23:35:59+05:30 Recorded results on main. The CPU-only run started 2026-12-23T23:31:28+05:30 with `uv run python -m invoice.ocr --all-dev`. Completed 200/200 PDFs, 308 pages, 61,898 words and zero failures in 157.5985 seconds. Verified page sequences, boxes and confidences.
- Implemented keyword anchors and nearest compatible right/below candidates, preferring page 1 for the final value. Ran `uv run python -m unittest discover -s tests -v` with 21 passing tests.
- At 2026-12-23T23:35:18+05:30 ran `uv run python -m invoice.baseline`. Extraction took 0.3238 seconds. Verified 200 complete PDF records and 1,159 unique proposals. No failures.
- Ran `uv run python -m invoice.score --proposals artifacts/dev/baseline/proposals.jsonl --extractions artifacts/dev/baseline/extractions.jsonl --output reports/dev/baseline` once. All 200 documents scored. Of 647 reference occurrences, 331 matched the selected values and 245 matched joint proposals. Micro F1 was 0.5890 for values and 0.3161 for joint matches. The scorer excluded 354 unknown document-field combinations. See [per-field results](reports/dev/baseline/results.json).
- Kept this run unchanged after scoring. No tuning or rerun.

## DAY 03 (Thu 24 Dec)

## Day 3 | Baseline error analysis

- 2026-12-24T12:41:27+05:30 Recorded the DEV analysis in notebooks/01_baseline.py and reports/dev/error_analysis/. Of 415 affected reference occurrences, 90 were likely OCR misreads, 196 lacked a matching proposal, 30 had the wrong candidate selected, and 99 had a wrong box or page.
- B1 covered 109 values found on the reference page in saved OCR but missing from proposals. Of these, 90 matched one word and 19 required merging words. B2 covered 87 values with no normalized match found on any OCR page.
- Prioritize candidate generation first. All 27 B1 amount_due values were already present as single OCR words.

### Day 3 | Candidate generation and ranking on DEV

- 2026-12-24T12:47:10+05:30 Started `uv run python notebooks/02_candidate_generation.py`. Before ranking, candidate hits rose from 361 to 480 of 647. Recovered 109/109 B1 values at a cost of 55,243 proposals versus 1,159.
- 2026-12-24T12:48:23+05:30 Started `uv run python notebooks/03_candidate_ranking.py`. Hand weights reached 61.43% value F1. Five-fold logistic regression with duplicate pairs kept together reached 65.24%. Class balancing reduced this to 64.60%. Selected 20% text-height padding with 415 joint hits versus 323 unpadded and 409 at 35%.
- 2026-12-24T12:49:12+05:30 Ran `uv run python -m invoice.improved` on saved CPU OCR. Completed 200/200 PDFs, 308 pages, zero failures in 2.0423 s including cross-fitting. Ran `uv run python -m invoice.score --proposals artifacts/dev/improved/proposals.jsonl --extractions artifacts/dev/improved/extractions.jsonl --output reports/dev/improved`. All 200 scored. Value F1 rose from 58.90% to 65.24%, but retaining every candidate reduced all-proposal joint F1 from 31.61% to 2.79%.
- 2026-12-24T12:49:51+05:30 Finished rerunning the ranking notebook with paired diagnostics. Selected joint F1 rose from 40.57% to 53.81%. Grounded winners recovered 69/95 low-IoU cases and 50/109 B1 cases.
- 2026-12-24T12:51:34+05:30 Verified saved scores, disagreements, winners and fold assignments against the experiment. All 27 tests passed with `uv run python -m unittest discover -s tests -v`. See [DEV comparison](reports/dev/comparison.md). Next decision is how to limit reviewer workload while retaining the complete proposal archive.

### Day 3 | DEV proposal filtering

- 2026-12-24T13:28:23+05:30 to 13:28:27+05:30 Ran `uv run python notebooks/04_proposal_filtering.py` on saved improved-v1 out-of-fold scores. Compared 50 combinations of caps, minimum confidence and page preference. Highest joint F1 was 56.16% at K=1, confidence ≥ 0.25 and eligible page 1 preferred. The 0.10 alternative reached 56.12% with 100 more proposals and 18 more grounded matches.
- 2026-12-24T13:28:53+05:30 Started `uv run python -m invoice.improved --version improved-v2`. Completed 200 PDFs and 308 pages in 3.6069 s with no failures. Archived all 55,243 candidates separately and kept 661 suggestions, 3.305 per PDF. Scored with `uv run python -m invoice.score --proposals artifacts/dev/improved-v2/proposals.jsonl --extractions artifacts/dev/improved-v2/extractions.jsonl --output reports/dev/improved-v2`. Value F1 reached 66.73%. Joint recall fell from 64.14% to 49.30%.
- 2026-12-24T13:30:20+05:30 Verified archive equality against v1, extraction coverage and exact agreement with the chosen DEV trial. All 30 tests passed with `uv run python -m unittest discover -s tests`. Next use filtered proposals for Label Studio review, including checking for omissions. See [comparison](reports/dev/comparison.md).
- 2026-12-24T14:59:42+05:30 The 12 review documents were chosen from DEV predictions and references to cover each review case, so they are not a random sample.
- 2026-12-24T15:04:15+05:30 While checking the DEV loader options, I found that two layout family names in the DEV feature output were TEST document IDs. Before committing 792002c, I replaced all five family names in that output with aliases layout-1 through layout-5. No TEST annotation values were opened, and the frozen manifest is unchanged.


## DAY 04 (Fri 25 Dec)
### Day 4 | Label Studio export comparison

- 2026-12-25T17:03:09+05:30 Compared seven submitted DEV annotations on seven tasks with the original improved-v2 import using `uv run python -m invoice.review_changes`. Of 16 proposals, 10 were accepted, 3 rejected, 1 value corrected and 2 boxes corrected. No combined corrections. There were 13 additions and zero unresolved links. Two dates were removed and redrawn with new IDs, so each counts as a rejection and addition.
- Of 26 final regions, 4 were unlabeled, 17 of the 22 labeled values matched and 13 also passed the box threshold. The five differing values include a date from a different row and an invoice number missing its prefix. One referenced purchase order had no final region. Preserved the original import, export and references. All 42 tests passed with `uv run python -m unittest discover -s tests -v`. See [review findings](reports/dev/label_studio/review_findings.md).

## Day 05 (Sat 26 Dec)
### Day 5 | DEV artifact validation

- 2026-12-26T17:00:41+05:30 Added Draft 2020-12 schemas for the six requested record types plus a separate candidate archive schema. Added real examples from kfkh0042 and synthetic negative tests. The first validation run rejected kgpj0035 because the reference frame is one pixel wider than the OCR image. Corrected the validator to use reference dimensions for reference boxes and OCR dimensions for proposals. No frozen data changed.
- Ran `uv run python scripts/validate_artifacts.py --all` across 12 DEV record files. Zero errors, including 199 imported tasks, seven reviewed annotations and 29 linked changes. Verified the standalone annotation command and ran `uv run python -m unittest discover -s tests` with 48 passing tests.

## Day 5 | Final ranker and prediction safeguards

2026-12-26T17:09:26+05:30

- Ran `uv run python -m invoice.train_final` on all 200 frozen DEV documents.
  Generated 55,243 candidates and excluded unknown fields from fitting.
  Five logistic fits took 0.092 s, 3.104 s including preparation and saving.
  Model SHA-256 was `786545ee6d827fe2b538ea8484f3ea447173e1a6c01e100fc0c1b7a1fbe99cbe`.
- Ran `uv run python -m invoice.predict_test --dry-run-dev` with fresh 200 DPI CPU
  OCR on fflb0108, fflw0037 and ffpm0094 (9 pages, 12.020 s). Both methods
  wrote 3 extractions without failures, with 26 baseline and 10 final proposals.
  The recorded commit is the parent HEAD during uncommitted development.
  This was an in-sample pipeline check with no accuracy estimate.
- Added strict inventory checks and required an explicit hash of both prediction
  sets before held-out scoring. Ran `uv run python -m unittest discover -s tests`
  with 52 passes. Used synthetic held-out fixtures only. No TEST documents,
  annotations or references were opened.

## Solution freeze

2026-12-26T17:13:51+05:30

- Freeze commit `d3a2b8948934172274e618e3e10f0adb0c3953cd` tagged `solution-v1-frozen`.
- Model SHA-256 `786545ee6d827fe2b538ea8484f3ea447173e1a6c01e100fc0c1b7a1fbe99cbe`
- Manifest SHA-256 `b32f838d63f9b1d2304616afabe761c064ef02561e62364948f0a5983cebbcf6`
- Manifest commit `b22a82df1f9a360f19d63612f59dcc8f8ce28f58`
- Reran baseline-v1 and cross-validated improved-v2 from saved OCR on all 200 DEV documents in temporary directories. Both completed without failures. All four extraction and proposal files matched their committed bytes.

Solution frozen. First test evaluation not started.
2026-12-26T17:15:45+05:30 First test inference started.

## Test predictions saved

2026-12-26T17:24:43+05:30

Both methods attempted 150 documents, completed 150 and failed on 0. The CPU-only run took 220.36 s.
Aggregate prediction SHA-256 was `d745d3b4a56455b9ee6f533daa060d2c4f6ff1bae58f570d47e7609e8d42673a`.

Test predictions saved and committed; test references not yet opened.
2026-12-26T17:29:11+05:30 First test reference file created; scoring started.

## First test evaluation

2026-12-26T17:51:32+05:30

Both approaches scored on the same 150 TEST documents. Baseline value F1 was 54.59% and joint F1 was 31.63%. Final value F1 was 68.25% and joint F1 was 56.40%.

No tuning or reruns occurred. Peak inference memory was not recorded.

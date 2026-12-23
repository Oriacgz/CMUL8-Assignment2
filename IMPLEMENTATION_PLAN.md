# CMUL8 invoice extraction implementation plan

The brief allows five days. Confirm the actual deadline from the assignment receipt date. The schedule below assumes one engineer and about seven focused hours per day. Hours are estimates. Record actual time in PROCESS.md.

**Proposed scope.** Start with invoice_number and purchase_order_number to test identifier selection, invoice_date to test date normalization, and total_amount and total_tax to test competing amounts. Confirm annotation coverage on development data only. Record the final names and reasons in README.md and artifacts/chosen_fields.json. Use those names across every format.

**Daily routine.** Log the plan, commands, work completed, observations, unsuccessful experiments, decisions, blockers, time and next steps. Preserve actual agent session exports, including this planning session, for agent_traces/. Redact credentials and unrelated private information and document redactions. Record timestamps for the split commit, solution freeze and first test evaluation.

## Day 1 · Establish the split and data contracts

### Phase 1 · Freeze the dataset (4 hours)

- Verify the existing Python pin, pyproject.toml and uv.lock with `uv sync --locked`. Document system dependencies. Inventory all 350 labeled INV-CDIP documents using IDs and metadata. Keep scans local.
- Before extraction, group duplicates using file hashes and near-duplicates using page-image similarity. Inspect ambiguous groups without annotation values. Record the method, thresholds, available vendor/layout/quality signals and coverage gaps.
- Allocate whole groups to exactly 200 development and 150 test documents. Use a seeded group selection with an exact-size constraint, aiming for representative coverage. Record the seed and rationale. If counts are infeasible, review grouping errors before freezing.
- Commit data/split.json and the rationale. Add a validator for unique IDs, counts, disjointness, complete inventory coverage and intact groups. Record the manifest SHA-256 and commit in subsequent run metadata.

**Stop before experiments** until validation passes and the manifest is committed. A shared loader validates the manifest and returns only the requested partition. Development commands receive only development IDs. Reject out-of-partition inputs and changed manifests. Never resplit during a run.

### Phase 2 · Define outputs and scoring (3 hours)

- Inspect development annotations for field coverage, coordinate conventions, repeated values, missing labels and multipage cases. Confirm the five fields. Write DATA_CONTRACTS.md and JSON Schemas for extraction, proposals, imports, exports and review changes. Add real examples as each stage runs.
- Define extraction JSONL with one object per PDF containing id, filename, fileurl and fields. Use real IDs and URLs, every chosen key and string or null values. Retain failed records and log errors separately.
- Store every proposed occurrence separately with proposal ID, document ID, field, value, 1-based page, pixel box [x1, y1, x2, y2], page dimensions and rule/model version. Document how one value wins across pages.

**Exit check.** Validate a development example and show that malformed records and split violations fail using synthetic fixtures.

## Day 2 · Phase 3 · Build and measure the OCR baseline (7 hours)

1. Explore varied development scans in notebooks/01_baseline.py using `# %%` cells. Render all pages, cache OCR words with boxes and confidence, and benchmark a small batch to estimate full-run time.
2. Build a reproducible baseline using keyword anchors and the nearest compatible identifier, date or amount. Preserve raw OCR and baseline predictions. Run all 200 development PDFs and record page coverage, failures, elapsed time and peak GPU memory or CPU-only status.
3. Implement scoring early. Preserve leading zeros in identifiers, normalize unambiguous dates to ISO and parse amounts as decimals. Document ambiguous cases. Distinguish confirmed absence from unknown labels and exclude unknowns from scoring with counts.
4. Test one-to-one matching for repeated values, wrong pages, missing boxes and IoU exactly 0.50. Score document values separately from grounded occurrences. For joint credit require normalized value equality, correct page and IoU ≥ 0.50. Define how wrong predictions count toward false positives and false negatives.

**Exit check.** Reproduce development scores from saved predictions without OCR. Inspect disagreements and classify OCR errors, wrong field choices, wrong locations and missed fields. Select the two most frequent fixable causes.

## Day 3 · Improve extraction and start review (7 hours)

### Phase 4 · Compare targeted changes (4 hours)

- In notebooks/02_experiments.py compare one change at a time on the same development set. For example, use row alignment for wrong neighbors, subtotal penalties for competing totals or alternate preprocessing for unreadable scans. Record per-field gains, regressions, runtime and examples.
- Prefer the simplest approach supported by development results. Try a small model only if a measured error warrants it and time permits. Use local compute or one T4-class GPU, no paid processing and at most 4B total parameters per model including vision. Document each model's version, license and parameter count.
- Generate and commit all-page development extractions and grounded proposals for all 200 PDFs. Preserve prior versions.

### Phase 5 · Verify Label Studio import (3 hours)

- Run Label Studio separately or as a dependency. Commit the labeling configuration and conversion code. Build offline page tasks with stable IDs. Convert pixel boxes to percentage x, y, width and height using the rendered dimensions.
- Import proposals and verify alignment on different page sizes. Round-trip boxes between reference, rendered and Label Studio coordinates. Select varied development tasks with correct, incorrect and missing suggestions.

**Exit check.** Confirm all 200 records are present, reconcile processed pages with the inventory and verify proposals appear on the intended scans. Preserve the original import before editing.

## Day 4 · Phase 6 · Complete review and freeze the solution (7 hours)

1. **Review (3 hours).** Accept a correct suggestion, remove an incorrect one, correct a value and a box, and add a missed field. Capture captioned screenshots identifying document and task for each action and the initial overlay. Save reviewed exports separately. Link each change to task, proposal, page and field with before/after values and boxes. Give additions new IDs and empty before states.
2. **Finalize (2 hours).** If review suggests a change, rerun development comparisons and version affected outputs. Preserve the proposals actually reviewed. Validate schemas and real examples. Check that errors never silently drop PDFs.
3. **Freeze (2 hours).** Dry-run both methods and scoring on development data. Commit the final code, fields, versions, prompts if used, thresholds, confidence rules, normalization, matching and scoring configuration. Record the commit in the run log. Use measured runtime to schedule test inference immediately after freezing if it needs to run overnight.

**Exit check.** Both methods can run from the frozen commit. Prediction commands have no access to test annotation values. Only the separate scorer will read test references after both prediction sets are saved.

## Day 5 · Evaluate, report and submit (7 hours)

### Phase 7 · Run the held-out comparison (3 hours)

- Run the frozen baseline and final method on the same 150 test PDFs, every page. Save both sets of extractions, proposals, errors and run metadata. Verify exact ID coverage and persist both sets before opening test references for scoring.
- Save machine-readable metrics and per-document disagreements. Report precision, recall, F1 and correct, incorrect and missed counts per field for normalized values and joint matches. Include attempted, completed, failed and scored document counts, processing time, peak GPU memory and supported vendor/layout breakdowns.
- Compare both methods in reports/comparison.md. Keep development findings separate. Explain regressions, representative failures, where review helps and what still needs manual entry. Do not tune on test results. Log any later changes separately.

### Phase 8 · Package and demonstrate (4 hours)

- From a clean checkout verify locked setup, schema validation and rescoring without inference. Document exact working `uv run` commands, reference setup, hardware, dependencies, split enforcement, both commit IDs, review steps and links to every deliverable in README.md.
- Check the public GitHub submission for missing outputs, real redacted JSONL traces, daily logs and accessible evidence. Exclude scans, credentials, .env files and Label Studio source. Check redistribution permissions for evidence and references.
- Record a 15-minute Zoom walkthrough with camera and shared screen visible. Navigate the actual files and reviewer actions in your own words. Suggested timing is 0–3 minutes for fields and split, 3–6 for experiments and failures, 6–8 for code and contracts, 8–11 for review, 11–14 for results and 14–15 for agent use and limitations. Add the accessible link and actual timestamped outline to evidence/DEMO.md.

**Final check.** A reviewer can locate 200 development records, 150 baseline test records and 150 final test records, reproduce scores from saved outputs and trace a reviewed field from original proposal to final edit.

## Proposed output locations

| Path | Contents |
| --- | --- |
| data/split.json and data/split.md | Frozen IDs and selection rationale |
| data/references/ | Separate reference partitions with documented access |
| artifacts/dev/baseline/ and artifacts/dev/final/ | Versioned development outputs |
| artifacts/review/ | Configuration, imports, exports and changes |
| artifacts/test/baseline/ and artifacts/test/final/ | Independent frozen predictions and run logs |
| reports/dev/ and reports/test/ | Metrics and disagreements by partition |
| evidence/ | Captioned review screenshots and DEMO.md |

If time runs short, drop optional model experiments and extra templates first. Preserve the split checks, complete outputs, review evidence, scoring and demonstration. No live backend or deployment is required.


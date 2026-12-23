# CMUL8-Assignment2

## Invoice split v2

The [v2 manifest](data/split_manifest_v2.json) assigns 200 development PDFs (308 pages) and 150 test PDFs (233 pages). The [selection rationale](data/split_rationale.md) records both manifest hashes, the revision before extraction, seed 20261224 and coverage.

- [Candidate groups](artifacts/duplicates/proposed_groups.json) and [visual review](artifacts/duplicates/visual_review.md) informed the grouping rules. All 14 pairs stay intact. Five layout families span both partitions.
- [First-page image metrics](artifacts/analysis/quality_features.json) supply quality buckets for the [one-time allocation](scripts/create_split_v2.py). Do not regenerate the split.
- [Process log](PROCESS.md) records the original freeze and revision. [V1](data/split_manifest.json) is historical.

From the repository root, run `python scripts/validate_split.py --preview` for pre-commit checks. After committing, run `python scripts/validate_split.py` to verify v2 against Git and print its commit and SHA-256. Use `python scripts/validate_split.py --partition dev` as a separate process to supply only development IDs and provenance. Reserve the test partition for frozen evaluation.

# CMUL8-Assignment2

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

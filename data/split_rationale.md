# INV-CDIP split rationale

**No model results were used to select documents or assign the split.** No annotation values were used.

[split_manifest.json](split_manifest.json) expands the frozen [split.json](split.json) from commit `732a251405b3fb402204bbd6768881f8310cc246`. Its 350 rows preserve the original assignments. Use the committed split loader for development and evaluation.

## Method and seed

1. Screen PDFs by SHA-256 and compare page perceptual hashes and ink similarity. [Visual review](../artifacts/duplicates/visual_review.md) found distinct transactions in all 19 candidate groups. Each [final group](../artifacts/duplicates/final_groups.json) therefore contains one document. The manifest uses its first document ID as the stable group identifier.
2. Represent common invoice layouts in both partitions. Each [screened family](../artifacts/duplicates/proposed_groups.json) containing at least five PDFs forms a stratum named after its first ID. For other PDFs, use [page count](../artifacts/duplicates/inventory.json) to capture variation in document length.
3. Allocate 200 development places proportionally across strata. Round down each quota and distribute spare places by descending fractional remainder, breaking ties alphabetically by stratum.
4. Use fixed seed **20261223**. Within each stratum, sort by ascending SHA-256 digest of the UTF-8 string `20261223:<id>`. Take the first IDs up to the development quota and reserve the remainder for testing. See the [allocation code](../scripts/create_split.py).

## Coverage

| Stratum | Development PDFs | Test PDFs |
|---|---:|---:|
| fflb0108 | 3 | 3 |
| fklk0189 | 5 | 4 |
| fqwm0045 | 10 | 7 |
| fzdw0051 | 9 | 6 |
| gspv0105 | 5 | 3 |
| pages-1 | 135 | 102 |
| pages-2 | 18 | 14 |
| pages-3 (three or more) | 15 | 11 |
| **Total** | **200** | **150** |

Development covers 315 pages and test covers 226. Every ID occurs once. Each row records `id`, `group`, `split` and `features`. The selected `stratum` is the `layout_family` when available. A null family means the allocation used the `page_count` bucket instead.

All five recurring layout families appear on both sides. They approximate vendor coverage, so results cannot establish performance on unseen vendors. The aim was to include varied scan quality without hand-selecting clean examples. The inventory had no reliable quality labels. Scan quality was neither a stratification feature nor independently verified as balanced.

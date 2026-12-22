# Frozen development and test allocation

The authoritative manifest is [split.json](split.json). Seed **20261223** was fixed before allocation. SHA-256 is `89252b3a45efdb679dffc8385fd492a7e7db50e0c15ea9d6ffc92b026ec63686`. LF line endings keep this hash stable on Windows.

## Selection rationale

The goal was to expose development to recurring vendor forms and multipage packets while preserving comparable test coverage. No annotation values, extraction results or model scores informed selection. The [visual review](../artifacts/duplicates/visual_review.md) resolved 19 candidate groups into 350 [singletons](../artifacts/duplicates/final_groups.json). All final groups are indivisible. The generator stops if the singleton assumption changes.

The five preliminary visual families with at least five PDFs were large enough to sample several examples across both partitions. Their layouts proxy vendor coverage. Remaining PDFs were stratified by page count to represent simple invoices and longer packets. This measures performance on a mix of familiar and less frequent layouts. It does not measure unseen-vendor generalization. The inventory lacks reliable scan-quality labels. Seeded sampling within strata aimed to distribute scan variation without hand-picking clean examples. Quality balance was not independently measured.

| Stratum identified by first ID or page count | Dev | Test |
|---|---:|---:|
| fflb0108 | 3 | 3 |
| fklk0189 | 5 | 4 |
| fqwm0045 | 10 | 7 |
| fzdw0051 | 9 | 6 |
| gspv0105 | 5 | 3 |
| Remaining one-page | 135 | 102 |
| Remaining two-page | 18 | 14 |
| Remaining three or more pages | 15 | 11 |
| Total documents | 200 | 150 |
| Total pages | 315 | 226 |

Each stratum received its proportional share of 200 development places, rounded down with remaining places assigned by descending fractional remainder and alphabetical key for ties. Within each stratum, sort by ascending SHA-256 digest of UTF-8 `20261223:<document ID>`. Take the first IDs up to the quota for development and reserve the rest for testing. IDs are sorted for storage. [Creation code](../scripts/create_split.py) is for audit only and refuses to overwrite the manifest.

## Use

From the repository root run `python scripts/validate_split.py` with Python 3.11 and Git. It checks counts, uniqueness, coverage, disjointness, group integrity, seed, file hash and equality with HEAD. It reports the manifest commit and hash for run metadata.

Use `python scripts/validate_split.py --partition dev` as a separate process to supply only development IDs and provenance to development commands. Reserve the test partition for frozen evaluation. Never enumerate raw scans in development, regenerate the split or move IDs after the freeze.

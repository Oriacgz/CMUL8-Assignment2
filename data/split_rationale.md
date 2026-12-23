# INV-CDIP split v2

**No annotation values or model results were used.** V1 was revised before any extraction experiment. In v1, 14 of the 19 candidate groups straddled development and test, including nine pairs and all five larger families. V2 conservatively keeps all pairs together and adds image-quality stratification. Both v1 files remain unchanged.

## Screening and allocation units

[Screening](../src/invoice/duplicates.py) checked file SHA-256 and compared 64-bit pHashes of full and margin-trimmed pages. A page match required minimum Hamming distance <= 16 and ink similarity >= 0.75, or distance <= 6 and similarity >= 0.60. Ink similarity used normalized ink maps with shifts up to six pixels. Connected components of full and partial matches yielded [19 candidate groups](../artifacts/duplicates/proposed_groups.json) covering 83 documents.

The [visual review](../artifacts/duplicates/visual_review.md) found different transactions. As a precaution, each of the 14 two-document groups forms one indivisible unit. The five larger families contain 55 separate invoices on recurring forms. Keeping these as individual units allows proportional coverage of common layouts on both sides. This measures performance with some familiar templates and cannot establish unseen-vendor performance. The other 267 documents are singletons, giving 336 units. Each manifest group is the first ID of a pair or the document's own ID.

## Image-only quality

The [generator](../scripts/create_split_v2.py) verified PDF hashes and page counts, then rendered page 1 at 150 dpi in 8-bit grayscale with annotations disabled. It used all pixels, including margins. [Quality features](../artifacts/analysis/quality_features.json) contain variance of the four-neighbor Laplacian with reflected edges (higher generally means sharper), population grayscale standard deviation for contrast, and mean intensity for brightness.

The combined score averages three ascending ranks across 350 PDFs, with average ranks for ties. Higher sharpness, higher contrast and smaller absolute distance from the median brightness score higher. This avoids assuming that a whiter page is always more readable. Blank space and printed detail can affect the proxy. Each raw metric and the combined score uses global one-third and two-thirds quantiles with linear interpolation. Ties at cutoffs enter the lower bucket. Only the combined bucket enters allocation.

## One allocation

Seed **20261224** was fixed before the single run. Each unit has one binary development decision. Hard constraints require 200 development PDFs and the nearest integer to 4/7 of each family in development. The rest go to test. Each PDF contributes to its own cell of layout family (including unassigned), page count (1, 2, 3+) and combined quality, even within pairs.

SciPy MILP minimizes the sum of absolute deviations from the 4/7 development share in every joint cell and the separate page and quality margins. Deviations are scaled by seven. NumPy seeded random costs on sorted unit IDs total less than 0.5 and only break ties in the integer objective. No seed search or post-allocation edits were performed.

## Coverage

Rows within each dimension partition the same 350 documents.

| Dimension | Bucket | Dev | Test |
|---|---|---:|---:|
| Layout | fflb0108 | 3 | 3 |
| Layout | fklk0189 | 5 | 4 |
| Layout | fqwm0045 | 10 | 7 |
| Layout | fzdw0051 | 9 | 6 |
| Layout | gspv0105 | 5 | 3 |
| Layout | Outside the five families | 168 | 127 |
| Pages | 1 | 158 | 118 |
| Pages | 2 | 20 | 15 |
| Pages | 3+ | 22 | 17 |
| Quality | Low | 67 | 50 |
| Quality | Medium | 66 | 50 |
| Quality | High | 67 | 50 |
| Total | PDFs | 200 | 150 |
| Total | Pages | 308 | 233 |

## Manifest SHA-256

- [V1](split_manifest.json) at `029a362` — `e9fccc271dd36ea97559fbd752f371c58d6e30936a4cd89bd270126eaa94b464`
- [V2](split_manifest_v2.json) — `b32f838d63f9b1d2304616afabe761c064ef02561e62364948f0a5983cebbcf6`

[Validation](../scripts/validate_split.py) checks inventory coverage, counts, disjointness, unit integrity, proportional family representation and the pinned v2 hash. Partition output additionally requires the committed v2 bytes.

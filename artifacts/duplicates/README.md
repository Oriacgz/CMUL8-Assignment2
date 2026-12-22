# Pre-split duplicate screening

Run `uv run --locked python src/invoice/duplicates.py` from the project root. The script reads the 350 original PDFs and inventory only. It writes no split assignments and removes no scans.

All 61,075 unordered pairs were checked. No PDFs were byte-identical. 137 pairs matched on every page and 39 matched on only some pages. All 541 pages were eligible. These are candidate matches. A shared form with different invoice content can score highly.

## How to review

- inventory.json contains SHA-256 hashes, page counts and any pages excluded for insufficient ink.
- pairs.json gives each flagged pair and the matched page numbers (starting at 1). Lower pHash distances and higher ink similarity indicate closer matches.
- proposed_groups.json contains 19 multi-document groups covering 83 documents and 267 singletons. Each group connects documents through direct or indirect matches, including partial ones. Keep each group together by default. Review partial matches and links in the 17- and 15-document groups first. Compare the indicated scan pages for identical printed entries, stamps and handwriting versus repeated blank forms. Record any dismissed links and rebuild connected groups before freezing. Do not delete duplicate IDs.
- summary.json gives counts for this run. No group is assigned to development or test.

## Screening rules

Exact matches require equal file SHA-256. Render grayscale pages at 900 pixels on the long edge. Ignore near-empty pages. Crop to the middle 99% of dark pixel positions on each axis to limit border noise. Compare full and cropped 64-bit perceptual hashes, retaining the smaller Hamming distance. For distances up to 16, compare normalized ink on 128 by 160 crops across shifts up to six pixels in either axis. Flag similarity of at least 0.75, or at least 0.60 when distance is at most 6. The second rule retains close layouts with scan noise. These are screening heuristics, not calibrated probabilities.

One-to-one page matching prioritizes coverage then similarity, allowing page reordering. A near candidate covers both PDFs fully. Partial candidates have unmatched pages. Large rotations, changed crops and degraded scans may escape detection.
## Completed review

Use [final_groups.json](final_groups.json) for split planning. The preliminary groups above are retained for audit. See [visual review](visual_review.md) and [pair decisions](reviewed_pairs.csv).

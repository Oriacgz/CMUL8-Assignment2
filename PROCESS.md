# Process log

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

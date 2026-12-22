# CMUL8-Assignment2

## Frozen invoice split

The [frozen allocation](data/split.json) in commit `732a251` assigns 200 PDFs (315 pages) to development and 150 PDFs (226 pages) to testing.

- The [per-document manifest](data/split_manifest.json) lists each ID, reviewed duplicate group, partition, layout family, page count and sampling stratum.
- The [selection rationale](data/split_rationale.md) explains seed `20261223`, proportional sampling and coverage. Scan quality was not measured or used for allocation.
- The [duplicate review](artifacts/duplicates/visual_review.md) and [process log](PROCESS.md) document the decisions before the freeze.

Run `python scripts/validate_split.py` from the repository root to verify the frozen allocation and report its commit and SHA-256. Use `python scripts/validate_split.py --partition dev` to supply development IDs to downstream code. Reserve test IDs for frozen evaluation. See [split usage](data/split.md) for details.

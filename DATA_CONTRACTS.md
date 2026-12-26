# Invoice data contracts

## Normalization

Use [normalize(field, value)](src/invoice/normalize.py) for both predictions and references with the [five canonical field names](artifacts/chosen_fields.json). Keep raw text and boxes unchanged. Each function returns a pair of the normalized string and a list of flags. A missing input returns `(None, [])`. An unlabeled field is unknown.

### Dates

Return a calendar-valid `YYYY-MM-DD` date. Accept that form directly. Match English month names by their first three letters regardless of case, including `Novemer` and `SEPT.`. For numeric dates, a first component above 12 means day-first and a second above 12 means month-first. If both are at most 12, use month-first and flag `ambiguous` only when swapping them would change the date. Equal components give the same date either way.

The approved pivot is 50. Years 00–49 map to 2000–2049 and 50–99 to 1950–1999. If parsing fails, trim and collapse whitespace, keep the text and flag `unparseable`.

After parsing, append `out_of_observed_range` for years before 1970 or after 2010. Keep the normalized date and any existing flags. Both endpoints are included. Unparseable text is excluded from the range check.

Of 196 DEV date labels, 46 unambiguous four-digit-year dates span 1977–2002. With the pivot, 144 unambiguous dates span 1977–2003. The remaining labels comprise 51 ambiguous numeric dates and one unparseable value. **0 of 195 parsed dates** received `out_of_observed_range`, including all ambiguous dates in the check.

### Amounts

For `total_amount` and `amount_due`, remove whitespace, a leading dollar sign and thousands commas. Strip trailing letters such as `CR` and `T` and flag `trailing_letters`. Do not infer a negative sign. The final period marks the decimal point. Pad missing fractional digits to two places. Compare valid amounts exactly using decimal arithmetic, without floating-point tolerance.

| DEV input | Output | Flags |
|---|---|---|
| `$15.769.00` | `15769.00` | `multiple_periods` |
| `48.1` | `48.10` | none |
| `5,788.50CR` | `5788.50` | `trailing_letters` |
| `1,66667` | `166667` | `unparseable` |

The comma in `1,66667` does not mark a valid thousands group. Keep the digits without guessing a decimal position. An `unparseable` result is text and must not enter decimal comparison.

### Identifiers

For `invoice_number` and `purchase_order_number`, uppercase the text, remove whitespace and strip one leading `#`. Preserve leading zeros and other punctuation. The literal `NONE` remains `NONE` with flag `literal_none`. It occurs in the purchase order annotations of `fqcm0034`, `qljn0026` and `xlwv0042`.

## Known annotation issues

### First-page reference coverage

The annotation JSON has no page index. The dataset download script renders only page 1 at 200 DPI. In all 42 multipage DEV PDFs, reference dimensions agreed with the first page within two pixels. Page 1 is therefore inferred for the 132 chosen-field annotations in those documents. Later pages have no separate reference coverage. Missing labels do not establish absence.

### Two date labels in hmfk0009

Both annotations share the same invoice-date key. Keep both raw records. Coordinates below are original value boxes in reference-image pixels, ordered as xmin, ymin, xmax, ymax.

| Raw date label | Inferred page | Value box | Normalized value | Flags |
|---|---:|---|---|---|
| `2/26/98` | 1 | `[968, 355, 1077, 399]` | `1998-02-26` | none |
| `12315` | 1 | `[1248, 365, 1339, 401]` | `12315` | `unparseable` |

## DEV reference conversion

Run [the converter](src/invoice/references.py) from the repository root using the README command. Both conversion and scoring call the committed v2 loader in a separate process with `--partition dev`. Conversion opens only the returned IDs, reads the matching PDF page counts and writes [dev.jsonl](data/references/dev.jsonl). Source annotations stay unchanged.

Each UTF-8 line is one PDF with `id`, `page_count`, `references` and `unknown`. A reference occurrence includes the canonical `field`, verbatim `raw_text`, `normalized_value`, `flags`, one-based `page`, `box`, `image_width` and `image_height`. The original dimensions are height, width, channels. The reference box uses pixel edges [x1, y1, x2, y2] from the top left. The dataset label purchase_order maps to purchase_order_number. Each of the five fields is either represented by one or more occurrences or listed in `unknown`. The 200 DEV PDFs contain 647 occurrences in 646 labeled document-field combinations and 354 unknown combinations.

## Scoring saved predictions

The [scorer](src/invoice/score.py) reads the converted references and saved UTF-8 JSONL predictions. Both prediction files use the same DEV document IDs. IDs outside the frozen partition fail validation. Missing documents and null or blank predictions contribute no predictions.

- `--proposals` contains one occurrence per line with `id`, `field`, string `value`, `page`, `box`, `image_width` and `image_height`. Use the proposal's page-image pixel coordinates with the same origin and axis order as the references. Additional metadata such as a proposal ID is preserved in disagreements.
- Optional `--extractions` supplies one record per PDF with `id` and a `fields` object containing all five canonical keys, each a string or null. When supplied, this file alone determines value scores. Joint scoring always uses proposals. Without this file both metrics evaluate proposal occurrences. Check `value_source` before comparing runs.
- Predictions go through the same normalizer as references. Compare normalized strings exactly. Two-decimal strings implement exact amount equality. An unparseable value can match only by exact cleaned text. No guessing or tolerance applies.
- For each labeled document-field combination, find a maximum-cardinality one-to-one matching independently for each metric. Value matching requires equality only. Joint matching also requires the correct page and intersection over union (IoU) of at least 0.50. Scale x by reference width divided by prediction width and y by the corresponding height ratio. The implementation cross-multiplies to avoid rounding. IoU is intersection area divided by union area, using continuous pixel edges without adding one. A missing box cannot earn joint credit.
- A matched pair is correct (TP). Each unmatched prediction is incorrect (FP), including extra duplicate predictions. Each unmatched reference is missed (FN). A wrong prediction against one reference yields one FP and one FN. Both hmfk0009 date references count separately. A single selected date can match at most one, even if it is the valid date. The other counts as missed. The two unparseable references remain in the main metrics.
- Exclude all predictions for unknown document-field combinations from both metrics. Report excluded combinations and ignored predictions separately. For labeled fields, later-page predictions can match a value but cannot match a page-1 box. Treat joint scores on multipage documents with care given the reference coverage.
- Precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2TP / (2TP + FP + FN). A zero denominator returns zero. Micro metrics pool counts across fields before division.

`results.json` stores split provenance, per-field and micro metrics for `value` and `joint`, unknown counts, and counts of flagged references matched by each metric. The `ambiguous` and `unparseable` breakdowns include entire document-field combinations containing those flags, so both dates in hmfk0009 appear in its date breakdown. Use `reference_flags` for the exact flagged occurrences. The `multipage` breakdown includes all labeled fields on PDFs with multiple pages. Breakdowns may overlap.

`disagreements.jsonl` contains one line per document with at least one disagreement. Each issue identifies the field and metric and lists missed references and incorrect predictions. A perfect run produces an empty file.

### Secondary view excluding known-bad references

The primary results and disagreements retain all 647 occurrences. The separate `excluding_known_bad_references` object lists the excluded occurrences and recomputes the metrics using the same predictions against 645 references. Exclusion requires an exact document ID, field and raw text match.

- Removing `hmfk0009` / `invoice_date` / `12315` leaves the valid date labeled. A prediction of `12315` is therefore a false positive in this view.
- Removing `fjvp0060` / `amount_due` / `1,66667` leaves that field unknown. Its predictions are ignored in this view.

The source annotations and saved DEV references remain unchanged. The shared `split` object identifies the partition, manifest SHA-256 and Git commit that froze the manifest.

## Preserved DEV baseline (baseline-v1)

Tesseract reads grayscale pages at 200 DPI with English data, PSM 3 and one CPU thread. Each OCR record stores one-based page numbers, pixel dimensions and words with raw text, confidence, Tesseract block/paragraph/line IDs and top-left-origin pixel boxes. OCR failures are logged with document and page where available. An incomplete document gets an error entry, a null extraction and no proposals.

The [baseline](src/invoice/baseline.py) finds the longest matching keyword phrase at each position in an OCR line. It considers date spans up to three words, numeric amounts with a dollar sign, comma or period, and single-token identifiers containing a digit. A compatible value must lie to the right with vertical overlap or below within three text heights and a horizontal margin of 5% of page width.

Every distinct candidate occurrence is retained in proposals.jsonl. If multiple anchors point to the same field, text and box on a page, keep the nearest anchor. Repeated values in different boxes or pages stay separate. Distance in pixels uses the right edge and vertical midpoint for rightward matches, or the bottom edge and left alignment for downward matches. Each proposal records its unique ID, rule version, anchor, distance and geometry.

For each field prefer any candidate on page 1 because that is the only page covered by references. Among these candidates, or across all later pages if page 1 has none, select the smallest distance. Break ties by earlier page, top, left, then proposal ID. Frequency and OCR confidence do not affect selection. Save the selected text or null in extractions.jsonl. Score the single selection for value and all retained occurrences for joint performance.

## Improved-v2 DEV candidates and review proposals

Run `uv run python -m invoice.improved --version improved-v2`. The default remains
improved-v1 for reproducibility. Files below live in `artifacts/dev/improved-v2/`.

- `candidates_archive.jsonl` preserves every ranked occurrence before filtering.
  Each row has `record_type=candidate`, the improved-v1 ranker version and a
  unique `candidate_id` equal to the historical v1 proposal ID. This archive is
  for analysis only. Never import it into Label Studio or score it as proposals.
- `proposals.jsonl` is the sole v2 input for Label Studio suggestions and joint
  scoring. Each retained occurrence has `rule_version=improved-v2`, a unique
  v2 `proposal_id` and its source `candidate_id`. Preserve the document ID, field,
  raw value, one-based page, padded pixel box, image dimensions, OCR confidence
  and out-of-fold logistic confidence. The latter is a ranking score in [0,1]
  for normalized value matching, without calibration for box accuracy.
- Per PDF and field, discard confidence below 0.25. If any eligible occurrence
  is on page 1, restrict to page 1, otherwise consider all eligible later pages.
  Keep the highest confidence occurrence, breaking ties by original page and OCR
  order. Equal text at different locations remains distinct in the archive.
- `extractions.jsonl` contains one record per PDF. Each field is the retained
  value or null. A PDF with no proposals still has an extraction record.
  `errors.jsonl` records failures. `run.json` includes the filter, fold assignment,
  split identity, candidate and proposal counts. Unknown fields count toward
  review volume and remain excluded from scoring.

## Label Studio DEV import

Run `uv run python -m invoice.label_studio_import` with the saved DEV PDFs.
The [original JSON array](artifacts/dev/label_studio/tasks.json) is write-once.
Rebuilding checks its content and refuses differences. Keep reviewed exports and
changes separate. Use the [XML controls](label_studio/labeling_config.xml)
and [local setup](label_studio/README.md).

Each distinct improved-v2 proposal page produces one task. The stable
`data.task_id` is `<document_id>_p<page>`, independent of the numeric database ID.
Data includes document_id, one-based page and image URL
`/data/local-files/?d=pages/<task_id>.png` relative to the data/work serving root.
Render at 200 DPI in grayscale with PDF annotations off, matching the OCR
dimensions. Only proposal pages have tasks. Never commit the local page images.

One prediction per page has model_version improved-v2. Each proposal produces
two linked result entries with the same region ID (proposal_id), to_name image,
original_width W, original_height H, zero rotation and meta containing
proposal_id, candidate_id and confidence. The field control uses rectanglelabels
with one label. The value control uses textarea with a one-element text array.
Preserve the region ID when editing and use the original import to restore links
if the exported metadata is incomplete.

For unrotated top-left pixel corners [x1,y1,x2,y2], use percentages without
intermediate rounding. Label Studio width and height are extents.

```text
x = 100*x1/W              y = 100*y1/H
width = 100*(x2-x1)/W     height = 100*(y2-y1)/H
x1 = round(x*W/100)       y1 = round(y*H/100)
x2 = round((x+width)*W/100)
y2 = round((y+height)*H/100)
```

Run `uv run python -m invoice.review_manifest` for the [review sample](artifacts/dev/label_studio/review_manifest.json).
The loader returns only DEV strata. It replaces the five ID-based layout names
with layout-1 through layout-5 in sorted family order and preserves null for other layouts.
Selection favors coverage of layout, page
count, quality and reference comparisons. A missing case requires a reference
on an imported page and no field proposal anywhere in the PDF. Low IoU requires
the right normalized value and page but overlap below 0.50. These comparisons
guide selection only. They are not reviewer actions.

## Submitted Label Studio changes

Run `uv run python -m invoice.review_changes` from the repository root.
Compare [original tasks](artifacts/dev/label_studio/tasks.json) with the
[reviewed export](artifacts/dev/label_studio/reviewed_export.json).
Only submitted annotations on matching frozen DEV tasks participate. Ignore
drafts, canceled annotations and ground-truth entries. An unreviewed task
generates no rejections. Compare each submission independently.

[changes.jsonl](artifacts/dev/label_studio/changes.jsonl) has one row per
original occurrence or manual addition per submission. The stable change ID
combines the page task key, numeric annotation ID and region ID. The numeric
Label Studio task ID is separate. Link rectangle and text by region ID, then
link to the original via meta.proposal_id. Ambiguous or missing prediction
links halt generation before writing. Never guess from nearby coordinates.

Compare exact exported text and integer pixel corners using the inverse
conversion above. Unchanged pairs are accepted. Changes to text, geometry
or both give value_corrected, box_corrected or value_and_box_corrected.
An omitted original is rejected with null after fields. A new manual region
without a proposal ID is added with null proposal_id and before fields.
Deletion and redraw remain separate events. Acceptance describes an unchanged
region in a submission and does not establish agreement with the reference.

The [reference comparison](reports/dev/label_studio/reference_comparison.json)
uses shared normalization and page-specific IoU ≥ 0.50. Null comparison states
mean the region is absent on that side or no same-page reference exists.
See [review findings](reports/dev/label_studio/review_findings.md).

### Verbatim submitted change examples

```jsonl
{"change_id": "qzmg0129_p1:1:improved-v2-qzmg0129-p1-15", "task_id": "qzmg0129_p1", "document_id": "qzmg0129", "page": 1, "field": "invoice_date", "proposal_id": "improved-v2-qzmg0129-p1-15", "label_studio_task_id": 149, "annotation_id": 1, "region_id": "improved-v2-qzmg0129-p1-15", "action": "accepted", "before_value": "November 14, 1983", "before_box": [239, 422, 535, 462], "after_value": "November 14, 1983", "after_box": [239, 422, 535, 462]}
{"change_id": "jhnk0189_p1:2:improved-v2-jhnk0189-p1-196", "task_id": "jhnk0189_p1", "document_id": "jhnk0189", "page": 1, "field": "amount_due", "proposal_id": "improved-v2-jhnk0189-p1-196", "label_studio_task_id": 57, "annotation_id": 2, "region_id": "improved-v2-jhnk0189-p1-196", "action": "rejected", "before_value": "$181.00", "before_box": [757, 1209, 849, 1230], "after_value": null, "after_box": null}
{"change_id": "qzmg0129_p1:1:improved-v2-qzmg0129-p1-35", "task_id": "qzmg0129_p1", "document_id": "qzmg0129", "page": 1, "field": "purchase_order_number", "proposal_id": "improved-v2-qzmg0129-p1-35", "label_studio_task_id": 149, "annotation_id": 1, "region_id": "improved-v2-qzmg0129-p1-35", "action": "value_corrected", "before_value": "276A", "before_box": [764, 821, 839, 856], "after_value": "216A", "after_box": [764, 821, 839, 856]}
{"change_id": "jhnk0189_p1:2:improved-v2-jhnk0189-p1-205", "task_id": "jhnk0189_p1", "document_id": "jhnk0189", "page": 1, "field": "total_amount", "proposal_id": "improved-v2-jhnk0189-p1-205", "label_studio_task_id": 57, "annotation_id": 2, "region_id": "improved-v2-jhnk0189-p1-205", "action": "box_corrected", "before_value": "80000.00", "before_box": [1339, 1318, 1432, 1338], "after_value": "80000.00", "after_box": [1339, 1516, 1432, 1546]}
{"change_id": "qzmg0129_p1:1:wy8juWVJVF", "task_id": "qzmg0129_p1", "document_id": "qzmg0129", "page": 1, "field": "invoice_number", "proposal_id": null, "label_studio_task_id": 149, "annotation_id": 1, "region_id": "wy8juWVJVF", "action": "added", "before_value": null, "before_box": null, "after_value": "1543-1", "after_box": [442, 888, 548, 920]}
```

## Validated DEV examples

These complete records come from DEV document `kfkh0042`. Only whitespace
has been reformatted. JSONL line numbers start at 1 and array indexes at 0.
Each schema targets one record. The validator unwraps the Label Studio arrays.

The frozen proposal files use `id` as the document identifier. The proposal
schema also accepts `document_id` and either `rule_version` or `model_version`.
If both document keys appear, their values must agree. Archived candidates
have their own schema and carry a candidate ID instead of a proposal ID.

Draft 2020-12 describes types, required keys and coordinate ranges. The Python
validator also checks strict corner ordering and page bounds. Proposal boxes
use the OCR page dimensions. Reference boxes use the annotation image size.
For example, kgpj0035 page 1 has a 1699 × 2194 reference frame and a 1698 × 2194
OCR frame. The scorer rescales before measuring IoU. No source record is rewritten.

### Extraction

[Source](artifacts/dev/improved-v2/extractions.jsonl), line 66 · [Schema](schemas/extraction.schema.json)

```json
{
  "id": "kfkh0042",
  "filename": "kfkh0042.pdf",
  "fileurl": "https://www.industrydocuments.ucsf.edu/docs/kfkh0042",
  "fields": {
    "invoice_number": null,
    "invoice_date": "4/16/91",
    "total_amount": "$892.99",
    "amount_due": null,
    "purchase_order_number": null
  }
}
```

### Proposal

[Source](artifacts/dev/improved-v2/proposals.jsonl), line 210 · [Schema](schemas/proposal.schema.json)

```json
{
  "id": "kfkh0042",
  "field": "invoice_date",
  "value": "4/16/91",
  "page": 1,
  "box": [
    249,
    189,
    424,
    232
  ],
  "image_width": 2514,
  "image_height": 3240,
  "rule_version": "improved-v2",
  "proposal_id": "improved-v2-kfkh0042-p1-17",
  "ocr_confidence": 94.0,
  "confidence": 0.4227106753278503,
  "candidate_id": "improved-v1-kfkh0042-p1-17"
}
```

### Reference

[Source](data/references/dev.jsonl), line 66 · [Schema](schemas/reference.schema.json)

```json
{
  "id": "kfkh0042",
  "page_count": 2,
  "references": [
    {
      "field": "invoice_date",
      "raw_text": "4/16/91",
      "normalized_value": "1991-04-16",
      "flags": [],
      "page": 1,
      "box": [
        231,
        167,
        435,
        241
      ],
      "image_width": 2514,
      "image_height": 3240
    },
    {
      "field": "invoice_number",
      "raw_text": "G6826691",
      "normalized_value": "G6826691",
      "flags": [],
      "page": 1,
      "box": [
        1668,
        182,
        1886,
        238
      ],
      "image_width": 2514,
      "image_height": 3240
    },
    {
      "field": "total_amount",
      "raw_text": "$392.99",
      "normalized_value": "392.99",
      "flags": [],
      "page": 1,
      "box": [
        2042,
        345,
        2238,
        408
      ],
      "image_width": 2514,
      "image_height": 3240
    }
  ],
  "unknown": [
    "amount_due",
    "purchase_order_number"
  ]
}
```

### Task

[Source](artifacts/dev/label_studio/tasks.json), index 63 · [Schema](schemas/task.schema.json)

```json
{
  "data": {
    "task_id": "kfkh0042_p1",
    "document_id": "kfkh0042",
    "page": 1,
    "image": "/data/local-files/?d=pages/kfkh0042_p1.png"
  },
  "predictions": [
    {
      "model_version": "improved-v2",
      "result": [
        {
          "id": "improved-v2-kfkh0042-p1-17",
          "to_name": "image",
          "original_width": 2514,
          "original_height": 3240,
          "image_rotation": 0,
          "meta": {
            "proposal_id": "improved-v2-kfkh0042-p1-17",
            "candidate_id": "improved-v1-kfkh0042-p1-17",
            "confidence": 0.4227106753278503
          },
          "from_name": "field",
          "type": "rectanglelabels",
          "value": {
            "x": 9.904534606205251,
            "y": 5.833333333333333,
            "width": 6.961018297533811,
            "height": 1.3271604938271604,
            "rotation": 0,
            "rectanglelabels": [
              "invoice_date"
            ]
          }
        },
        {
          "id": "improved-v2-kfkh0042-p1-17",
          "to_name": "image",
          "original_width": 2514,
          "original_height": 3240,
          "image_rotation": 0,
          "meta": {
            "proposal_id": "improved-v2-kfkh0042-p1-17",
            "candidate_id": "improved-v1-kfkh0042-p1-17",
            "confidence": 0.4227106753278503
          },
          "from_name": "value",
          "type": "textarea",
          "value": {
            "text": [
              "4/16/91"
            ]
          }
        }
      ]
    }
  ]
}
```

### Annotation

[Source](artifacts/dev/label_studio/reviewed_export.json), index 3, annotations[0] · [Schema](schemas/annotation.schema.json)

```json
{
  "id": 5,
  "completed_by": 1,
  "result": [
    {
      "original_width": 2514,
      "original_height": 3240,
      "image_rotation": 0,
      "value": {
        "x": 9.904534606205251,
        "y": 5.833333333333333,
        "width": 6.961018297533811,
        "height": 1.3271604938271604,
        "rotation": 0,
        "rectanglelabels": [
          "invoice_date"
        ]
      },
      "meta": {
        "proposal_id": "improved-v2-kfkh0042-p1-17",
        "candidate_id": "improved-v1-kfkh0042-p1-17",
        "confidence": 0.4227106753278503
      },
      "id": "improved-v2-kfkh0042-p1-17",
      "from_name": "field",
      "to_name": "image",
      "type": "rectanglelabels",
      "origin": "prediction"
    },
    {
      "original_width": 2514,
      "original_height": 3240,
      "image_rotation": 0,
      "value": {
        "x": 9.904534606205251,
        "y": 5.833333333333333,
        "width": 6.961018297533811,
        "height": 1.3271604938271604,
        "rotation": 0,
        "text": [
          "4/16/91"
        ]
      },
      "meta": {
        "proposal_id": "improved-v2-kfkh0042-p1-17",
        "candidate_id": "improved-v1-kfkh0042-p1-17",
        "confidence": 0.4227106753278503
      },
      "id": "improved-v2-kfkh0042-p1-17",
      "from_name": "value",
      "to_name": "image",
      "type": "textarea",
      "origin": "prediction"
    },
    {
      "original_width": 2514,
      "original_height": 3240,
      "image_rotation": 0,
      "value": {
        "x": 66.76612887323033,
        "y": 5.7138496727703245,
        "width": 7.854838690968279,
        "height": 1.5236932460720851,
        "rotation": 0,
        "rectanglelabels": [
          "invoice_number"
        ]
      },
      "id": "Di3upVBmVZ",
      "from_name": "field",
      "to_name": "image",
      "type": "rectanglelabels",
      "origin": "manual"
    },
    {
      "original_width": 2514,
      "original_height": 3240,
      "image_rotation": 0,
      "value": {
        "x": 66.76612887323033,
        "y": 5.7138496727703245,
        "width": 7.854838690968279,
        "height": 1.5236932460720851,
        "rotation": 0,
        "text": [
          "G6826691"
        ]
      },
      "id": "Di3upVBmVZ",
      "from_name": "value",
      "to_name": "image",
      "type": "textarea",
      "origin": "manual"
    },
    {
      "original_width": 2514,
      "original_height": 3240,
      "image_rotation": 0,
      "value": {
        "x": 82.7773759549094,
        "y": 10.595109821794116,
        "width": 5.940221760044778,
        "height": 1.4964844381065134,
        "rotation": 0,
        "rectanglelabels": [
          "total_amount"
        ]
      },
      "id": "pXovmeTEJs",
      "from_name": "field",
      "to_name": "image",
      "type": "rectanglelabels",
      "origin": "manual"
    },
    {
      "original_width": 2514,
      "original_height": 3240,
      "image_rotation": 0,
      "value": {
        "x": 82.7773759549094,
        "y": 10.595109821794116,
        "width": 5.940221760044778,
        "height": 1.4964844381065134,
        "rotation": 0,
        "text": [
          "392.99"
        ]
      },
      "id": "pXovmeTEJs",
      "from_name": "value",
      "to_name": "image",
      "type": "textarea",
      "origin": "manual"
    }
  ],
  "was_cancelled": false,
  "ground_truth": false,
  "created_at": "2026-12-25T11:23:17.056929Z",
  "updated_at": "2026-12-25T11:23:17.056929Z",
  "draft_created_at": "2026-12-25T11:21:39.225831Z",
  "lead_time": 169.038,
  "prediction": {
    "id": 462,
    "result": [
      {
        "id": "improved-v2-kfkh0042-p1-17",
        "to_name": "image",
        "original_width": 2514,
        "original_height": 3240,
        "image_rotation": 0,
        "meta": {
          "proposal_id": "improved-v2-kfkh0042-p1-17",
          "candidate_id": "improved-v1-kfkh0042-p1-17",
          "confidence": 0.4227106753278503
        },
        "from_name": "field",
        "type": "rectanglelabels",
        "value": {
          "x": 9.904534606205251,
          "y": 5.833333333333333,
          "width": 6.961018297533811,
          "height": 1.3271604938271604,
          "rotation": 0,
          "rectanglelabels": [
            "invoice_date"
          ]
        }
      },
      {
        "id": "improved-v2-kfkh0042-p1-17",
        "to_name": "image",
        "original_width": 2514,
        "original_height": 3240,
        "image_rotation": 0,
        "meta": {
          "proposal_id": "improved-v2-kfkh0042-p1-17",
          "candidate_id": "improved-v1-kfkh0042-p1-17",
          "confidence": 0.4227106753278503
        },
        "from_name": "value",
        "type": "textarea",
        "value": {
          "text": [
            "4/16/91"
          ]
        }
      }
    ],
    "model_version": "improved-v2",
    "created_ago": "59 minutes",
    "score": null,
    "cluster": null,
    "neighbors": null,
    "mislabeling": 0.0,
    "created_at": "2026-12-25T10:23:30.807165Z",
    "updated_at": "2026-12-25T10:23:30.807165Z",
    "model": null,
    "model_run": null,
    "task": 64,
    "project": 1
  },
  "result_count": 3,
  "unique_id": "d68caf5d-a9e8-401c-86da-a4b62715bb0a",
  "import_id": null,
  "last_action": null,
  "bulk_created": false,
  "task": 64,
  "project": 1,
  "updated_by": 1,
  "parent_prediction": 462,
  "parent_annotation": null,
  "last_created_by": null
}
```

### Change

[Source](artifacts/dev/label_studio/changes.jsonl), line 15 · [Schema](schemas/change.schema.json)

```json
{
  "change_id": "kfkh0042_p1:5:improved-v2-kfkh0042-p1-17",
  "task_id": "kfkh0042_p1",
  "document_id": "kfkh0042",
  "page": 1,
  "field": "invoice_date",
  "proposal_id": "improved-v2-kfkh0042-p1-17",
  "label_studio_task_id": 64,
  "annotation_id": 5,
  "region_id": "improved-v2-kfkh0042-p1-17",
  "action": "accepted",
  "before_value": "4/16/91",
  "before_box": [
    249,
    189,
    424,
    232
  ],
  "after_value": "4/16/91",
  "after_box": [
    249,
    189,
    424,
    232
  ]
}
```

### Candidate

[Source](artifacts/dev/improved-v2/candidates_archive.jsonl), line 25541 · [Schema](schemas/candidate.schema.json)

```json
{
  "id": "kfkh0042",
  "field": "total_amount",
  "value": "1",
  "page": 1,
  "box": [
    1969,
    22,
    2002,
    62
  ],
  "image_width": 2514,
  "image_height": 3240,
  "rule_version": "improved-v1",
  "ocr_confidence": 94.0,
  "confidence": 0.0012402487227142942,
  "record_type": "candidate",
  "candidate_id": "improved-v1-kfkh0042-p1-1"
}
```

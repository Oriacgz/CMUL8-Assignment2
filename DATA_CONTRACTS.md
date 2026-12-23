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
| `$15.769.00` | `15769.00` | none |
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

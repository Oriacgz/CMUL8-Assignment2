# DEV review findings

The [submitted export](../../../artifacts/dev/label_studio/reviewed_export.json)
contains seven page-one tasks, one annotation each. The sample was selected for
review cases. These comparisons describe those seven pages only. No outcome
was inferred from a screenshot or from an unsubmitted draft.

[Change records](../../../artifacts/dev/label_studio/changes.jsonl) ·
[Reference comparisons by change ID](reference_comparison.json)

## Coverage and agreement

Of 16 original proposals, ten were unchanged, three were absent from the
submitted annotations, one changed text, and two changed boxes. Thirteen new
regions bring the final region count to 26. There were no combined corrections
or unresolved links. A manually redrawn region has a new identity even when
the same field was removed from that page.

| Final regions | With DEV label | Normalized value matches | Value and box match | Unknown |
|---|---:|---:|---:|---:|
| Accepted | 9 | 8 | 5 | 1 |
| Corrected or added | 13 | 9 | 8 | 3 |
| All | 22 | 17 | 13 | 4 |

Each labeled field on these reviewed pages has a single reference. A joint
match requires equal normalized text on that page and box IoU at least 0.50.
The counts above compare surviving regions. They do not measure recall.

## Where corrections and additions agree

| DEV page | Evidence |
|---|---|
| hfhv0061_p1 | The original date 03/14/98 was removed. The new 02/09/98 and total 1414.4 match both value and box. |
| jhnk0189_p1 | Moving the 80000.00 total changed a failed joint match into a pass. The new date 21/09/2000 matches the value but falls below the box threshold. |
| kfkh0042_p1 | Added invoice G6826691 and total 392.99 match value and box. |
| phfm0045_p1 | Added amount due 740 matches 740.00 after normalization and passes the box threshold. |
| qzmg0129_p1 | Purchase order 276A was changed to 216A. That edit and added invoice 1543-1 match both value and box. |

## Five final value disagreements

Visual inspection of the corresponding DEV scan areas supports the reference
readings below. These observations do not alter the submissions or references.

| DEV page | Field | Submitted | DEV reference | Scan observation |
|---|---|---|---|---|
| fhhh0144_p1 | invoice_date | August 10 1986 | August 10, 1984 | The original August 20, 1984 was removed. The new box covers the printed August 10, 1984. The day is corrected but the year differs. |
| jhnk0189_p1 | invoice_number | 0362 | ATT/0362 | The new box covers only the numeric suffix of the printed invoice number. |
| lhxp0073_p1 | invoice_number | 003462 | 00341 | The box was adjusted while retaining the predicted text. The invoice-number line reads 00341. |
| lhxp0073_p1 | invoice_date | 11/09/86 | 11-06-86 | The added date is visible in the table. The invoice header above it has a different date, 11-06-86. |
| phfm0045_p1 | invoice_number | 84237 | 86237 | The original prediction was retained. The second digit on the scan appears to be 6. |

## Other limitations

- Three unchanged regions have matching values but IoU below 0.50. These are
  the totals on fhhh0144_p1 and qzmg0129_p1 and the date on kfkh0042_p1.
- No submitted purchase order covers the hfhv0061_p1 reference 98020228.
  There was no original proposal for that field, so it generates no action.
- The retained amount due on fhhh0144_p1, added amount due on hfhv0061_p1,
  and added totals on lhxp0073_p1 and phfm0045_p1 have no corresponding label.
  The removed $181.00 amount due on jhnk0189_p1 also lacks a reference.
  Unknown labels cannot establish whether these decisions were correct.

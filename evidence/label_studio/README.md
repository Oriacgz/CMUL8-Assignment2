# Label Studio review screenshots

Captures 01, 02, 04 and 06 show DEV task **149**, **qzmg0129_p1**.
The rejection and box correction are on DEV task **57**, **jhnk0189_p1**. These are draft
screenshots taken before final approval. The screenshots
exclude browser tabs and account details. Compare with the [original import](../../artifacts/dev/label_studio/tasks.json).

| Capture | Visible evidence |
|---|---|
| [01 · Loaded](01_loaded.png) | The improved-v2 prediction view shows the original four suggestions on the scan. Captured by reopening the prediction after review had begun. |
| [02 · Retained date](02_accepted.png) | The selected invoice date still reads November 14, 1983 in the annotation view. This illustrates an unchanged suggestion. A reviewed export is needed to verify final submission. |
| [03 · Rejected](03_rejected.png) | Task 57. Removed the [suggested $181.00 amount due](03_before.png) from a line-item note. The corrected invoice total remains. |
| [04 · Corrected text](04_value_corrected.png) | Task 149. The purchase order now reads 216A, replacing [the original 276A](po_original.png). The box is unchanged. |
| [05 · Corrected box](05_box_corrected.png) | Task 57. The 80000.00 region moved from the [gross total](05_before.png) to the final invoice total below VAT. The box height increased to fit the digits. |
| [06 · Missing field added](06_missing_added.png) | The annotation view shows the fifth region, invoice number 1543-1, selected beside the printed invoice number. |

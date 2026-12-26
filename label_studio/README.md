# Review improved-v2 suggestions locally

Use PowerShell from the repository root. The existing separate installation uses
Label Studio 1.23.2. If setting up another machine without that environment, run
`uv venv --python 3.11 .label-studio-venv` followed by
`uv pip install --python .\.label-studio-venv\Scripts\python.exe "label-studio==1.23.2"`.
Keep session credentials in the UI only.

## Prepare the files

The [original import](../artifacts/dev/label_studio/tasks.json) and
[review manifest](../artifacts/dev/label_studio/review_manifest.json) are already
prepared. On another checkout, supply the authorized DEV PDFs in data/raw and run
the following before the image integration test. The converter renders pages
at 200 DPI in `data/work/pages/` and verifies the existing task file without overwriting it.
Run `uv run python -m invoice.label_studio_import` with downloaded DEV PDFs in `data/raw/`.
Rendering requires no Label Studio installation or running server.

```powershell
uv sync --locked
uv run python -m invoice.label_studio_import
uv run python -m invoice.review_manifest
uv run python -m unittest discover -s tests -v
```

## Start the local server

Stop any existing instance before restarting it with the storage settings.
Run these commands in one PowerShell session and leave it running.

```powershell
Set-Location 'C:\Users\papoo\Documents\CMUL8-Assignment2'
$env:LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED = 'true'
$env:LABEL_STUDIO_LOCAL_FILES_DOCUMENT_ROOT = (Resolve-Path .\data\work).Path
$env:LABEL_STUDIO_BASE_DATA_DIR = Join-Path $PWD '.label-studio-data'
uv run --no-sync --no-env-file .\.label-studio-venv\Scripts\label-studio.exe start --port 8080
```

Use [localhost](http://localhost:8080) on this machine. Restrict access to the
local machine. The serving root is the parent of pages. Keep only authorized
review assets under it, never point it at the repository or raw PDFs.
See [local storage](https://labelstud.io/guide/storage_local) and
[startup options](https://labelstud.io/guide/start).

## Create and import

1. Sign in locally. Click **Create**, name the project **Invoice DEV improved-v2**,
   and open **Labeling Setup** (or **Settings → Labeling Interface** after saving).
2. In a second PowerShell window at the repo root, run
   `Get-Content -Raw .\label_studio\labeling_config.xml | Set-Clipboard`.
   Switch to **Code**, replace the template with the [XML](labeling_config.xml),
   and save. The five colored rectangle labels share a per-region value editor.
3. In **Settings → Cloud Storage**, add source storage of type **Local files**.
   Set the absolute path to the output of
   `(Resolve-Path .\data\work\pages).Path`. Save without syncing or scheduling
   sync. The JSON import creates the tasks. Syncing images separately can create
   duplicates without predictions.
4. In **Data Manager → Import → Upload Files**, select
   `artifacts\dev\label_studio\tasks.json` and confirm **Import** once.
   Expect 199 page tasks for 195 PDFs and 661 regions. Under **Settings →
   Annotation**, enable use of predictions for pre-labeling and select
   **improved-v2** if offered. See [importing predictions](https://labelstud.io/guide/predictions).
5. Find **qzmg0129_p1** using the task_id data column. Confirm the scan loads,
   labels align with the page and clicking a region shows its editable text.
   If an image fails to load, check that the root ends in work and the storage
   path ends in pages. Do not import a second copy to troubleshoot.
6. Use the 15 task keys for the 12 PDFs in the review manifest. Compare each
   region and any omissions against the scan independently. The manifest
   describes sampling evidence only. Save human annotations separately and
   export as native JSON to a new file. Never replace tasks.json. Keep scans,
   runtime data and credentials out of Git.

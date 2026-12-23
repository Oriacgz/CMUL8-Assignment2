"""Fetch the pre-split UCSF PDF inventory without accessing annotations."""

import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
import requests
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[2]
ATTEMPTS = 4


def valid_pdf(path):
    try:
        with path.open("rb") as stream:
            if b"%PDF-" not in stream.read(1024):
                return False
            stream.seek(max(0, path.stat().st_size - 4096))
            if b"%%EOF" not in stream.read():
                return False
        with pymupdf.open(path) as doc:
            return doc.is_pdf and doc.page_count > 0
    except (pymupdf.FileDataError, RuntimeError):
        return False


class InvalidPDF(ValueError):
    pass


def fetch(session, url, destination):
    with TemporaryDirectory(dir=destination.parent) as folder:
        path = Path(folder) / destination.name
        with session.get(url, stream=True, timeout=(10, 60)) as response:
            response.raise_for_status()
            with path.open("wb") as tmp:
                for chunk in response.iter_content(65536):
                    tmp.write(chunk)
        if not valid_pdf(path):
            raise InvalidPDF("Invalid or incomplete PDF")
        path.replace(destination)


def download(session, doc_id, raw, log):
    # Public dataset endpoint used by UCSF's Industry Documents viewer.
    url = f"https://ucsf-idl-dataset.s3.us-east-1.amazonaws.com/{'/'.join(doc_id[:4])}/{doc_id}/{doc_id}.pdf"
    for attempt in range(1, ATTEMPTS + 1):
        try:
            if not re.fullmatch(r"[a-z]{4}[0-9]{4}", doc_id):
                raise ValueError("Invalid UCSF document ID")
            dest = raw / f"{doc_id}.pdf"
            if dest.exists() and valid_pdf(dest):
                return "skipped"
            fetch(session, url, dest)
            return "downloaded"
        except (OSError, ValueError) as exc:
            # Requests exceptions inherit from OSError.
            response = getattr(exc, "response", None)
            status = response.status_code if response is not None else None
            transient = status in (None, 408, 429) or status >= 500
            retry = (attempt < ATTEMPTS and transient
                     and isinstance(exc, (requests.RequestException, InvalidPDF)))
            record = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "id": doc_id, "url": url, "attempt": attempt,
                "status": status, "error": f"{type(exc).__name__}: {exc}",
                "will_retry": retry,
            }
            print(json.dumps(record), file=log, flush=True)
            if not retry:
                return "failed"
            time.sleep(2 ** (attempt - 1))


def main(root=ROOT):
    lines = (root / "data/invoice-ids.txt").read_text(encoding="utf-8-sig").splitlines()
    ids = list(dict.fromkeys(line.strip() for line in lines if line.strip()))
    raw = root / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    log_path = root / "artifacts/download_log.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    counts = dict(downloaded=0, skipped=0, failed=0)
    with requests.Session() as session, log_path.open("a", encoding="utf-8") as log:
        for doc_id in tqdm(ids, unit="pdf"):
            counts[download(session, doc_id, raw, log)] += 1
    print(counts)
    return int(bool(counts["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())

"""CPU Tesseract word OCR. Default to five DEV PDFs, never enumerate raw files."""
import argparse
import json
import os
import random
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter

import pymupdf
import pytesseract
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/dev/ocr"
DPI = 200


def dev_split():
    split = json.loads(subprocess.check_output([
        sys.executable, str(ROOT / "scripts/validate_split.py"), "--partition", "dev"
    ], cwd=ROOT))
    if split["partition"] != "dev" or len(set(split["ids"])) != 200 or len(split["ids"]) != 200:
        raise ValueError("Expected 200 unique frozen DEV IDs")
    return split


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf8")
    temp.replace(path)


def recognize(page):
    pix = page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY, alpha=False, annots=False)
    image = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    data = pytesseract.image_to_data(image, lang="eng", config="--dpi 200 --psm 3",
                                     output_type=pytesseract.Output.DICT, timeout=180)
    words = []
    for i, text in enumerate(data["text"]):
        if not text.strip():
            continue
        x, y, w, h = (int(data[k][i]) for k in ("left", "top", "width", "height"))
        words.append(dict(text=text, confidence=float(data["conf"][i]),
                          box=[x, y, x+w, y+h],
                          line=[data[k][i] for k in ("block_num", "par_num", "line_num")]))
    return dict(page=page.number + 1, image_width=pix.width, image_height=pix.height, words=words)


def process(doc_id, metadata, log):
    start = perf_counter()
    record = dict(id=doc_id, page_count=None, pages=[], errors=[], **metadata)

    def failure(exc, page=None):
        issue = dict(id=doc_id, page=page, error=f"{type(exc).__name__}: {exc}",
                     timestamp=datetime.now().astimezone().isoformat())
        record["errors"].append(issue)
        print(json.dumps(issue), file=log, flush=True)

    try:
        with pymupdf.open(ROOT / "data/raw" / f"{doc_id}.pdf") as pdf:
            record["page_count"] = len(pdf)
            if not len(pdf):
                raise ValueError("PDF has no pages")
            for n in range(len(pdf)):
                try:
                    record["pages"].append(recognize(pdf[n]))
                except Exception as exc:
                    failure(exc, n + 1)
    except Exception as exc:
        failure(exc)
    record["elapsed_seconds"] = round(perf_counter() - start, 4)
    record["status"] = "failed" if record["errors"] else "completed"
    try:
        save(OUT / f"{doc_id}.json", record)
    except OSError as exc:
        failure(exc)
        raise
    return dict(id=doc_id, status=record["status"], page_count=record["page_count"],
                pages_completed=len(record["pages"]), elapsed_seconds=record["elapsed_seconds"],
                words=sum(len(p["words"]) for p in record["pages"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-dev", action="store_true", help="Reprocess every DEV document")
    args = parser.parse_args()
    split = dev_split()
    ids = split.pop("ids")
    if not args.all_dev:
        # Include a known four-page DEV packet to exercise page iteration.
        packet = "fflb0108"
        if packet not in ids:
            raise ValueError("Benchmark packet outside DEV")
        ids = random.Random(7).sample(ids, 4)
        if packet in ids:
            raise ValueError("Repeated benchmark document")
        ids.append(packet)
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["OMP_THREAD_LIMIT"] = "1"
    start = perf_counter()
    meta = dict(split=split, dpi=DPI, cpu_only=True, language="eng", psm=3,
                omp_thread_limit=1, tesseract=str(pytesseract.get_tesseract_version()),
                started=datetime.now().astimezone().isoformat(timespec="seconds"))
    rows = []
    with (OUT / "errors.jsonl").open("a", encoding="utf8") as log:
        for doc_id in ids:
            rows.append(process(doc_id, meta, log))
            print(json.dumps(rows[-1]), flush=True)
    failed = sum(r["status"] == "failed" for r in rows)
    summary = dict(**meta, attempted=len(rows), completed=len(rows)-failed, failed=failed,
                   pages_completed=sum(r["pages_completed"] for r in rows),
                   elapsed_seconds=round(perf_counter()-start, 4))
    save(OUT / ("run.json" if args.all_dev else "benchmark.json"), dict(**summary, documents=rows))
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())

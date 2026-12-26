"""Run both frozen extractors on shared fresh OCR, without ground truth."""
import argparse
import json
import os
import subprocess
from hashlib import sha256
from time import perf_counter

from scipy.special import expit

from . import baseline, improved, ocr
from .prediction_bundle import bundle, VERSIONS
from .runtime import FEATURES, FIELDS, MODEL, ROOT, partition, write_jsonl


def load_model(split):
    raw = MODEL.read_bytes()
    digest = sha256(raw).hexdigest()
    model = json.loads(raw)
    if (digest != MODEL.with_suffix(".sha256").read_text().strip()
            or model["split"] != dict(split, partition="dev") or model["documents"] != 200
            or model["rule_version"] != improved.FILTERED or model["thresholds"] != improved.RULE
            or model["feature_order"] != FEATURES or set(model["models"]) != set(FIELDS)
            or model["padding"] != .2):
        raise ValueError("Model checksum or configuration mismatch")
    return model, digest


def predict(name, key, pages, model):
    if name == "baseline":
        hits = [p for page in pages for p in baseline.page_proposals(key, page)]
        return dict(improved.extraction(key, {}), fields=baseline.select(hits)), hits
    ranked = []
    for page in pages:
        for p, features in improved.featured(key, page):
            params = model["models"][p["field"]]
            z = params["intercept"] + sum(w*x for w, x in zip(params["weights"], features, strict=True))
            ranked.append(dict(improved.padded(p, model["padding"]), confidence=float(expit(z))))
    hits = list(improved.proposals_v2(ranked))
    return improved.extraction(key, improved.winners(hits)), hits


def read_pages(key, allowed, log):
    if key not in allowed:
        raise ValueError("Document outside selected partition")
    path = ROOT / "data/raw" / f"{key}.pdf"
    pages = []
    if path.resolve() != path:
        raise ValueError("Redirected PDF")
    with ocr.pymupdf.open(path) as pdf:
        if not len(pdf):
            raise ValueError("Empty PDF")
        expected = len(pdf)
        for n in range(expected):
            try:
                pages.append(ocr.recognize(pdf[n]))
            except Exception as exc:
                print(json.dumps(dict(id=key, page=n+1, error=repr(exc))), file=log, flush=True)
    return pages, len(pages) == expected


def run(dry):
    start = perf_counter()
    split = partition("dev" if dry else "test")
    ids = split.pop("ids")
    if dry:
        ids = ids[:3]
    allowed = set(ids)
    model, digest = load_model(split)
    root = ROOT / ("artifacts/dev/dry_run" if dry else "artifacts/test")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    os.environ["OMP_THREAD_LIMIT"] = "1"
    version = str(ocr.pytesseract.get_tesseract_version())
    root.mkdir(parents=True, exist_ok=True)
    for name in VERSIONS:
        if not dry and (root / name).exists():
            raise FileExistsError("Refusing to overwrite predictions")
    outputs = {name: ([], [], []) for name in VERSIONS}
    counts = {}
    with (root / "errors.jsonl").open("w", encoding="utf8") as log:
        for key in ids:
            try:
                pages, complete = read_pages(key, allowed, log)
            except Exception as exc:
                print(json.dumps(dict(id=key, error=repr(exc))), file=log, flush=True)
                pages, complete = [], False
            counts[key] = len(pages)
            for name, (rows, proposals, failed) in outputs.items():
                row, hits = improved.extraction(key, {}), []
                if complete:
                    try:
                        row, hits = predict(name, key, pages, model)
                    except Exception as exc:
                        print(json.dumps(dict(id=key, method=name, error=repr(exc))), file=log, flush=True)
                        failed.append(key)
                else:
                    failed.append(key)
                rows.append(row)
                proposals.extend(hits)
    stats = {}
    for name, (rows, proposals, failed) in outputs.items():
        write_jsonl(root / name / "extractions.jsonl", rows)
        write_jsonl(root / name / "proposals.jsonl", proposals)
        stats[name] = dict(records=len(rows), proposals=len(proposals), failed=failed,
                           version=VERSIONS[name])
    checksum, _ = bundle(root, ids, dry=dry)
    summary = dict(split=split, dry_run=dry, git_commit=commit, model_sha256=digest,
                   predictions_sha256=checksum, cpu_only=True, tesseract=version, dpi=ocr.DPI,
                   pages_completed=counts, methods=stats, seconds=perf_counter()-start)
    ocr.save(root / "run.json", summary)
    (root / "predictions.sha256").write_text(checksum + "\n", encoding="ascii")
    print(json.dumps(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run-test", action="store_true")
    mode.add_argument("--dry-run-dev", action="store_true")
    run(parser.parse_args().dry_run_dev)

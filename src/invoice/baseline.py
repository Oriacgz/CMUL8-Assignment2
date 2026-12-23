"""Preserved DEV baseline: keyword anchors and nearest compatible OCR spans."""
import json
import math
import re
from datetime import datetime
from time import perf_counter

from .references import FIELDS, ROOT, dev_partition, write_jsonl

VERSION = "baseline-v1"
OCR = ROOT / "artifacts/dev/ocr"
OUT = ROOT / "artifacts/dev/baseline"
ANCHORS = {
    "invoice_number": ("invoice number", "invoice no", "invoice #", "inv no", "inv #", "invoice", "inv"),
    "invoice_date": ("invoice date", "date of invoice", "date"),
    "total_amount": ("grand total", "invoice total", "total amount", "total billing", "total"),
    "amount_due": ("total amount due", "total due", "amount due", "balance due", "please pay"),
    "purchase_order_number": ("purchase order number", "purchase order no", "purchase order",
                              "po number", "po no", "po #", "po", "p o"),
}
KEYS = {tuple(text.split()): field for field, texts in ANCHORS.items() for text in texts}
MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
DATE = re.compile(rf"(?:\d{{1,2}}[./-]\d{{1,2}}|{MONTH} ?\d{{1,2}}|\d{{1,2}}[ -]{MONTH})"
                  r"[,./ -]+(?:\d{2}|\d{4})", re.I)
MONEY = re.compile(r"\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?(?:CR)?", re.I)
IDENT = re.compile(r"#?(?=.*\d)[A-Za-z0-9][A-Za-z0-9./-]*")


def span(words):
    xs, ys, xe, ye = zip(*(w["box"] for w in words))
    return [min(xs), min(ys), max(xe), max(ye)]


def candidates(page):
    """Collect anchors and typed values on OCR lines, then compare across lines."""
    from itertools import groupby

    anchors = []
    values = {"date": [], "amount": [], "identifier": []}
    for _, group in groupby(page["words"], key=lambda w: w["line"]):
        line = list(group)
        texts = [w["text"] for w in line]
        tokens = [re.sub("[^a-z0-9#]", "", t.lower()).strip("#") or "#" for t in texts]
        i = 0
        while i < len(line):
            for n in range(min(3, len(line)-i), 0, -1):
                key = tuple(tokens[i:i+n])
                if key in KEYS:
                    anchors.append((KEYS[key], " ".join(key), span(line[i:i+n])))
                    i += n
                    break
            else:
                i += 1
        for i, word in enumerate(line):
            text = texts[i].strip(":;")
            for n in range(min(3, len(line)-i), 0, -1):
                raw = " ".join(texts[i:i+n])
                if DATE.fullmatch(raw):
                    values["date"].append((raw, span(line[i:i+n])))
                    break
            if MONEY.fullmatch(text) and ("." in text or "$" in text or "," in text):
                start = i - 1 if i and texts[i-1] == "$" else i
                values["amount"].append((" ".join(texts[start:i+1]), span(line[start:i+1])))
            if IDENT.fullmatch(text) and not DATE.fullmatch(text) and not re.fullmatch(r"\d+\.\d{2}", text):
                values["identifier"].append((text, word["box"]))
    return anchors, values


def distance(anchor, box, width):
    x, y, right, bottom = anchor
    a, b, c, d = box
    height = max(bottom-y, d-b)
    if a >= right and min(bottom, d) > max(y, b):
        return math.hypot(a-right, (b+d-y-bottom)/2)
    if bottom <= b <= bottom + 3*height and a <= right + width*.05 and c >= x - width*.05:
        return math.hypot(a-x, b-bottom)
    return None


def page_proposals(doc_id, page):
    anchors, values = candidates(page)
    hits = {}
    for field, anchor, anchor_box in anchors:
        kind = "date" if field == "invoice_date" else (
            "identifier" if field.endswith("_number") else "amount")
        for raw, box in values[kind]:
            gap = distance(anchor_box, box, page["image_width"])
            if gap is None:
                continue
            # One occurrence can have multiple anchors. Keep the closest association.
            key = (field, tuple(box), raw)
            if key not in hits or gap < hits[key]["distance"]:
                hits[key] = dict(id=doc_id, field=field, value=raw, page=page["page"],
                                 box=box, image_width=page["image_width"],
                                 image_height=page["image_height"], rule_version=VERSION,
                                 anchor=anchor, anchor_box=anchor_box, distance=gap)
    for index, hit in enumerate(hits.values(), 1):
        hit["proposal_id"] = f"{VERSION}-{doc_id}-p{page['page']}-{index}"
        yield hit


def select(proposals):
    # Prefer page 1, then nearest anchor across remaining pages, then reading order.
    # Repetition is not a vote. Only the extraction is reduced to one value.
    fields = dict.fromkeys(FIELDS)
    for p in sorted(proposals, key=lambda p: (p["page"] != 1, p["distance"], p["page"],
                                              p["box"][1], p["box"][0], p["proposal_id"])):
        if fields[p["field"]] is None:
            fields[p["field"]] = p["value"]
    return fields


def main():
    split = dev_partition()
    ids = split.pop("ids")
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    start = perf_counter()
    records, proposals, failures = [], [], []
    pages = 0
    for doc_id in ids:
        hits = []
        try:
            doc = json.loads((OCR / f"{doc_id}.json").read_text(encoding="utf8"))
            if doc["id"] != doc_id or doc["split"] != split:
                raise ValueError("OCR provenance mismatch")
            if doc["status"] != "completed" or len(doc["pages"]) != doc["page_count"]:
                raise ValueError(f"Incomplete OCR: {doc['errors']}")
            for page in doc["pages"]:
                hits.extend(page_proposals(doc_id, page))
                pages += 1
        except Exception as exc:
            failures.append(dict(id=doc_id, error=f"{type(exc).__name__}: {exc}"))
            hits = []
        proposals.extend(hits)
        records.append(dict(id=doc_id, filename=f"{doc_id}.pdf",
                            fileurl=f"https://www.industrydocuments.ucsf.edu/docs/{doc_id}",
                            fields=select(hits)))
    write_jsonl(OUT / "extractions.jsonl", records)
    write_jsonl(OUT / "proposals.jsonl", proposals)
    write_jsonl(OUT / "errors.jsonl", failures)
    summary = dict(rule_version=VERSION, split=split, started=started, cpu_only=True,
                   attempted=len(ids), completed=len(ids)-len(failures), failed=len(failures),
                   pages=pages, proposals=len(proposals), elapsed_seconds=round(perf_counter()-start, 4))
    (OUT / "run.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    print(json.dumps(summary))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())

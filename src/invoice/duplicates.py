"""Pre-split duplicate screening. Reads only the inventory and PDF scans."""

import hashlib
import itertools
import json
import re
from pathlib import Path

import imagehash
import numpy as np
import pymupdf
from PIL import Image
from scipy.optimize import linear_sum_assignment
from scipy.signal import fftconvolve

ROOT = Path(__file__).resolve().parents[2]
MAX_DISTANCE = 16
MIN_SIMILARITY = 0.75


def fingerprint(page):
    scale = 900 / max(page.rect.width, page.rect.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale),
                          colorspace=pymupdf.csGRAY, alpha=False)
    image = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    # Trim margins while ignoring sparse edge noise and scanner marks.
    y, x = np.where(np.asarray(image) < 175)
    if len(x) <= 100:
        return None
    left, right = np.quantile(x, [.005, .995])
    top, bottom = np.quantile(y, [.005, .995])
    if right - left <= 10 or bottom - top <= 10:
        return None
    crop = image.crop((int(left), int(top), int(right) + 1, int(bottom) + 1))
    small = crop.resize((128, 160), Image.Resampling.LANCZOS)
    ink = np.maximum(0, 235 - np.asarray(small, dtype=np.float32))
    hashes = [int(str(imagehash.phash(img)), 16) for img in (image, crop)]
    return hashes, ink / max(np.linalg.norm(ink), 1)


def compare(a, b):
    if a is None or b is None:
        return None
    distance = min((x ^ y).bit_count() for x, y in zip(a[0], b[0]))
    if distance > MAX_DISTANCE:
        return None
    # Maximize ink cosine similarity over translations of up to six pixels.
    corr = fftconvolve(a[1], b[1][::-1, ::-1], mode="same")
    similarity = round(min(1, float(corr[74:87, 58:71].max())), 4)
    if similarity >= MIN_SIMILARITY or (distance <= 6 and similarity >= .60):
        return distance, similarity
    return None


def scan(root):
    ids = sorted((root / "data/invoice-ids.txt").read_text(encoding="utf-8-sig").split())
    if len(ids) != 350 or len(set(ids)) != 350 or any(
        not re.fullmatch("[a-z]{4}[0-9]{4}", name) for name in ids
    ):
        raise ValueError("Expected 350 unique UCSF IDs")
    docs = {}
    for name in ids:
        path = root / "data/raw" / (name + ".pdf")
        with pymupdf.open(path) as doc:
            if not doc.page_count:
                raise ValueError(f"No pages in {name}")
            docs[name] = (hashlib.sha256(path.read_bytes()).hexdigest(),
                          [fingerprint(p) for p in doc])
    return docs


def match_pages(left, right):
    hits = {}
    scores = np.zeros((len(left), len(right)))
    for i, j in np.ndindex(scores.shape):
        hit = compare(left[i], right[j])
        if hit:
            hits[i, j] = dict(left_page=i + 1, right_page=j + 1,
                              phash_distance=hit[0], similarity=hit[1])
            # Prefer more matched pages, then higher similarity. Allow reordering.
            scores[i, j] = min(scores.shape) + hit[1]
    if not hits:
        return []
    assignment = linear_sum_assignment(scores, maximize=True)
    return [hits[key] for key in zip(*assignment) if key in hits]


def analyze(docs):
    groups = {name: {name} for name in docs}
    pairs = []
    for a, b in itertools.combinations(sorted(docs), 2):
        sha_a, left = docs[a]
        sha_b, right = docs[b]
        matches = match_pages(left, right)
        if sha_a == sha_b:
            kind = "exact"
        elif not matches:
            continue
        elif len(matches) == len(left) == len(right):
            kind = "near_candidate"
        else:
            kind = "partial_candidate"
        pairs.append(dict(left=a, right=b, kind=kind, matches=matches))
        # Conservative split blocks include partial overlaps and indirect links.
        merged = groups[a] | groups[b]
        for name in merged:
            groups[name] = merged
    blocks = [sorted(group) for name, group in sorted(groups.items()) if name == min(group)]
    return pairs, blocks


def main():
    docs = scan(ROOT)
    pairs, blocks = analyze(docs)
    inventory = {
        name: dict(sha256=sha, pages=len(pages),
                   excluded_pages=[i for i, page in enumerate(pages, 1) if page is None])
        for name, (sha, pages) in docs.items()
    }
    summary = dict(documents=len(docs), pages=sum(len(d[1]) for d in docs.values()),
                   pairs_checked=len(docs) * (len(docs) - 1) // 2,
                   counts={k: sum(p["kind"] == k for p in pairs)
                           for k in ("exact", "near_candidate", "partial_candidate")},
                   blocks=len(blocks), multi_document_blocks=sum(len(g) > 1 for g in blocks),
                   largest_block=max(map(len, blocks)))
    out = ROOT / "artifacts/duplicates"
    out.mkdir(parents=True, exist_ok=True)
    for name, data in dict(summary=summary, inventory=inventory, pairs=pairs,
                           proposed_groups=blocks).items():
        (out / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()

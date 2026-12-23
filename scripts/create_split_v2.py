"""One-time, image-only split revision. Run from the repository root."""
import hashlib
import json
from collections import defaultdict

import numpy as np
import pymupdf
from scipy.ndimage import laplace
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.stats import rankdata

from validate_split import FAMILIES, MANIFEST, ROOT, read, units, validate

SEED = 20261224
QUALITY = "artifacts/analysis/quality_features.json"


def measure(ids, inventory):
    values = []
    for i in ids:
        path = ROOT / "data/raw" / (i + ".pdf")
        if hashlib.sha256(path.read_bytes()).hexdigest() != inventory[i]["sha256"]:
            raise ValueError(f"Changed PDF {i}")
        with pymupdf.open(path) as pdf:
            if len(pdf) != inventory[i]["pages"]:
                raise ValueError(f"Page count changed for {i}")
            pix = pdf[0].get_pixmap(dpi=150, colorspace=pymupdf.csGRAY, alpha=False, annots=False)
            gray = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).astype(float)
            values.append([laplace(gray, mode="reflect").var(), gray.std(), gray.mean()])
    a = np.array(values)
    # Prefer sharp edges, strong contrast and brightness near the corpus median.
    median = np.median(a[:, 2])
    scores = rankdata(np.column_stack((a[:, :2], -abs(a[:, 2] - median))), axis=0)
    a = np.column_stack((a, scores.mean(axis=1)))
    names = ["laplacian_variance", "contrast", "brightness", "quality"]
    result = {"dpi": 150, "median_brightness": float(median), "tertiles": {},
              "documents": {i: {} for i in ids}}
    for key, column in zip(names, a.T):
        cuts = np.quantile(column, [1/3, 2/3])
        result["tertiles"][key] = cuts.tolist()
        for i, value in zip(ids, column):
            record = result["documents"][i]
            record[key] = float(value)
            record[key + "_bucket"] = ["low", "medium", "high"][np.searchsorted(cuts, value)]
    return result


def allocate(unit, features):
    # One binary variable per unit. A pair contributes each member to its own cell.
    keys = sorted(set(unit.values()))
    n = len(keys)
    index = {key: j for j, key in enumerate(keys)}
    cells = defaultdict(lambda: np.zeros(n))
    families = {f: np.zeros(n) for f in sorted(FAMILIES)}
    size = np.zeros(n)
    for i, f in features.items():
        j = index[unit[i]]
        size[j] += 1
        family, page, quality = f["layout_family"], f["page_bucket"], f["quality_bucket"]
        if family:
            families[family][j] += 1
        for key in [(family, page, quality), ("page", page), ("quality", quality)]:
            cells[key][j] += 1

    # Minimize sum |7 * dev - 4 * total|, then break ties by seeded unit cost.
    a = np.stack(list(cells.values()))
    m = len(a)
    target = 4 * a.sum(axis=1)
    eq = np.vstack([size, *families.values()])
    quota = np.rint(4 * eq.sum(axis=1) / 7)
    constraints = [
        LinearConstraint(np.pad(eq, ((0, 0), (0, m))), quota, quota),
        LinearConstraint(np.c_[7*a, -np.eye(m)], ub=target),
        LinearConstraint(np.c_[-7*a, -np.eye(m)], ub=-target),
    ]
    cost = np.r_[np.random.default_rng(SEED).random(n) / (2*n), np.ones(m)]
    result = milp(cost, integrality=np.r_[np.ones(n), np.zeros(m)],
                  bounds=Bounds(0, np.r_[np.ones(n), np.full(m, np.inf)]),
                  constraints=constraints, options={"mip_rel_gap": 0})
    if not result.success:
        raise RuntimeError(result.message)
    return {k for k, x in zip(keys, result.x[:n]) if x > .5}


def main():
    if any((ROOT / path).exists() for path in (MANIFEST, QUALITY)):
        raise FileExistsError("Refusing to regenerate v2 outputs")
    unit, family = units()
    ids = sorted(unit)
    inventory = read("artifacts/duplicates/inventory.json")
    quality = measure(ids, inventory)
    features = {}
    for i in ids:
        pages = inventory[i]["pages"]
        features[i] = dict(layout_family=family[i], page_count=pages,
                           page_bucket=str(pages) if pages < 3 else "3+",
                           quality_bucket=quality["documents"][i]["quality_bucket"])
    selected = allocate(unit, features)
    rows = [dict(id=i, group=unit[i], split="dev" if unit[i] in selected else "test",
                 features=features[i]) for i in ids]
    sides = validate(rows)
    for path, data in [(QUALITY, quality), (MANIFEST, rows)]:
        (ROOT / path).parent.mkdir(exist_ok=True, parents=True)
        with (ROOT / path).open("x", encoding="utf-8", newline="\n") as out:
            json.dump(data, out, indent=2, allow_nan=False)
            out.write("\n")
    print("PASS", {k: len(v) for k, v in sides.items()}, "350 unique, disjoint, complete")
    print("PASS 14 intact pairs, 5 proportional families in both partitions")
    print(hashlib.sha256((ROOT / MANIFEST).read_bytes()).hexdigest())


if __name__ == "__main__":
    main()

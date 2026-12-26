"""Refit the selected logistic models once using the complete DEV inventory."""
import json
from hashlib import sha256
from time import perf_counter

import sklearn
from sklearn.linear_model import LogisticRegression

from . import improved
from .references import DEV_FILE
from .runtime import FEATURES, FIELDS, MODEL, dev_partition
from .score import read_jsonl


def main():
    start = perf_counter()
    split = dev_partition()
    ids = split.pop("ids")
    rows, vectors = [], []
    for key in ids:
        for page in improved.load_pages(key, split):
            for proposal, vector in improved.featured(key, page):
                rows.append(proposal)
                vectors.append(vector)
    X, y, _, fields, _ = improved.design(ids, split, list(read_jsonl(DEV_FILE)), rows, vectors)
    models = {}
    fit = perf_counter()
    for field in FIELDS:
        mask = (fields == field) & (y >= 0)
        estimator = LogisticRegression(max_iter=1000).fit(X[mask], y[mask])
        models[field] = dict(weights=estimator.coef_[0].tolist(),
                             intercept=float(estimator.intercept_[0]), samples=int(mask.sum()))
    elapsed = perf_counter() - fit
    model = dict(rule_version=improved.FILTERED, split=split, documents=len(ids),
                 sklearn=sklearn.__version__, feature_order=FEATURES, models=models,
                 thresholds=improved.RULE, padding=0.2)
    raw = (json.dumps(model, indent=2, allow_nan=False) + "\n").encode()
    digest = sha256(raw).hexdigest()
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_bytes(raw)
    MODEL.with_suffix(".sha256").write_text(digest + "\n", encoding="ascii")
    print(json.dumps(dict(documents=len(ids), candidates=len(rows), fit_seconds=elapsed,
                          total_seconds=perf_counter()-start, sha256=digest, models=models)))


if __name__ == "__main__":
    main()

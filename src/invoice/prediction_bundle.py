"""Validate and hash the same four byte streams used for scoring."""
import json
from hashlib import sha256

from .runtime import FIELDS

VERSIONS = {"baseline": "baseline-v1", "final": "improved-v2"}


def validate(rows, proposals, ids, version, *, dry=False):
    expected = set(ids)
    count = 3 if dry else 150
    if len(ids) != count or len(expected) != count or len(rows) != count or {
            r["id"] for r in rows} != expected:
        raise ValueError(f"Expected exactly {count} unique frozen IDs")
    for r in rows:
        fields = r["fields"]
        if (r["filename"] != r["id"] + ".pdf" or set(fields) != set(FIELDS)
                or any(v is not None and not isinstance(v, str) for v in fields.values())):
            raise ValueError("Invalid extraction fields or filename")
    seen = set()
    for p in proposals:
        if (p["id"] not in expected or p["field"] not in FIELDS or
                p["rule_version"] != version or p["proposal_id"] in seen):
            raise ValueError("Invalid proposal identity, field or version")
        seen.add(p["proposal_id"])


def bundle(root, ids, *, dry=False, requested=None):
    hashes, sets = {}, {}
    for name, version in VERSIONS.items():
        pair = []
        for kind in ("extractions", "proposals"):
            key = f"{name}/{kind}.jsonl"
            path = root / key
            if not path.is_file() or path.resolve() != path.absolute():
                raise ValueError(f"Missing or redirected predictions: {key}")
            raw = path.read_bytes()
            hashes[key] = sha256(raw).hexdigest()
            pair.append([json.loads(line) for line in raw.splitlines()])
        validate(*pair, ids, version, dry=dry)
        sets[name] = pair
    digest = sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if requested is not None:
        if requested != digest or (root / "predictions.sha256").read_text().strip() != digest:
            raise ValueError("Prediction hash mismatch")
    return digest, sets

# %% [markdown]
# # DEV baseline error audit
# Read saved outputs only. No inference, selection rerun or annotation edits.
# One row per affected reference, plus a separate ledger of all joint false positives.
# Run from the repository root with uv run python notebooks/01_baseline.py.

# %%
from collections import defaultdict
from difflib import SequenceMatcher
import json
import re

import pandas as pd
from invoice.references import ROOT, DEV_FILE, FIELDS, dev_partition
from invoice.score import read_jsonl, iou, location_matches
from invoice.normalize import normalize

split = dev_partition()
ids = set(split["ids"])
base = ROOT / "artifacts/dev/baseline"
report = ROOT / "reports/dev/baseline"
out = ROOT / "reports/dev/error_analysis"
out.mkdir(parents=True, exist_ok=True)
summary = json.loads((report / "results.json").read_text(encoding="utf8"))
assert summary["split"] == {k: v for k, v in split.items() if k != "ids"}


def dev_rows(path):
    for row in read_jsonl(path):
        if row["id"] not in ids:
            raise ValueError("Record outside frozen DEV")
        yield row


refs = {d["id"]: d for d in dev_rows(DEV_FILE)}
selected = {d["id"]: d["fields"] for d in dev_rows(base / "extractions.jsonl")}
assert set(refs) == set(selected) == ids
props = defaultdict(list)
for p in dev_rows(base / "proposals.jsonl"):
    p["norm"] = normalize(p["field"], p["value"])[0]
    props[p["id"], p["field"]].append(p)

issues = {}
for d in dev_rows(report / "disagreements.jsonl"):
    for issue in d["disagreements"]:
        issues[d["id"], issue["field"], issue["metric"]] = issue


# %% [markdown]
# ## Local OCR evidence
# Project the annotation into OCR pixels. Consider tokens whose centers lie in
# the reference box. Look at contiguous spans in OCR order, ignoring whitespace.
# A likely misread needs at least 3 reference characters, >= 0.70 similarity,
# and a different alphanumeric sequence. Exact or normalized local matches
# take priority. Otherwise "not found" includes uncertain or missing OCR.
# These are diagnostic labels, not verified transcriptions.

# %%
def scaled(ref, image):
    sx = image["image_width"] / ref["image_width"]
    sy = image["image_height"] / ref["image_height"]
    return [v*s for v, s in zip(ref["box"], (sx, sy, sx, sy))]


def compact(text):
    return re.sub(r"\s+", "", text.upper())


def local_evidence(ref, page):
    x, y, X, Y = scaled(ref, page)
    words = []
    for word in page["words"]:
        a, b, c, d = word["box"]
        if x <= (a+c)/2 <= X and y <= (b+d)/2 <= Y:
            words.append(word["text"])
    target = compact(ref["raw_text"])
    ratio, best = 0, ""
    for start in range(len(words)):
        for end in range(start+1, len(words)+1):
            span = " ".join(words[start:end])
            token = compact(span)
            if token == target or normalize(ref["field"], span)[0] == ref["normalized_value"]:
                return "exact", span, 1.0
            similarity = SequenceMatcher(None, target, token, autojunk=False).ratio()
            if similarity > ratio:
                ratio, best = similarity, span
    changed = re.sub(r"\W", "", target) != re.sub(r"\W", "", compact(best))
    likely = len(target) >= 3 and ratio >= .70 and changed
    return ("near" if likely else "uncertain"), best, round(ratio, 4)


# %% [markdown]
# ## Split only the original not_found cases
# Match normalized values, not substrings. Use the shortest contiguous run in
# saved OCR reading order, with and without spaces. A single token takes
# precedence over a merged match anywhere on the reference page. Check other
# pages separately to avoid claiming document-wide absence for later hits.

# %%
B1 = "B1_present_on_reference_page"
B2 = "B2_absent_from_ocr"
OTHER = "other_page_only"


def find_span(ref, page):
    field, target = ref["field"], ref["normalized_value"]
    words = page["words"]
    best = None
    for start in range(len(words)):
        parts = []
        for pos in range(start, len(words)):
            word = words[pos]
            parts.append(word["text"])
            if best and len(parts) >= len(best["ocr_words"]):
                break
            joined = "".join(parts)
            # Identifiers lose at most a leading #. Valid dates use up to
            # eight digits. An amount's nonzero digits cannot disappear.
            if field.endswith("_number") and len(joined) > len(target) + 1:
                break
            if field == "invoice_date" and sum(c.isdigit() for c in joined) > 8:
                break
            if field in ("amount_due", "total_amount"):
                digits = re.sub("[^1-9]", "", joined)
                if digits not in re.sub("[^1-9]", "", target):
                    break
            if any(normalize(field, text)[0] == target for text in dict.fromkeys((" ".join(parts), joined))):
                best = dict(ocr_page=page["page"], ocr_start=start, ocr_words=parts.copy(),
                            word_count=len(parts), word_form="single" if len(parts)==1 else "merged")
                if len(parts) == 1:
                    return best
                break
    return best


def split_b(ref, pages):
    found = find_span(ref, pages[ref["page"]])
    if found:
        return B1, found
    for number, page in pages.items():
        if number != ref["page"] and (later := find_span(ref, page)):
            return OTHER, later
    embedded = any(compact(ref["raw_text"]) in compact(w["text"]) for page in pages.values() for w in page["words"])
    return B2, dict(raw_embedded_in_token=embedded, ocr_page=None, ocr_start=None, ocr_words=[], word_count=0, word_form="absent")


# %% [markdown]
# ## Matching and document-level selection
# Use the scorer's saved missed/incorrect lists. Pair each wrong selection
# with its miss once. hmfk0009 has two misses and no selected date.
# For joint accounting, keep one actual TP if present, otherwise the closest
# qualifying value by overlap, otherwise the selected wrong occurrence.
# Extra proposals are a separate FP axis, not additional lost references.

# %%
A, B, C, D = "misread_text", "not_found", "wrong_candidate", "wrong_box_or_page"
events, fps, groups = [], [], []
for doc in sorted(ids):
    ocr = json.loads((base.parent / "ocr" / f"{doc}.json").read_text(encoding="utf8"))
    assert ocr["id"] == doc and ocr["split"] == summary["split"]
    pages = {p["page"]: p for p in ocr["pages"]}
    for field in FIELDS:
        rr = [r for r in refs[doc]["references"] if r["field"] == field]
        if not rr:
            continue
        pp = props[doc, field]
        value = issues.get((doc, field, "value"), {})
        joint = issues.get((doc, field, "joint"), {})
        wrong = value.get("incorrect", [])
        rejected = {p["proposal_id"] for p in joint.get("incorrect", [])}
        chosen = selected[doc][field]
        correct = [p for p in pp if p["proposal_id"] not in rejected]
        assert len(correct) == len(rr)-len(joint.get("missed", []))
        assert not wrong or len(wrong) == len(value["missed"]) == 1
        groups.append(dict(id=doc, field=field, proposals=len(pp), tp=len(correct),
                           extras=max(0, len(pp)-1)))
        for r in rr:
            vm = r in value.get("missed", [])
            jm = r in joint.get("missed", [])
            if not (vm or jm):
                continue
            same = [p for p in pp if p["norm"] == r["normalized_value"]]
            here = [p for p in same if p["page"] == r["page"]]
            best_iou = max((iou(scaled(r, p), p["box"]) for p in here), default=None)
            local, text, ratio = local_evidence(r, pages[r["page"]])
            if not same:
                cause = A if local == "near" else B
            elif vm:
                assert wrong
                cause = C
            else:
                cause = D
            lookup = {}
            if cause == B:
                cause, lookup = split_b(r, pages)
            location = ("box" if here else "page") if jm and same else ""
            if location == "box":
                assert best_iou < .5
            events.append(dict(id=doc, field=field, raw=r["raw_text"], ocr=text,
                               evidence=local, similarity=ratio, selected=chosen,
                               candidates=len(pp), matching=len(same), cause=cause, normalized=r["normalized_value"], **lookup,
                               value_miss=vm, value_fp=bool(wrong),
                               joint_miss=jm, joint_cause=(D if same else cause) if jm else "",
                               location=location, best_iou=best_iou,
                               ref_box=r["box"], ref_page=r["page"],
                               matching_proposals=[p["proposal_id"] for p in same],
                               proposed_values=[p["value"] for p in pp]))
        for p in pp:
            if p["proposal_id"] not in rejected:
                continue
            matches = [r for r in rr if r["normalized_value"] == p["norm"]]
            here = [r for r in matches if r["page"] == p["page"]]
            if not matches:
                reason = "different_value"
            elif not here:
                reason = "wrong_page"
            elif any(location_matches(r, p) for r in here):
                reason = "duplicate"
            else:
                reason = "low_iou"
            fps.append(dict(id=doc, field=field, proposal_id=p["proposal_id"],
                            value=p["value"], page=p["page"], box=p["box"], reason=reason,
                            best_iou=max((iou(scaled(r, p), p["box"]) for r in here), default=None),
                            proposal_count=len(pp), has_joint_tp=bool(correct)))

# %%
errors, rejected, slots = map(pd.DataFrame, (events, fps, groups))
for field in FIELDS:
    e = errors[errors.field == field]
    v, j = (summary["all"][m]["per_field"][field] for m in ("value", "joint"))
    assert (e.value_miss.sum(), e.value_fp.sum()) == (v["missed"], v["incorrect"])
    assert (e.joint_miss.sum(), (rejected.field == field).sum()) == (j["missed"], j["incorrect"])
assert len(slots) == 646 and slots.tp.max() == 1
assert len(rejected) == slots.extras.sum() + ((slots.proposals > 0) & (slots.tp == 0)).sum()
errors.to_csv(out / "reference_errors.csv", index=False)
slots.to_csv(out / "proposal_counts.csv", index=False)

# %% [markdown]
# ## Tables and document IDs
# Counts are occurrences. IDs repeat if a document contributes two labels.
# A wrong selected value is already a missed reference, so do not add FP to FN.
# A correct-value proposal that fails geometry can coincide with a wrong
# document selection. The joint table counts that as geometry.

# %%
b = errors[errors.cause.isin([B1, B2, OTHER])].copy()
assert len(b) == 196 and b.matching.eq(0).all() and b.value_miss.all()
assert not b.cause.eq(OTHER).any(), "Report later-page-only hits separately"
assert b.groupby("field").size().reindex(FIELDS).tolist() == [34, 52, 47, 36, 27]
for col in ("word_count", "ocr_start", "ocr_page"):
    b[col] = b[col].astype("Int64")
b.to_csv(out / "category_b.csv", index=False)
print("B2 raw text within a token", b.raw_embedded_in_token.eq(True).sum())
tables = {}
details = {}
for name, subset, col in [
    ("distinct_reference_errors", errors, "cause"),
    ("category_b_word_form", b, "word_form"),
    ("value_missed", errors[errors.value_miss], "cause"),
    ("value_incorrect", errors[errors.value_fp], "cause"),
    ("joint_missed", errors[errors.joint_miss], "joint_cause"),
    ("joint_location", errors[errors.location != ""], "location"),
    ("joint_incorrect", rejected, "reason"),
]:
    table = pd.crosstab(subset.field, subset[col]).reindex(FIELDS, fill_value=0)
    tables[name] = table.to_dict(orient="index")
    details[name] = {f: {k: list(g.id) for k, g in part.groupby(col)}
                     for f, part in subset.groupby("field")}
    print(name, table.to_string(), table.sum().to_dict(), sep="\n")
(out / "counts.json").write_text(json.dumps(tables, indent=2)+"\n", encoding="utf8")
(out / "document_ids.json").write_text(json.dumps(details, indent=2)+"\n", encoding="utf8")
print("Multiplicity", slots.groupby("field").agg(scored=("id","size"), proposals=("proposals","sum"),
      extras=("extras","sum"), tp=("tp","sum")).to_string())
print("Slots with proposals", (slots.proposals > 0).sum(), "multiple", (slots.proposals > 1).sum())
print(pd.crosstab(errors.cause, errors.evidence))
print(pd.crosstab(errors.cause, errors.location))
print("Joint false positives by presence of a true positive")
print(pd.crosstab(rejected.reason, rejected.has_joint_tp))

# %% [markdown]
# ## Joint false positives: multiplicity versus localization
# Multiplicity is counted within a scored PDF-field, never across different fields.
# To make disjoint counts reserve one representative in this order: actual TP,
# correct value on reference page, correct value elsewhere, other. All remaining
# candidates are extra. This is retrospective accounting, not a new prediction.
# Separately identify the baseline's actual selected occurrence using its stored
# page, distance and tie order. No baseline or scorer run is needed.

# %%
representatives = []
selected_only = []
for slot in slots.itertuples():
    pp = props[slot.id, slot.field]
    if not pp:
        continue
    chosen = min(pp, key=lambda p: (p["page"] != 1, p["distance"], p["page"],
                                    p["box"][1], p["box"][0], p["proposal_id"]))
    assert chosen["value"] == selected[slot.id][slot.field]
    selected_only.append(chosen["proposal_id"])
    if slot.tp:
        continue
    rr = [r for r in refs[slot.id]["references"] if r["field"] == slot.field]
    def priority(p):
        same = [r for r in rr if r["normalized_value"] == p["norm"]]
        here = [r for r in same if r["page"] == p["page"]]
        overlap = max((iou(scaled(r,p),p["box"]) for r in here), default=-1)
        return bool(same), overlap
    representatives.append(max(pp, key=priority)["proposal_id"])

rejected["extra"] = ~rejected.proposal_id.isin(representatives)
rejected["selected"] = rejected.proposal_id.isin(selected_only)
assert rejected.extra.sum() == slots.extras.sum()
rejected.to_csv(out / "joint_false_positives.csv", index=False)
cross = pd.crosstab(rejected.reason, rejected.extra, margins=True)
print(cross)
print(pd.crosstab(rejected.reason, rejected.selected, margins=True))
print("Selected proposals", len(selected_only), "selected joint TP", len(selected_only)-rejected.selected.sum())
print("Affected reference counts", errors.cause.value_counts())
due = errors[(errors.field == "amount_due") & errors.value_miss]
print("amount_due misses", due.cause.value_counts(), "reference count",
      summary["all"]["value"]["per_field"]["amount_due"]["correct"] + len(due))
print("Reference evidence", pd.crosstab(errors.field, errors.evidence))
print("Candidate volume", slots.groupby("id").proposals.sum().describe())
print("Multiples across documents", slots[slots.proposals > 1].id.nunique())
print("Unknown exclusions", summary["unknown_total"])
assert len(errors) == 415 and len(rejected) == 658

# %% [markdown]
# ## Browse document IDs and examples without spreadsheet type conversion
# IDs refer to occurrences, so repeats are intentional. Literal OCR strings
# and boxes are preserved in the reference error ledger.

# %%
lines = ["# DEV baseline error index", "",
         "An ID appears once per occurrence. Joint incorrect rows count proposals.",
         "See [reference errors](reference_errors.csv) and [joint proposal errors](joint_false_positives.csv)."]
for name, table in details.items():
    lines.extend(["", "## " + name.replace("_"," ").title(), "",
                  "| Field | Category | Count | Document IDs |", "|---|---|---:|---|"])
    for f, classifications in table.items():
        for cat, names in classifications.items():
            lines.append(f"| {f} | {cat} | {len(names)} | {', '.join(names)} |")
(out / "document_ids.md").write_text("\n".join(lines)+"\n", encoding="utf8")
examples = {A: ["fhfy0085","fqcm0034","fzdw0051"], B1: ["fhhh0144","fkwb0046","fqwm0045"],
            C: ["fpym0047","hfhv0061","hzpx0071"], D: ["fflb0108","ffpm0094","ffyb0108"]}
for cat, docs in examples.items():
    sample = errors[(errors.cause == cat) & errors.id.isin(docs)].drop_duplicates("id")
    print(cat, sample[["id","field","raw","ocr","selected","matching","best_iou"]].to_string(index=False))

# %% [markdown]
# ## Category B: full-page normalized matches
# A hit establishes text availability only, not that OCR localized the target.
# Embedded raw text is a separate diagnostic, not a full normalized token match.

# %%
counts = pd.crosstab(b.field, b.word_form).reindex(FIELDS, fill_value=0)
counts["B1"] = counts.single + counts.merged
counts["B2"] = counts.absent
counts["total"] = counts.B1 + counts.B2
counts = counts[["single","merged","B1","B2","total"]]
counts.loc["Overall"] = counts.sum()
print(counts.to_string())
counts.to_csv(out / "category_b_counts.csv")
lines = ["# Category B audit", "",
         "Only the original B cases are included. A single normalized token takes precedence over a merged match anywhere on page 1. B2 means no whole normalized span on any page. No cases occurred only on later pages.",
         "", "| Field | Single | Merged | B1 | B2 | Total |", "|---|---:|---:|---:|---:|---:|"]
for field, row in counts.iterrows():
    lines.append("| " + " | ".join([field, *map(str,row)]) + " |")
for category in (B1, B2):
    lines.extend(["", "## " + category.replace("_"," "), "",
                  "| ID | Field | Reference | Normalized | Form | OCR words or best local excerpt |",
                  "|---|---|---|---|---|---|"])
    for r in b[b.cause == category].itertuples():
        evidence = " + ".join(r.ocr_words) if category == B1 else r.ocr or "â€”"
        cells = [r.id, r.field, r.raw, r.normalized, r.word_form, evidence]
        lines.append("| " + " | ".join(str(x).replace("|","&#124;") for x in cells) + " |")
(out / "category_b.md").write_text("\n".join(lines)+"\n", encoding="utf8")


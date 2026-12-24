import unittest

import numpy as np

from invoice.improved import (FIELDS, archive_row, cross_fit, extraction, featured,
                              filter_candidates, generate, padded, proposals_v2, winners)


def page(*tokens):
    return dict(page=2, image_width=500, image_height=200,
                words=[dict(text=t, confidence=95, line=[1, 1, 1],
                            box=[i*52, 10, i*52+50, 30]) for i, t in enumerate(tokens)])


class FilteringTests(unittest.TestCase):
    @staticmethod
    def row(index, confidence, page=1, field="invoice_number"):
        return dict(id="doc", field=field, page=page, value="0012",
                    rule_version="improved-v1", confidence=confidence,
                    proposal_id=f"improved-v1-doc-p{page}-{index}")

    def test_threshold_inclusive_and_page_preference(self):
        first = self.row(1, .25)
        later = self.row(2, .9, 2)
        self.assertEqual(list(proposals_v2([later, first]))[0]["page"], 1)
        self.assertEqual(list(proposals_v2([self.row(1, .249), later]))[0]["page"], 2)
        self.assertEqual(list(proposals_v2([self.row(1, .249)])), [])

    def test_repeated_values_distinct_occurrences_and_ties(self):
        rows = [self.row(i, .8) for i in range(3)]
        rows.append(self.row(4, .9, field="purchase_order_number"))
        kept = list(filter_candidates(rows, k=2, minimum=.8, page_one=False))
        self.assertEqual(kept, [rows[0], rows[1], rows[3]])
        self.assertEqual(len(list(filter_candidates(rows, k=None, minimum=.8, page_one=False))), 4)

    def test_archive_link_and_no_mutation(self):
        row = self.row(1, .5)
        candidate = archive_row(row)
        proposal, = proposals_v2([row])
        self.assertNotIn("proposal_id", candidate)
        self.assertEqual(candidate["candidate_id"], proposal["candidate_id"])
        self.assertEqual(row["proposal_id"], proposal["candidate_id"])
        self.assertEqual(proposal["rule_version"], "improved-v2")
        self.assertNotEqual(proposal["proposal_id"], row["proposal_id"])
        self.assertEqual(row["rule_version"], "improved-v1")


class ImprovedTests(unittest.TestCase):
    def test_no_anchor_merged_date_and_box(self):
        hits = [p for p, f in featured("doc", page("August", "10,", "1984"))
                if p["field"] == "invoice_date"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["box"], [0, 10, 154, 30])
        self.assertEqual(hits[0]["page"], 2)
        self.assertEqual(hits[0]["rule_version"], "improved-v1")

    def test_merged_amount_and_repeated_ids(self):
        hits = list(generate("doc", page("5,", "788.50CR", "0012", "0012")))
        self.assertTrue(any(p["value"] == "5, 788.50CR" and p["field"] == "amount_due"
                            for p in hits))
        self.assertEqual(len({p["proposal_id"] for p in hits}), len(hits))
        self.assertEqual(sum(p["value"] == "0012" and p["field"] == "invoice_number"
                             for p in hits), 2)

    def test_no_cross_line_or_column_merge(self):
        for mode in ("line", "gap"):
            sample = page("123", "456")
            if mode == "line":
                sample["words"][1]["line"][-1] += 1
            else:
                sample["words"][1]["box"] = [300, 10, 350, 30]
            self.assertFalse(any(" " in p["value"] for p in generate("doc", sample)))

    def test_padding_is_clipped_without_mutating(self):
        p = dict(box=[1, 0, 49, 20], image_width=50, image_height=22)
        self.assertEqual(padded(p, .2)["box"], [0, 0, 50, 22])
        self.assertEqual(p["box"], [1, 0, 49, 20])

    def test_select_highest_and_keep_first_tie(self):
        rows = [dict(field="invoice_number", value=v, confidence=q)
                for v, q in [("1", .1), ("2", .9), ("3", .9)]]
        record = extraction("doc", winners(rows))
        self.assertEqual(record["fields"]["invoice_number"], "2")
        self.assertEqual(set(record["fields"]), set(FIELDS))
        self.assertIsNone(record["fields"]["amount_due"])

    def test_out_of_fold_and_unknown_exclusion(self):
        fields = np.tile(np.repeat(FIELDS, 3), 5)
        fold = np.repeat(np.arange(5), 3*len(FIELDS))
        labels = np.tile([0, 1, -1], 5*len(FIELDS))
        x = np.tile([[0.], [1.], [0.]], (5*len(FIELDS), 1))
        prob, _ = cross_fit((x, labels, fold, fields, {}))
        labels[fold == 0] = 1
        x[labels == -1] = 50.
        changed, _ = cross_fit((x, labels, fold, fields, {}))
        np.testing.assert_allclose(prob[fold == 0], changed[fold == 0])
        self.assertTrue(((prob >= 0) & (prob <= 1)).all())

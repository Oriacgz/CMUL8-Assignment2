import argparse
import unittest
from pathlib import Path

from invoice.references import FIELDS, convert
from invoice.score import dev_reference_path, score


def annotation(label, text, box):
    return {"value": {"label": label, "tag": text,
                      "bbox": dict(zip(("xmin", "ymin", "xmax", "ymax"), box))}}


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.doc = convert("example", {
            "image_dims": "[120, 200, 1]",
            "Fields": [annotation("total_amount", "$200.00", [0, 0, 100, 100])]}, 2)
        self.pred = dict(id="example", field="total_amount", value="200", page=1,
                         box=[0, 0, 100, 100], image_width=200, image_height=120)

    def check_counts(self, result, metric, expected):
        counts = result["all"][metric]["micro"]
        self.assertEqual(tuple(counts[k] for k in ("correct", "incorrect", "missed")), expected)

    def test_perfect_and_rescaled(self):
        result, issues = score([self.doc], [dict(self.pred, image_width=400, image_height=240,
                                                 box=[0, 0, 200, 200])])
        self.assertEqual(issues, [])
        for m in ("value", "joint"):
            for k in ("precision", "recall", "f1"):
                self.assertEqual(result["all"][m]["per_field"]["total_amount"][k], 1.0)
                self.assertEqual(result["multipage"][m]["micro"][k], 1.0)

    def test_empty(self):
        result, issues = score([self.doc], [])
        self.assertEqual(len(issues), 1)
        for m in ("value", "joint"):
            self.check_counts(result, m, (0, 0, 1))
            self.assertEqual(result["all"][m]["micro"]["f1"], 0)

    def test_iou_boundary(self):
        for width in (50, 49):
            with self.subTest(width=width):
                result, _ = score([self.doc], [dict(self.pred, box=[0, 0, width, 100])])
                self.check_counts(result, "joint", (1, 0, 0) if width == 50 else (0, 1, 1))
                self.check_counts(result, "value", (1, 0, 0))

    def test_wrong_page_and_missing_box(self):
        for pred in (dict(self.pred, page=2), dict(self.pred, box=None)):
            result, _ = score([self.doc], [pred])
            self.check_counts(result, "value", (1, 0, 0))
            self.check_counts(result, "joint", (0, 1, 1))

    def test_duplicate_and_unknown(self):
        result, _ = score([self.doc], [self.pred, self.pred, dict(self.pred, field="invoice_date")])
        self.assertEqual(result["unknown_total"], 4)
        self.assertEqual(result["unknown"]["invoice_date"]["joint_predictions"], 1)
        for m in ("value", "joint"):
            self.check_counts(result, m, (1, 1, 0))

    def test_maximum_matching(self):
        # The first proposal can match either box. The second can match only the first.
        r = self.doc["references"][0]
        self.doc["references"].append(dict(r, box=[50, 0, 150, 100]))
        result, _ = score([self.doc], [dict(self.pred, box=[0, 0, 150, 100]), self.pred])
        self.check_counts(result, "joint", (2, 0, 0))

    def test_document_selection_independent_of_proposals(self):
        fields = dict.fromkeys(FIELDS)
        fields["total_amount"] = "201.00"
        result, _ = score([self.doc], [self.pred], [dict(id="example", fields=fields)])
        self.check_counts(result, "value", (0, 1, 1))
        self.check_counts(result, "joint", (1, 0, 0))

    def test_hmfk0009(self):
        doc = convert("hmfk0009", {"image_dims": "[2112, 1692, 1]", "Fields": [
            annotation("Invoice_date", "2/26/98", [968, 355, 1077, 399]),
            annotation("Invoice_date", "12315", [1248, 365, 1339, 401])]}, 1)
        self.assertEqual(len(doc["references"]), 2)
        first = dict(id=doc["id"], field="invoice_date", value="1998-02-26", page=1,
                     box=[968, 355, 1077, 399], image_width=1692, image_height=2112)
        result, issues = score([doc], [first])
        self.check_counts(result, "value", (1, 0, 1))
        self.check_counts(result["excluding_known_bad_references"], "value", (1, 0, 0))
        self.assertEqual(issues[0]["disagreements"][0]["missed"][0]["raw_text"], "12315")
        second = dict(first, value="12315", box=[1248, 365, 1339, 401])
        result, _ = score([doc], [first, second])
        self.check_counts(result, "joint", (2, 0, 0))
        self.check_counts(result["excluding_known_bad_references"], "joint", (1, 1, 0))
        self.assertEqual(result["reference_flags"]["unparseable"]["joint_matched"], 1)

    def test_exclude_only_specific_bad_amount(self):
        ann = {"image_dims": "[120, 200, 1]", "Fields": [
            annotation("amount_due", "1,66667", [0, 0, 100, 100])]}
        docs = [convert(i, ann, 1) for i in ("fjvp0060", "example")]
        result, _ = score(docs, [dict(self.pred, id="fjvp0060", field="amount_due")])
        self.check_counts(result, "value", (0, 1, 2))
        alt = result["excluding_known_bad_references"]
        self.check_counts(alt, "value", (0, 0, 1))
        self.assertEqual(alt["unknown"]["amount_due"]["documents"], 1)
        self.assertEqual(len(alt["excluded"]), 1)
        self.assertEqual(len(docs[0]["references"]), 1)

    def test_test_path_refused_before_read(self):
        with self.assertRaisesRegex(argparse.ArgumentTypeError, "without --allow-test"):
            dev_reference_path(Path("data/references/test.jsonl"))

    def test_ambiguous_and_mapping(self):
        doc = convert("example", {"image_dims": "[120, 200, 1]", "Fields": [
            annotation("Invoice_date", "06/01/89", [0, 0, 100, 100]),
            annotation("Purchase_order", "NONE", [0, 0, 100, 100])]}, 1)
        result, _ = score([doc], [dict(self.pred, field="invoice_date", value="1989-06-01")])
        self.assertEqual(result["ambiguous"]["joint"]["micro"]["correct"], 1)
        self.assertEqual(result["all"]["value"]["per_field"]["purchase_order_number"]["missed"], 1)

    def test_outside_partition(self):
        with self.assertRaises(ValueError):
            score([self.doc], [dict(self.pred, id="outside")])

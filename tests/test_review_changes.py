import json
import unittest
from copy import deepcopy

from invoice.label_studio_import import build, TASKS
from invoice.review_changes import (CHANGES, EXPORT, FIELDS, dev_partition, diff_tasks,
                                    read_jsonl, regions)


class ReviewChangesTests(unittest.TestCase):
    def setUp(self):
        p = dict(id="example", field="invoice_number", page=1, value="007",
                 box=[10, 20, 60, 70], image_width=200, image_height=100,
                 proposal_id="source", candidate_id="candidate", confidence=.8)
        self.original, = build([p], render=False)
        self.results = deepcopy(self.original["predictions"][0]["result"])
        self.task = dict(data=self.original["data"].copy(), id=42,
                         annotations=[dict(id=12, result=self.results)])

    def run_diff(self):
        return diff_tasks([self.original], [self.task], {"example"})

    def test_raw_changes_and_rounding(self):
        rect, text = self.results
        self.results.reverse()
        rect["value"]["x"] += .0001
        self.assertEqual(self.run_diff()[0]["action"], "accepted")
        text["value"]["text"] = ["7"]
        self.assertEqual(self.run_diff()[0]["action"], "value_corrected")
        rect["value"]["x"] = 10
        row, = self.run_diff()
        self.assertEqual(row["action"], "value_and_box_corrected")
        self.assertEqual(row["after_box"], [20, 20, 70, 70])
        text["value"]["text"] = ["007"]
        self.assertEqual(self.run_diff()[0]["action"], "box_corrected")

    def test_new_manual_region_is_not_a_correction(self):
        for r in self.results:
            r.update(id="new", meta={}, origin="manual")
        old, new = self.run_diff()
        self.assertEqual((old["action"], new["action"]), ("rejected", "added"))
        self.assertIsNone(old["after_box"])
        self.assertIsNone(old["after_value"])
        self.assertIsNone(new["proposal_id"])
        self.assertIsNone(new["before_value"])
        self.assertIsNone(new["before_box"])

    def test_link_by_meta_not_exported_region_id(self):
        for r in self.results:
            r["id"] = "renamed"
        self.assertEqual(self.run_diff()[0]["proposal_id"], "source")
        for r in self.results:
            r["meta"] = {"proposal_id": "unknown"}
        with self.assertRaisesRegex(ValueError, "Unlinked"):
            self.run_diff()

    def test_missing_prediction_meta_is_not_a_rejection(self):
        for r in self.results:
            r.pop("meta")
        with self.assertRaisesRegex(ValueError, "Unlinked"):
            self.run_diff()

    def test_submissions_independent_and_drafts_excluded(self):
        self.task.update(drafts=[{"result": []}])
        self.task["annotations"].extend([dict(id=13, result=[]),
                                         dict(id=14, result=[], was_cancelled=True)])
        changes = self.run_diff()
        self.assertEqual([(r["annotation_id"], r["action"]) for r in changes],
                         [(12, "accepted"), (13, "rejected")])
        self.task["annotations"] = []
        self.assertEqual(self.run_diff(), [])

    def test_bad_task_or_field(self):
        self.task["data"]["page"] = 2
        with self.assertRaises(ValueError):
            self.run_diff()
        self.task["data"]["page"] = 1
        self.results[0]["value"]["rectanglelabels"] = ["unknown"]
        with self.assertRaises(ValueError):
            self.run_diff()

    def test_every_saved_change_has_a_real_task_field_and_region(self):
        ids = set(dev_partition()["ids"])
        tasks = json.loads(TASKS.read_bytes())
        export = json.loads(EXPORT.read_bytes())
        changes = list(read_jsonl(CHANGES))
        self.assertTrue(changes)
        self.assertEqual(changes, diff_tasks(tasks, export, ids))
        original = {t["data"]["task_id"]: t for t in tasks}
        submitted = {(t["id"], a["id"]): a for t in export for a in t["annotations"]
                     if not a.get("was_cancelled") and not a.get("ground_truth")}
        for c in changes:
            task = original[c["task_id"]]
            self.assertIn(c["document_id"], ids)
            self.assertEqual(c["document_id"], task["data"]["document_id"])
            self.assertEqual(c["page"], task["data"]["page"])
            self.assertIn(c["field"], FIELDS)
            annotation = submitted[c["label_studio_task_id"], c["annotation_id"]]
            source = task["predictions"][0]["result"]
            size = source[0]["original_width"], source[0]["original_height"]
            if c["proposal_id"] is not None:
                self.assertIn((c["proposal_id"], c["field"]),
                              {(r["proposal_id"], r["field"]) for r in regions(source, size, True)})
            if c["action"] != "rejected":
                self.assertIn((c["region_id"], c["field"]),
                              {(r["region_id"], r["field"]) for r in regions(annotation["result"], size)})

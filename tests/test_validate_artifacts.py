"""Synthetic invoice contract fixtures. No reference annotations are loaded."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from invoice.label_studio_import import build
from invoice.references import FIELDS
from scripts.validate_artifacts import Audit, validate_record


class SyntheticContracts(unittest.TestCase):
    def setUp(self):
        self.doc = dict(id="synthetic", filename="synthetic.pdf",
                        fileurl="https://example.org/synthetic.pdf", fields=dict.fromkeys(FIELDS))
        self.doc["fields"]["invoice_number"] = "0123"
        self.prop = dict(proposal_id="p1", document_id="synthetic", field="invoice_number",
                         value="0123", page=1, image_width=100, image_height=120,
                         box=[10, 20, 75, 50], model_version="synthetic")
        self.ref = dict(field="invoice_number", raw_text="0123", normalized_value="0123",
                        flags=[], page=1, image_width=101, image_height=120, box=[10, 20, 101, 50])
        self.reference = dict(id="synthetic", page_count=1, references=[self.ref],
                              unknown=[f for f in FIELDS if f != "invoice_number"])
        self.change = dict(change_id="c1", document_id="synthetic", page=1,
                           task_id="synthetic_p1", field="invoice_number", region_id="new",
                           label_studio_task_id=42, annotation_id=5, action="added",
                           proposal_id=None, before_box=None, before_value=None,
                           after_box=[10, 20, 75, 50], after_value="0123")

    def test_all_includes_only_four_test_predictions(self):
        from scripts.validate_artifacts import ROOT, TEST_PREDICTIONS
        expected = {ROOT / "artifacts/test" / method / filename: kind
                    for method in ("baseline", "final")
                    for filename, kind in (("extractions.jsonl", "extraction"),
                                           ("proposals.jsonl", "proposal"))}
        self.assertEqual(TEST_PREDICTIONS, expected)
        with (patch("scripts.validate_artifacts.dev_partition", return_value={"ids": ["dev"]}),
              patch("scripts.validate_artifacts.partition", return_value={"ids": ["synthetic"]}) as split,
              patch.object(Audit, "validate_dev"),
              patch("scripts.validate_artifacts.records") as records,
              redirect_stdout(io.StringIO())):
            records.side_effect = lambda path, error: [(1, self.doc if expected[path] == "extraction" else self.prop)]
            audit = Audit()
            audit.all()
            self.assertEqual(audit.errors, 0)
            split.assert_called_once_with("test")
            for kind, path in [("reference", next(iter(expected))),
                               ("proposal", ROOT / "artifacts/test/other.jsonl")]:
                with self.assertRaises(ValueError):
                    audit.load(kind, path)
            self.assertCountEqual([c.args[0] for c in records.call_args_list], expected)

    def test_valid_records(self):
        row = dict(self.prop, id="synthetic", candidate_id="candidate", confidence=.8)
        task, = build([row], render=False)
        annotation = dict(id=5, task=42, was_cancelled=False, result=task["predictions"][0]["result"])
        for kind, record in (("extraction", self.doc), ("proposal", self.prop),
                             ("reference", self.reference), ("change", self.change),
                             ("task", task), ("annotation", annotation)):
            with self.subTest(kind=kind):
                validate_record(kind, record)

    def test_missing_field_wrong_type_unknown_field(self):
        for key, value in (("invoice_number", 123), ("unrecognized", "123")):
            with self.assertRaises(ValueError):
                validate_record("extraction", dict(self.doc, fields={**self.doc["fields"], key: value}))
        del self.doc["fields"]["amount_due"]
        with self.assertRaises(ValueError):
            validate_record("extraction", self.doc)

    def test_invalid_proposals(self):
        for changes in (dict(page=0), dict(page=True), dict(field="unknown"),
                        dict(box=[2, 2, 2, 4]), dict(box=[3, 4, 5, 3]),
                        dict(box=[2, 3, 105, 44]), dict(box=[0, 1, 5]),
                        dict(id="different"), dict(value=4)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_record("proposal", dict(self.prop, **changes))

    def test_reference_uses_own_bounds(self):
        audit = Audit.__new__(Audit)
        audit.pages = {"synthetic": {1: (100, 120)}}
        with redirect_stdout(io.StringIO()):
            audit.reference(self.reference)
        self.ref["box"][2] = 102
        with self.assertRaises(ValueError):
            validate_record("reference", self.reference)

    def test_change_nulls_and_action(self):
        with self.assertRaises(ValueError):
            validate_record("change", dict(self.change, before_value="123"))
        removed = dict(self.change, proposal_id="p", action="rejected",
                       before_box=[1, 1, 2, 2], before_value="123", after_value=None, after_box=None)
        validate_record("change", removed)
        for bad in (dict(removed, after_value="123"), dict(removed, after_box=[1, 1, 2, 2]),
                    dict(removed, action="accepted", after_value="234", after_box=[1, 1, 2, 2])):
            with self.assertRaises(ValueError):
                validate_record("change", bad)

    def test_jsonl_errors_report_line_numbers_and_nonzero_exit(self):
        from scripts.validate_artifacts import main
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"synthetic.jsonl"
            p.write_text(json.dumps(self.doc)+"\n{broken\n"+json.dumps(self.doc)+"\n", encoding="utf8")
            errors = io.StringIO()
            with patch("scripts.validate_artifacts.dev_partition", return_value={"ids": ["synthetic"]}), \
                    patch("sys.argv", ["validate_artifacts.py", "extraction", str(p)]), \
                    redirect_stderr(errors), redirect_stdout(io.StringIO()):
                self.assertEqual(main(), 1)
            self.assertIn("synthetic.jsonl:2:", errors.getvalue())
            self.assertIn("synthetic.jsonl:3: duplicate", errors.getvalue())

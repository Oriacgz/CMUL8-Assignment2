"""Synthetic prediction fixtures. Never request held-out data."""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from invoice import predict_test, score
from invoice.improved import extraction
from invoice.prediction_bundle import VERSIONS, bundle, validate
from invoice.runtime import dev_partition, write_jsonl


class PredictionTests(unittest.TestCase):
    def test_isolated_prediction(self):
        # Exercise the complete driver in a clean interpreter with synthetic inputs.
        subprocess.run([sys.executable, "-c", """
import sys, tempfile, pathlib
from unittest.mock import patch
opened = []
def guard(event, args):
    if event == 'open':
        path = str(args[0]).lower()
        if 'annotation' in path or 'references' in path:
            opened.append(path)
            raise AssertionError(path)
sys.addaudithook(guard)
from invoice import predict_test as p
from invoice.runtime import dev_partition
split = dev_partition()
split.update(partition='test', ids=[f'fake{i}' for i in range(150)])
with tempfile.TemporaryDirectory() as tmp:
    p.ROOT = pathlib.Path(tmp).resolve()
    p.partition = lambda name: split
    p.subprocess.check_output = lambda *a, **kw: 'synthetic'
    p.ocr.pytesseract.get_tesseract_version = lambda: 'synthetic'
    p.ocr.pymupdf.open = lambda path: __import__('contextlib').nullcontext([0])
    p.ocr.recognize = lambda page: dict(page=1, image_width=200, image_height=300, words=[])
    p.run(False)
    assert not (p.ROOT/'artifacts/test/errors.jsonl').read_bytes()
assert not opened, opened
assert 'invoice.references' not in sys.modules
"""], check=True, stdout=subprocess.DEVNULL)

    def setUp(self):
        self.ids = [f"fake{i}" for i in range(150)]
        self.rows = [extraction(key, {}) for key in self.ids]

    def test_dev_refused_before_pdf(self):
        dev = dev_partition()["ids"][0]
        with patch.object(predict_test.ocr.pymupdf, "open") as pdf:
            with self.assertRaises(ValueError):
                predict_test.read_pages(dev, set(self.ids), None)
            pdf.assert_not_called()
        self.rows[0] = extraction(dev, {})
        with self.assertRaises(ValueError):
            validate(self.rows, [], self.ids, "baseline-v1")

    def test_inventory_and_fields(self):
        for rows in (self.rows[:-1], self.rows[1:] + self.rows[1:2]):
            with self.assertRaises(ValueError):
                validate(rows, [], self.ids, "baseline-v1")
        self.rows[0]["fields"].pop("amount_due")
        with self.assertRaises(ValueError):
            validate(self.rows, [], self.ids, "baseline-v1")

    def test_score_gate(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(score, "ROOT", Path(tmp)), \
                patch.object(score, "partition", side_effect=lambda _: {"ids": self.ids}), \
                patch.object(score, "read_jsonl") as reader, contextlib.redirect_stderr(io.StringIO()):
            root = Path(tmp) / "artifacts/test"
            args = ["score", "--allow-test"]
            with patch.object(sys, "argv", args), self.assertRaises(SystemExit):
                score.main()
            for name in VERSIONS:
                write_jsonl(root/name/"extractions.jsonl", self.rows)
                write_jsonl(root/name/"proposals.jsonl", [])
            digest, _ = bundle(root, self.ids)
            (root/"predictions.sha256").write_text(digest)
            bundle(root, self.ids, requested=digest)
            with patch.object(sys, "argv", args+["--predictions-hash", "0"*64]), self.assertRaises(ValueError):
                score.main()
            with patch.object(sys, "argv", args+["--predictions-hash", digest]):
                self.rows[0]["fields"]["amount_due"] = "1"
                write_jsonl(root/"final/extractions.jsonl", self.rows)
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    score.main()
                for name in VERSIONS:
                    path = root/name/"proposals.jsonl"
                    path.unlink()
                    with self.assertRaisesRegex(ValueError, "Missing"):
                        score.main()
                    write_jsonl(path, [])
            reader.assert_not_called()

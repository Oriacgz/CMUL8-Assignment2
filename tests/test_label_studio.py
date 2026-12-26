import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from PIL import Image

from invoice.label_studio_import import (FIELDS, OUTPUT, PAGES, PREFIX, ROOT, TASKS, VERSION,
                                         load_proposals, percent, pixels, save_once)
from invoice.references import dev_partition


class ImportTests(unittest.TestCase):
    def test_round_trip(self):
        for box in ([0, 0, 1706, 2209], [1314, 252, 1450, 280], [1, 1, 2, 2]):
            value = percent(box, 1706, 2209)
            self.assertEqual(value["width"], 100*(box[2]-box[0])/1706)
            actual = pixels(value, 1706, 2209)
            self.assertTrue(all(abs(a-b) <= 1 for a, b in zip(box, actual)))
        with self.assertRaises(ValueError):
            percent([0, 0, 101, 25], 100, 100)

    def test_original_is_write_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"tasks.json"
            save_once(path, [1])
            save_once(path, [1])
            with self.assertRaises(ValueError):
                save_once(path, [2])
            self.assertEqual(json.loads(path.read_bytes()), [1])

    def test_controls(self):
        root = ET.parse(ROOT/"label_studio/labeling_config.xml")
        self.assertEqual(root.find("Image").get("value"), "$image")
        labels = root.findall("RectangleLabels/Label")
        self.assertEqual({a.get("value") for a in labels}, set(FIELDS))
        self.assertEqual(len({a.get("background") for a in labels}), len(FIELDS))
        self.assertEqual(root.find("TextArea").get("perRegion"), "true")

    def test_every_proposal_once_and_images_exist(self):
        rows = load_proposals(dev_partition())
        expected = {p["proposal_id"]: p for p in rows}
        seen, pages = Counter(), set()
        image_sizes = {}
        for task in json.loads(TASKS.read_bytes()):
            data = task["data"]
            key = data["document_id"], data["page"]
            self.assertNotIn(key, pages)
            pages.add(key)
            stem = f"{key[0]}_p{key[1]}"
            self.assertEqual(data["task_id"], stem)
            self.assertEqual(data["image"], PREFIX + stem + ".png")
            pred, = task["predictions"]
            self.assertEqual(pred["model_version"], VERSION)
            regions = pred["result"]
            self.assertGreater(len(regions), 0)
            for rect, text in zip(regions[::2], regions[1::2], strict=True):
                uid = rect["id"]
                p = expected[uid]
                seen[uid] += 1
                self.assertEqual((p["id"], p["page"]), key)
                size = p["image_width"], p["image_height"]
                self.assertEqual(image_sizes.setdefault(stem, size), size)
                for entry in (rect, text):
                    self.assertEqual(entry["id"], uid)
                    self.assertEqual(entry["meta"]["proposal_id"], uid)
                    self.assertEqual(entry["meta"]["candidate_id"], p["candidate_id"])
                    self.assertEqual((entry["original_width"], entry["original_height"]), size)
                    self.assertEqual(entry["to_name"], "image")
                self.assertEqual((rect["type"], rect["from_name"]), ("rectanglelabels", "field"))
                self.assertEqual((text["type"], text["from_name"]), ("textarea", "value"))
                self.assertEqual(rect["value"]["rectanglelabels"], [p["field"]])
                self.assertEqual(text["value"]["text"], [p["value"]])
                self.assertEqual(pixels(rect["value"], *size), p["box"])
        self.assertEqual(seen, Counter(expected.keys()))
        self.assertEqual(pages, {(p["id"], p["page"]) for p in rows})

        if not PAGES.exists():
            self.skipTest("page images are not committed; run `uv run python -m invoice.render_pages` "
                          "or the documented command from README.md to create data/work/pages")
        for stem, size in image_sizes.items():
            path = PAGES / (stem + ".png")
            self.assertTrue(path.is_file(), f"Run uv run python -m invoice.label_studio_import for {path}")
            with Image.open(path) as im:
                self.assertEqual(im.size, size)
                im.verify()

    def test_review_coverage(self):
        split = dev_partition()
        picks = json.loads((OUTPUT/"review_manifest.json").read_bytes())["documents"]
        self.assertEqual(len(picks), 12)
        self.assertEqual(len({d["id"] for d in picks}), 12)
        tasks = {t["data"]["task_id"]: t["data"]["document_id"] for t in json.loads(TASKS.read_bytes())}
        for d in picks:
            self.assertIn(d["id"], split["ids"])
            self.assertTrue(d["reason"] and d["task_ids"])
            self.assertTrue(all(tasks[t] == d["id"] for t in d["task_ids"]))
        self.assertEqual({d["layout_family"] for d in picks if d["layout_family"]},
                         {f"layout-{n}" for n in range(1, 6)})
        self.assertEqual({d["quality_bucket"] for d in picks}, {"low", "medium", "high"})
        self.assertEqual({d["page_bucket"] for d in picks}, {"1", "2", "3+"})
        self.assertTrue({"baseline_correct", "wrong_value", "missing", "low_iou", "correct_joint"}
                        <= set().union(*(d["evidence"] for d in picks)))

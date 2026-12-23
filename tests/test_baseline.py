"""Geometry and selection tests on synthetic OCR only."""
import unittest

from invoice.baseline import page_proposals, select


def page(number, lines):
    words = []
    for row, line in enumerate(lines):
        for x, text in line:
            y = 20*row
            words.append(dict(text=text, box=[x, y, x+8*len(text), y+15], line=[1, 1, row]))
    return dict(page=number, image_width=800, image_height=1000, words=words)


class BaselineTests(unittest.TestCase):
    def test_candidates_and_page_preference(self):
        first = page(1, [[(0, "Total:"), (160, "$15.00"), (260, "$15.00")]])
        later = page(2, [[(0, "Total"), (50, "$20.00")]])
        hits = [p for doc in (later, first) for p in page_proposals("sample", doc)]
        self.assertEqual(len({p["proposal_id"] for p in hits}), 3)
        self.assertEqual(select(hits)["total_amount"], "$15.00")
        self.assertEqual(select(hits[:1])["total_amount"], "$20.00")
        self.assertEqual(len(select([])), 5)
        self.assertTrue(all(v is None for v in select([]).values()))

    def test_below_and_right(self):
        first = page(1, [[(0, "Invoice"), (68, "No."), (120, "001-A")],
                         [(0, "Invoice"), (70, "Date"), (120, "May"), (160, "2,"), (190, "1998")],
                         [(0, "P.O."), (70, "A-123")],
                         [(0, "Total"), (60, "Amount"), (130, "Due")], [(0, "$"), (15, "99.00")]])
        fields = select(list(page_proposals("sample", first)))
        self.assertEqual(fields, dict(invoice_number="001-A", invoice_date="May 2, 1998",
                                      purchase_order_number="A-123", amount_due="$ 99.00",
                                      total_amount=None))

"""Raw examples from the frozen DEV reference review."""
import unittest
from decimal import Decimal

from invoice.normalize import normalize


class NormalizationTests(unittest.TestCase):
    def test_year_boundaries(self):
        # Synthetic boundary checks, separate from DEV examples.
        for year in (1969, 1970, 2010, 2011):
            iso = f"{year}-01-02"
            extra = ["out_of_observed_range"] if year in (1969, 2011) else []
            with self.subTest(year=year):
                self.assertEqual(normalize("invoice_date", iso), (iso, extra))
                self.assertEqual(normalize("invoice_date", f"January 2, {year}"), (iso, extra))
                self.assertEqual(normalize("invoice_date", f"1/2/{year % 100:02d}"),
                                 (iso, ["ambiguous", *extra]))

    def test_nine_review_flags(self):
        cases = [
            ("fspb0030", "invoice_date", "Novemer 28, 1983", "1983-11-28", []),
            ("pkjv0131", "invoice_date", "October 27. 1977", "1977-10-27", []),
            ("fqcm0034", "total_amount", "10.00T", "10.00", ["trailing_letters"]),
            ("tfyx0118", "total_amount", "$15.769.00", "15769.00", ["multiple_periods"]),
            ("xmjb0108", "total_amount", "$3, 825.50", "3825.50", []),
            ("fjvp0060", "amount_due", "1,66667", "166667", ["unparseable"]),
            ("ptkv0039", "amount_due", "1, 458.27", "1458.27", []),
            ("rtnb0108", "amount_due", "$1, 300.00", "1300.00", []),
            ("tnvf0145", "amount_due", "1 420.02", "1420.02", []),
        ]
        for doc, field, raw, expected, flags in cases:
            with self.subTest(doc=doc):
                self.assertEqual(normalize(field, raw), (expected, flags))

    def test_hmfk0009_both_labels(self):
        self.assertEqual(normalize("invoice_date", "2/26/98"), ("1998-02-26", []))
        self.assertEqual(normalize("invoice_date", "12315"), ("12315", ["unparseable"]))

    def test_dates(self):
        for raw, expected, flags in [
            ("20/07/2000", "2000-07-20", []),
            ("12/12/2002", "2002-12-12", []),
            ("06/01/89", "1989-06-01", ["ambiguous"]),
            ("06/08/'01", "2001-06-08", ["ambiguous"]),
            ("3 31 80", "1980-03-31", []),
            ("SEPT. 30, 1982", "1982-09-30", []),
            ("FEB12/03", "2003-02-12", []),
            ("08-OCT-85", "1985-10-08", []),
            ("23 MAY 95", "1995-05-23", []),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(normalize("invoice_date", raw), (expected, flags))

    def test_exact_amounts(self):
        for raw, expected, flags in [
            ("$11,680", "11680.00", []),
            ("48.1", "48.10", []),
            ("5,788.50CR", "5788.50", ["trailing_letters"]),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(normalize("total_amount", raw), (expected, flags))
        a, _ = normalize("total_amount", "$15.769.00")
        b, _ = normalize("total_amount", "$15,769.00")
        self.assertEqual(Decimal(a), Decimal(b))

    def test_identifiers(self):
        self.assertEqual(normalize("invoice_number", "0001021271"), ("0001021271", []))
        self.assertEqual(normalize("invoice_number", "VC 3847/A-G"), ("VC3847/A-G", []))
        self.assertEqual(normalize("purchase_order_number", "#317-A"), ("317-A", []))
        self.assertEqual(normalize("purchase_order_number", "310-1302 5200"), ("310-13025200", []))

    def test_literal_none(self):
        for doc in ("fqcm0034", "qljn0026", "xlwv0042"):
            with self.subTest(doc=doc):
                self.assertEqual(normalize("purchase_order_number", "NONE"), ("NONE", ["literal_none"]))

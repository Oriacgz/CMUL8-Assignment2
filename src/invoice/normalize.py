"""Shared, non-mutating normalization for predictions and references."""

import re
from datetime import date
from decimal import Decimal

Result = tuple[str | None, list[str]]
YEAR_PIVOT = 50
MONTHS = {name: n for n, name in enumerate(
    "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1
)}
NUMERIC = re.compile(r"(\d{1,2})\s*([./ -])\s*(\d{1,2})\s*\2\s*['’]?(\d{2}|\d{4})")
NAMED = re.compile(
    r"(?:([A-Za-z]{3,})\.?[ -]*(\d{1,2})|(\d{1,2})[ -]+([A-Za-z]{3,})\.?)"
    r"[,./ -]+['’]?(\d{2}|\d{4})"
)


def _parsed_date(parsed: date, flags: list[str]) -> Result:
    if not 1970 <= parsed.year <= 2010:
        flags = [*flags, "out_of_observed_range"]
    return parsed.isoformat(), flags


def normalize_date(value: str | None) -> Result:
    if value is None:
        return None, []
    text = " ".join(value.split())
    flags = []
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            return _parsed_date(date.fromisoformat(text), flags)
        if match := NUMERIC.fullmatch(text):
            first, _, second, year = match.groups()
            month, day = int(first), int(second)
            if month > 12:
                month, day = day, month
            elif day <= 12 and month != day:
                flags.append("ambiguous")
        elif match := NAMED.fullmatch(text):
            name, day_after, day_before, suffix, year = match.groups()
            month = MONTHS[(name or suffix)[:3].upper()]
            day = int(day_after or day_before)
        else:
            return text, ["unparseable"]
        y = int(year)
        if len(year) == 2:
            y += 2000 if y < YEAR_PIVOT else 1900
        return _parsed_date(date(y, month, day), flags)
    except (ValueError, KeyError):
        return text, ["unparseable"]


def normalize_amount(value: str | None) -> Result:
    if value is None:
        return None, []
    text = "".join(value.split()).removeprefix("$")
    flags = []
    if suffix := re.search(r"[A-Za-z]+$", text):
        flags.append("trailing_letters")
        text = text[:suffix.start()]
    if text.count(".") > 1:
        flags.append("multiple_periods")
    whole, dot, fraction = text.rpartition(".")
    if not dot:
        whole, fraction = text, ""
    if "," in whole and not re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+", whole):
        return text.replace(",", ""), flags + ["unparseable"]
    whole = whole.replace(",", "").replace(".", "")
    number = whole + dot + fraction
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d{0,2})?|\.\d{1,2})", number):
        return text, flags + ["unparseable"]
    return format(Decimal(number), ".2f"), flags


def normalize_identifier(value: str | None) -> Result:
    if value is None:
        return None, []
    text = "".join(value.split()).upper().removeprefix("#")
    return text, ["literal_none"] if text == "NONE" else []


def normalize(field: str, value: str | None) -> Result:
    if field == "invoice_date":
        return normalize_date(value)
    if field in {"total_amount", "amount_due"}:
        return normalize_amount(value)
    if field in {"invoice_number", "purchase_order_number"}:
        return normalize_identifier(value)
    raise ValueError(f"Unknown field: {field}")

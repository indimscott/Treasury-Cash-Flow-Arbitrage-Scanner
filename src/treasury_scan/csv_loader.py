import csv
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from .scanner import Quote


def positive_decimal(value: str) -> Decimal:
    number = Decimal(value)
    if not number.is_finite() or number <= 0:
        raise ValueError(f"Expected a positive number, got {value!r}")
    return number


def load_securities(
    securities_path: Path,
) -> tuple[dict[str, dict[str, Decimal]], dict[str, str]]:
    notes: dict[str, dict[str, Decimal]] = {}
    strip_ids: dict[str, str] = {}
    security_types: dict[str, str] = {}
    with securities_path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            security_id = row["security_id"]
            kind = row["security_type"]
            payment_date = date.fromisoformat(row["payment_date"]).isoformat()
            amount = positive_decimal(row["payment_per_100_face"])
            if security_types.setdefault(security_id, kind) != kind:
                raise ValueError(f"Conflicting security types for {security_id}")
            if kind == "treasury_note":
                payments = notes.setdefault(security_id, {})
                payments[payment_date] = payments.get(payment_date, Decimal(0)) + amount
            elif kind == "strip":
                if amount != 100 or security_id in strip_ids.values() or payment_date in strip_ids:
                    raise ValueError(f"Expected one STRIP paying $100 on {payment_date}")
                strip_ids[payment_date] = security_id
            else:
                raise ValueError(f"Unsupported security type: {kind}")
    if not notes:
        raise ValueError("The securities CSV must include at least one Treasury note")
    return notes, strip_ids


def load_quotes(quotes_path: Path) -> tuple[dict[str, Quote], date]:
    quotes: dict[str, Quote] = {}
    snapshots = set()
    with quotes_path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            security_id = row["security_id"]
            bid = positive_decimal(row["bid_dirty_per_100_face"])
            ask = positive_decimal(row["ask_dirty_per_100_face"])
            if bid > ask or security_id in quotes:
                raise ValueError(f"Invalid or duplicate quote for {security_id}")
            timestamp_text = row["quote_timestamp_utc"]
            if timestamp_text.endswith("Z"):
                timestamp_text = timestamp_text.removesuffix("Z") + "+00:00"
            timestamp = datetime.fromisoformat(timestamp_text)
            settlement = date.fromisoformat(row["settlement_date"])
            if timestamp.tzinfo is None:
                raise ValueError("Quote timestamps must include a timezone")
            snapshots.add((timestamp, settlement))
            quotes[security_id] = Quote(bid, ask)
    if len(snapshots) != 1:
        raise ValueError("Quotes must share one timestamp and settlement date")

    _, settlement = next(iter(snapshots))
    return quotes, settlement

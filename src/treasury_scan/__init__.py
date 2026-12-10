import argparse
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .scanner import Quote, scan_note


def positive_decimal(value: str) -> Decimal:
    number = Decimal(value)
    if not number.is_finite() or number <= 0:
        raise ValueError(f"Expected a positive number, got {value!r}")
    return number


def run(securities_path: Path, quotes_path: Path, cost: Decimal) -> None:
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

    quotes = {}
    snapshots = set()
    with quotes_path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            security_id = row["security_id"]
            bid = positive_decimal(row["bid_dirty_per_100_face"])
            ask = positive_decimal(row["ask_dirty_per_100_face"])
            if bid > ask or security_id in quotes:
                raise ValueError(f"Invalid or duplicate quote for {security_id}")
            timestamp = datetime.fromisoformat(row["quote_timestamp_utc"])
            settlement = date.fromisoformat(row["settlement_date"])
            if timestamp.tzinfo is None:
                raise ValueError("Quote timestamps must include a timezone")
            snapshots.add((timestamp, settlement))
            quotes[security_id] = Quote(bid, ask)
    if len(snapshots) != 1:
        raise ValueError("Quotes must share one timestamp and settlement date")

    _, settlement = next(iter(snapshots))
    strips = {
        payment_date: (security_id, quotes[security_id])
        for payment_date, security_id in strip_ids.items()
        if security_id in quotes
    }
    print(f"Amounts per $100 of note face value. Estimated cost: ${cost:.2f}")
    for security_id, payments in notes.items():
        print(f"\n{security_id}")
        future_payments = {
            payment_date: amount
            for payment_date, amount in payments.items()
            if payment_date > settlement.isoformat()
        }
        if security_id not in quotes or not future_payments:
            print("  Cannot evaluate: missing note quote or no payments after settlement")
            continue
        result = scan_note(future_payments, quotes[security_id], strips)
        if result.missing_dates:
            print(f"  Cannot evaluate: missing STRIP quote for {', '.join(result.missing_dates)}")
            continue
        for position in result.positions:
            print(
                f"  {position.payment_date}  {position.security_id}"
                f"  face ${position.face_value:.4f}"
                f"  bid value ${position.bid_value:.4f}  ask value ${position.ask_value:.4f}"
            )
        directions = (
            ("Buy note, short STRIPS", result.buy_note_gross),
            ("Buy STRIPS, short note", result.buy_strips_gross),
        )
        for direction, gross in directions:
            if gross is None:
                continue
            net = gross - cost
            status = "candidate pricing gap" if net > 0 else "no positive gap after costs"
            print(f"  {direction}: gross {gross:+.4f}, net {net:+.4f} ({status})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan Treasury note and STRIP pricing gaps.")
    parser.add_argument("securities", type=Path)
    parser.add_argument("quotes", type=Path)
    parser.add_argument("--cost", default="0.10", help="Estimated cost per $100 face value")
    args = parser.parse_args()
    try:
        cost = Decimal(args.cost)
        if not cost.is_finite() or cost < 0:
            raise ValueError("Cost must be finite and nonnegative")
        run(args.securities, args.quotes, cost)
    except (KeyError, OSError, ValueError, InvalidOperation, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

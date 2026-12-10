import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .csv_loader import load_quotes, load_securities
from .scanner import scan_note


def run(securities_path: Path, quotes_path: Path, cost: Decimal) -> None:
    notes, strip_ids = load_securities(securities_path)
    quotes, settlement = load_quotes(quotes_path)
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
        for position in result.positions:
            print(
                f"  {position.payment_date}  {position.security_id}"
                f"  face ${position.face_value:.4f}"
                f"  bid value ${position.bid_value:.4f}  ask value ${position.ask_value:.4f}"
            )
        if result.missing_dates:
            print(f"  Cannot evaluate: missing STRIP quote for {', '.join(result.missing_dates)}")
            continue
        directions = (
            ("Buy note, short STRIPS", result.buy_note_gross),
            ("Buy STRIPS, short note", result.buy_strips_gross),
        )
        for direction, gross in directions:
            if gross is None:
                continue
            net = gross - cost
            status = "candidate pricing gap" if net > 0 else "no positive gap after costs"
            print(
                f"  {direction}: gross {gross:+.4f}, estimated cost ${cost:.4f},"
                f" net {net:+.4f} ({status})"
            )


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

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Quote:
    bid: Decimal
    ask: Decimal


@dataclass(frozen=True)
class StripPosition:
    security_id: str
    payment_date: str
    face_value: Decimal
    bid_value: Decimal
    ask_value: Decimal


@dataclass(frozen=True)
class ScanResult:
    positions: tuple[StripPosition, ...]
    missing_dates: tuple[str, ...]
    buy_note_gross: Decimal | None
    buy_strips_gross: Decimal | None


def scan_note(
    payments: dict[str, Decimal],
    note_quote: Quote,
    strips: dict[str, tuple[str, Quote]],
) -> ScanResult:
    positions = []
    missing_dates = []
    for payment_date, payment in sorted(payments.items()):
        if payment_date not in strips:
            missing_dates.append(payment_date)
            continue
        security_id, quote = strips[payment_date]
        units = payment / 100
        positions.append(
            StripPosition(
                security_id, payment_date, payment, units * quote.bid, units * quote.ask
            )
        )

    if missing_dates:
        return ScanResult(tuple(positions), tuple(missing_dates), None, None)

    basket_bid = sum(position.bid_value for position in positions)
    basket_ask = sum(position.ask_value for position in positions)
    return ScanResult(
        tuple(positions), (), basket_bid - note_quote.ask, note_quote.bid - basket_ask
    )

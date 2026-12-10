import io
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path

from treasury_scan import run


PROJECT = Path(__file__).resolve().parents[1]


class DemoOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            run(PROJECT / "securities.csv", PROJECT / "quotes.csv", Decimal("0.10"))
        _, *notes = output.getvalue().strip().split("\n\n")
        cls.reports = dict(note.split("\n", 1) for note in notes)

    def test_buy_note_gap_survives_costs(self) -> None:
        report = self.reports["91282CPS4"]
        self.assertIn("2027-12-31  DEMO-STRIP-2027-12-31  face $101.6875", report)
        self.assertIn(
            "Buy note, short STRIPS: gross +0.3500, estimated cost $0.1000,"
            " net +0.2500 (candidate pricing gap)",
            report,
        )
        self.assertIn("Buy STRIPS, short note: gross -0.4320", report)

    def test_buy_strips_gap_is_consumed_by_costs(self) -> None:
        report = self.reports["91282CMP3"]
        self.assertIn(
            "Buy STRIPS, short note: gross +0.0600, estimated cost $0.1000,"
            " net -0.0400 (no positive gap after costs)",
            report,
        )

    def test_incomplete_match_displays_positions_and_missing_date(self) -> None:
        report = self.reports["91282CQH7"]
        self.assertIn("2027-03-31  DEMO-STRIP-2027-03-31", report)
        self.assertIn("2027-09-30  DEMO-STRIP-2027-09-30", report)
        self.assertIn("missing STRIP quote for 2028-03-31", report)
        self.assertNotIn("gross", report)

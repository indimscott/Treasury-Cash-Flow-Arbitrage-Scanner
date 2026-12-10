# Treasury Cash Flow Arbitrage Scanner

This Python CLI compares the price of a Treasury note with a set of Treasury STRIPS that makes the same payments. It uses bid and ask quotes to flag gaps that survive an estimated trading cost and identifies cash flows with missing quotes.

## Usage

From the project directory, run the demo:

```sh
uv run treasury-scan securities.csv quotes.csv --cost 0.10
```

The amount for each STRIP is its face value per $100 of note face value. Gross and net gaps use the same basis. The command checks both trade directions. Estimated costs are in dollars per $100 of note face value.

The sample note schedules are based on Treasury auction results. The STRIP identifiers and all quotes are synthetic. With the demo cost, note 91282CPS4 has a net gap of about $0.25, note 91282CMP3 has a positive gross gap that falls below zero after costs, and note 91282CQH7 is missing the STRIP quote for March 31, 2028. A flagged gap is a candidate. Executing the trade also depends on borrowing availability and tradable sizes.

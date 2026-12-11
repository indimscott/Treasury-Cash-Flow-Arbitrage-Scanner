# Treasury Cash Flow Arbitrage Scanner

This Python command-line tool compares the executable bid and ask prices of a Treasury note with a basket of Treasury STRIPS that makes the same payments on the same dates. It flags pricing gaps that survive estimated trading costs and reports missing STRIP quotes by payment date.

## Usage

You’ll need Python 3.11 or later and [uv](https://docs.astral.sh/uv/).

### Run the demo from the repository

Run these commands to clone the repository and scan the two included CSVs.

```sh
git clone https://github.com/indimscott/Treasury-Cash-Flow-Arbitrage-Scanner.git
cd Treasury-Cash-Flow-Arbitrage-Scanner
uv run --locked --no-editable treasury-scan securities.csv quotes.csv --cost 0.10
```

`securities.csv` contains scheduled note payments and STRIP payment dates. `quotes.csv` contains dirty bid and ask prices for a single quote snapshot and settlement date. The demo uses synthetic quotes and STRIP identifiers.

### Install into another uv project

From a uv project, install the CLI from GitHub.

```sh
uv add "git+https://github.com/indimscott/Treasury-Cash-Flow-Arbitrage-Scanner.git"
```

Then run the installed command with paths to your two CSVs. The paths below assume you copied both demo CSVs into the current directory.

```sh
uv run treasury-scan securities.csv quotes.csv --cost 0.10
```

### CSV input format

Use these exact column names in the header row. Use the same security ID in both files to link a quote to its payment schedule.

#### `securities.csv`

| Required column | Value |
| --- | --- |
| `security_id` | Security identifier, such as a Treasury note CUSIP. Repeat it for each scheduled payment on that note. |
| `security_type` | `treasury_note` or `strip`. |
| `payment_date` | Payment date in `YYYY-MM-DD` format. |
| `payment_per_100_face` | Positive cash payment in dollars per $100 of security face value. Include principal in the note’s maturity payment. Each STRIP pays `100`. |

Include at least one Treasury note. Use one row per STRIP and at most one STRIP per payment date. The scanner considers payments after settlement and matches them to STRIPS by exact date. The demo’s `cash_flow_source` column is optional.

#### `quotes.csv`

| Required column | Value |
| --- | --- |
| `security_id` | Identifier matching the entry in `securities.csv`. |
| `quote_timestamp_utc` | ISO 8601 timestamp with a timezone, such as `2026-12-09T18:00:00Z`. |
| `settlement_date` | Settlement date in `YYYY-MM-DD` format. |
| `bid_dirty_per_100_face` | Positive bid price in dollars per $100 of security face value, including any accrued interest. |
| `ask_dirty_per_100_face` | Positive ask price on the same basis, at least as high as the bid. |

Use one quote row per security, with the same timestamp and settlement date on every row. A missing STRIP quote is reported by payment date. The demo’s `quote_source` column is optional.

### Read the results

The scanner sizes each STRIP position in dollars of STRIP face value per $100 of note face value. It checks both trade directions using ask prices for purchases and bid prices for short sales. Gross gaps, estimated costs, and net gaps are in dollars per $100 of note face value. The demo deducts $0.10 from each gross gap.

A positive net gap flags a candidate trade for the quoted snapshot after a flat estimated cost. Execution depends on borrowing availability for the short positions, tradable sizes, and actual costs.

| Note | Demo result |
| --- | --- |
| `91282CPS4` | Buying the note and shorting the STRIPS yields about +$0.35 gross and +$0.25 net. |
| `91282CMP3` | Buying the STRIPS and shorting the note yields about +$0.06 gross and −$0.04 net. |
| `91282CQH7` | Two matched positions are shown. The missing STRIP quote for March 31, 2028 prevents pricing the complete basket. |

[View the source repository on GitHub](https://github.com/indimscott/Treasury-Cash-Flow-Arbitrage-Scanner).

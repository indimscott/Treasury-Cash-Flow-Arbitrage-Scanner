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

### Read the results

The scanner sizes each STRIP position in dollars of STRIP face value per $100 of note face value. It checks both trade directions using ask prices for purchases and bid prices for short sales. Gross gaps, estimated costs, and net gaps are in dollars per $100 of note face value. The demo deducts $0.10 from each gross gap.

A positive net gap flags a candidate trade for the quoted snapshot after a flat estimated cost. Execution depends on borrowing availability for the short positions, tradable sizes, and actual costs.

| Note | Demo result |
| --- | --- |
| `91282CPS4` | Buying the note and shorting the STRIPS yields about +$0.35 gross and +$0.25 net. |
| `91282CMP3` | Buying the STRIPS and shorting the note yields about +$0.06 gross and −$0.04 net. |
| `91282CQH7` | Two matched positions are shown. The missing STRIP quote for March 31, 2028 prevents pricing the complete basket. |

[View the source repository on GitHub](https://github.com/indimscott/Treasury-Cash-Flow-Arbitrage-Scanner).

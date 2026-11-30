# 📒 Trading Journal (Python + SQL)

A command-line trading journal that stores trades in a **SQLite** database and uses **SQL queries** to analyse performance: win rate, net profit, profit factor, average R-multiple, max drawdown, and breakdowns by market, direction and time of day.

Built for the markets I trade: **gold (XAUUSD), Nasdaq (NAS100), Dow Jones (US30) and U.S. oil (USOIL)**.

## Features
- SQLite database with a clear schema (`schema.sql`)
- Import trades from CSV or add them one at a time
- P/L calculated automatically from entry, exit, lot size and contract value
- Reports written in SQL (`queries.sql`): `GROUP BY` market, direction and hour
- Extra metrics in Python: profit factor, average R, max drawdown
- Unit tests with `unittest`

## Run it
Needs Python 3.8+ only. No extra packages.

```bash
python journal.py import sample_trades.csv
python journal.py report
```

Add your own trade:
```bash
python journal.py add XAUUSD long 2650 2660 2645 0.2 --opened "2026-11-03 14:35" --closed "2026-11-03 15:10" --notes "breakout"
```

Run the tests:
```bash
python -m unittest -v
```

## Example output (sample data)
```
=== TRADING JOURNAL REPORT ===

Trades:         36
Win rate:       63.9%
Net P/L:        $3,234.00
Profit factor:  3.97
Average R:      0.91R
Max drawdown:   $240.00

By symbol
symbol  trades  win %  net $   avg $
------  ------  -----  ------  -----
USOIL   10      70.0   1250.0  125.0
XAUUSD  6       83.3   960.0   160.0
NAS100  12      58.3   664.0   55.33
US30    8       50.0   360.0   45.0
```
`sample_trades.csv` contains **generated sample trades** for demonstration, not real account results.

## Project structure
```
journal.py        command-line app and calculations
schema.sql        database table definition
queries.sql       SQL used for the reports
sample_trades.csv demo data
test_journal.py   unit tests
```

## Key formulas
- **P/L** = price move × contract value per lot × lots
- **R-multiple** = price move ÷ distance from entry to stop
- **Profit factor** = gross profit ÷ gross loss
- **Max drawdown** = largest fall from a peak in the running equity curve

Contract values are common CFD defaults and differ between brokers.

---
Made by Mohammed Guail

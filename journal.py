"""
Trading Journal - log trades in a SQLite database and analyse performance.

Usage:
    python journal.py init                      # create the database
    python journal.py import sample_trades.csv  # load trades from a CSV file
    python journal.py add XAUUSD long 2650 2660 2645 0.2 --opened "2026-11-03 14:35" --closed "2026-11-03 15:10"
    python journal.py report                    # print the performance report
"""

import argparse
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
DB_PATH = HERE / "journal.db"

# Dollars gained/lost per 1.0 price move, per 1 lot (common CFD values; brokers differ).
CONTRACT_VALUE = {
    "XAUUSD": 100,
    "NAS100": 1,
    "US30": 1,
    "USOIL": 1000,
}


# ---------- database helpers ----------

def connect(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn):
    conn.executescript((HERE / "schema.sql").read_text())
    conn.commit()


def load_queries():
    """Read queries.sql and split it into {name: sql} using '-- name:' markers."""
    queries, name, lines = {}, None, []
    for line in (HERE / "queries.sql").read_text().splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(lines).strip()
            name, lines = line.split(":", 1)[1].strip(), []
        elif name:
            lines.append(line)
    if name:
        queries[name] = "\n".join(lines).strip()
    return queries


# ---------- trade logic ----------

def calc_pnl(symbol, direction, entry, exit_price, lots):
    """Profit/loss in dollars for a closed trade."""
    value = CONTRACT_VALUE.get(symbol.upper())
    if value is None:
        raise ValueError(f"Unknown symbol {symbol}. Known: {', '.join(CONTRACT_VALUE)}")
    move = exit_price - entry if direction == "long" else entry - exit_price
    return round(move * value * lots, 2)


def r_multiple(direction, entry, exit_price, stop):
    """Result measured in units of initial risk (1R = distance from entry to stop)."""
    risk = abs(entry - stop)
    if risk == 0:
        return 0.0
    move = exit_price - entry if direction == "long" else entry - exit_price
    return move / risk


def add_trade(conn, symbol, direction, entry, exit_price, stop, lots, opened_at, closed_at, notes=""):
    direction = direction.lower()
    if direction not in ("long", "short"):
        raise ValueError("direction must be 'long' or 'short'")
    pnl = calc_pnl(symbol, direction, entry, exit_price, lots)
    conn.execute(
        """INSERT INTO trades (opened_at, closed_at, symbol, direction, entry, exit, stop, lots, pnl, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (opened_at, closed_at, symbol.upper(), direction, entry, exit_price, stop, lots, pnl, notes),
    )
    conn.commit()
    return pnl


def import_csv(conn, csv_path):
    count = 0
    with open(csv_path, newline="") as f:
        for row in csv.DictReader(f):
            add_trade(
                conn,
                row["symbol"], row["direction"],
                float(row["entry"]), float(row["exit"]), float(row["stop"]), float(row["lots"]),
                row["opened_at"], row["closed_at"], row.get("notes", ""),
            )
            count += 1
    return count


def max_drawdown(pnls):
    """Largest drop from a peak in the running equity curve."""
    equity = peak = worst = 0.0
    for p in pnls:
        equity += p
        peak = max(peak, equity)
        worst = max(worst, peak - equity)
    return round(worst, 2)


# ---------- report ----------

def print_table(rows, headers):
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    print("  ".join(str(h).ljust(w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(str(v).ljust(w) for v, w in zip(r, widths)))
    print()


def report(conn):
    q = load_queries()
    o = conn.execute(q["overall"]).fetchone()
    if not o["trades"]:
        print("No trades yet. Use 'import' or 'add' first.")
        return

    trades = conn.execute("SELECT * FROM trades ORDER BY closed_at").fetchall()
    pf = round(o["gross_profit"] / o["gross_loss"], 2) if o["gross_loss"] else float("inf")
    avg_r = sum(r_multiple(t["direction"], t["entry"], t["exit"], t["stop"]) for t in trades) / len(trades)

    print("\n=== TRADING JOURNAL REPORT ===\n")
    print(f"Trades:         {o['trades']}")
    print(f"Win rate:       {o['win_rate']}%")
    print(f"Net P/L:        ${o['net_pnl']:,.2f}")
    print(f"Profit factor:  {pf}")
    print(f"Average R:      {avg_r:.2f}R")
    print(f"Max drawdown:   ${max_drawdown([t['pnl'] for t in trades]):,.2f}\n")

    print("By symbol")
    print_table([tuple(r) for r in conn.execute(q["by_symbol"])], ["symbol", "trades", "win %", "net $", "avg $"])
    print("By direction")
    print_table([tuple(r) for r in conn.execute(q["by_direction"])], ["direction", "trades", "win %", "net $"])
    print("By hour opened")
    print_table([tuple(r) for r in conn.execute(q["by_hour"])], ["hour", "trades", "win %", "net $"])


# ---------- command line ----------

def main():
    parser = argparse.ArgumentParser(description="Trading journal with SQLite")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="create the database")
    p_imp = sub.add_parser("import", help="import trades from CSV")
    p_imp.add_argument("csv_file")
    p_add = sub.add_parser("add", help="add one trade")
    p_add.add_argument("symbol")
    p_add.add_argument("direction", choices=["long", "short"])
    p_add.add_argument("entry", type=float)
    p_add.add_argument("exit", type=float)
    p_add.add_argument("stop", type=float)
    p_add.add_argument("lots", type=float)
    p_add.add_argument("--opened", required=True, help='e.g. "2026-11-03 14:35"')
    p_add.add_argument("--closed", required=True)
    p_add.add_argument("--notes", default="")
    sub.add_parser("report", help="show performance report")

    args = parser.parse_args()
    conn = connect()
    init_db(conn)

    if args.cmd == "init":
        print(f"Database ready: {DB_PATH.name}")
    elif args.cmd == "import":
        print(f"Imported {import_csv(conn, args.csv_file)} trades.")
    elif args.cmd == "add":
        pnl = add_trade(conn, args.symbol, args.direction, args.entry, args.exit, args.stop,
                        args.lots, args.opened, args.closed, args.notes)
        print(f"Trade saved. P/L: ${pnl:,.2f}")
    elif args.cmd == "report":
        report(conn)
    conn.close()


if __name__ == "__main__":
    main()

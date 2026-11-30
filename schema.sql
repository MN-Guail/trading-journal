-- Trading Journal schema (SQLite)

CREATE TABLE IF NOT EXISTS trades (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    opened_at   TEXT    NOT NULL,              -- ISO format: 2026-11-03 14:35
    closed_at   TEXT    NOT NULL,
    symbol      TEXT    NOT NULL,              -- XAUUSD, NAS100, US30, USOIL
    direction   TEXT    NOT NULL CHECK (direction IN ('long', 'short')),
    entry       REAL    NOT NULL,
    exit        REAL    NOT NULL,
    stop        REAL    NOT NULL,
    lots        REAL    NOT NULL CHECK (lots > 0),
    pnl         REAL    NOT NULL,              -- profit/loss in $
    notes       TEXT
);

CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol);
CREATE INDEX IF NOT EXISTS idx_trades_opened ON trades(opened_at);

-- Analysis queries used by journal.py (you can also run them in any SQLite viewer)

-- name: overall
SELECT
    COUNT(*)                                              AS trades,
    SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END)              AS wins,
    ROUND(100.0 * SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate,
    ROUND(SUM(pnl), 2)                                    AS net_pnl,
    ROUND(SUM(CASE WHEN pnl > 0 THEN pnl ELSE 0 END), 2)  AS gross_profit,
    ROUND(-SUM(CASE WHEN pnl < 0 THEN pnl ELSE 0 END), 2) AS gross_loss
FROM trades;

-- name: by_symbol
SELECT
    symbol,
    COUNT(*)                                              AS trades,
    ROUND(100.0 * SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate,
    ROUND(SUM(pnl), 2)                                    AS net_pnl,
    ROUND(AVG(pnl), 2)                                    AS avg_pnl
FROM trades
GROUP BY symbol
ORDER BY net_pnl DESC;

-- name: by_hour
SELECT
    CAST(strftime('%H', opened_at) AS INTEGER)            AS hour,
    COUNT(*)                                              AS trades,
    ROUND(100.0 * SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate,
    ROUND(SUM(pnl), 2)                                    AS net_pnl
FROM trades
GROUP BY hour
ORDER BY hour;

-- name: by_direction
SELECT
    direction,
    COUNT(*)                                              AS trades,
    ROUND(100.0 * SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate,
    ROUND(SUM(pnl), 2)                                    AS net_pnl
FROM trades
GROUP BY direction;

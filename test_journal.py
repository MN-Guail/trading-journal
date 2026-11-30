import sqlite3
import unittest

import journal


class TestJournal(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        journal.init_db(self.conn)

    def test_pnl_long_gold(self):
        # 0.2 lots, gold up $10 -> 10 * 100 * 0.2 = $200
        self.assertEqual(journal.calc_pnl("XAUUSD", "long", 2650, 2660, 0.2), 200.0)

    def test_pnl_short_nasdaq(self):
        # short 1 lot, price falls 50 points -> +$50
        self.assertEqual(journal.calc_pnl("NAS100", "short", 21000, 20950, 1), 50.0)

    def test_pnl_losing_oil(self):
        # long 0.1 lots, oil falls $0.50 -> -0.5 * 1000 * 0.1 = -$50
        self.assertEqual(journal.calc_pnl("USOIL", "long", 70.5, 70.0, 0.1), -50.0)

    def test_unknown_symbol(self):
        with self.assertRaises(ValueError):
            journal.calc_pnl("BTCUSD", "long", 1, 2, 1)

    def test_r_multiple(self):
        # risk 5, gained 10 -> 2R
        self.assertAlmostEqual(journal.r_multiple("long", 2650, 2660, 2645), 2.0)
        self.assertAlmostEqual(journal.r_multiple("short", 2650, 2655, 2655), -1.0)

    def test_max_drawdown(self):
        # equity: 100, 50, 150, 30 -> worst drop from 150 to 30 = 120
        self.assertEqual(journal.max_drawdown([100, -50, 100, -120]), 120)

    def test_add_and_query(self):
        journal.add_trade(self.conn, "XAUUSD", "long", 2650, 2660, 2645, 0.2, "2026-11-03 14:35", "2026-11-03 15:00")
        journal.add_trade(self.conn, "XAUUSD", "long", 2650, 2645, 2645, 0.2, "2026-11-04 15:35", "2026-11-04 16:00")
        q = journal.load_queries()
        o = self.conn.execute(q["overall"]).fetchone()
        self.assertEqual(o["trades"], 2)
        self.assertEqual(o["win_rate"], 50.0)
        self.assertEqual(o["net_pnl"], 100.0)

    def test_invalid_direction(self):
        with self.assertRaises(ValueError):
            journal.add_trade(self.conn, "XAUUSD", "up", 1, 2, 0, 1, "a", "b")


if __name__ == "__main__":
    unittest.main()

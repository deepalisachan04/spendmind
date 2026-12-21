import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import data_store as db
from advisor import spending_context
from limits import get_price_watch_alerts, check_spending_limits


class SpendingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        override = patch.object(db, "DB", temp.name + "/test.db")
        override.start()
        self.addCleanup(override.stop)
        db.init_db()

    def add(self, amount):
        db.save_purchase("Book", amount, "Books", "Happy", "Need", "", 0, 4)

    def test_order(self):
        for amount in [6, 1, 2, 3, 4, 5]:
            self.add(amount)
        with sqlite3.connect(db.DB) as conn:
            conn.execute("UPDATE purchases SET timestamp = '2026-01-0' || CAST(price AS INTEGER)")
        self.assertIn("₹20.00", spending_context(db.load_purchases()))

    def test_ties(self):
        self.add(6)
        self.add(2)
        with sqlite3.connect(db.DB) as conn:
            conn.execute("UPDATE purchases SET timestamp = '2026-01-01'")
        self.assertEqual([p['price'] for p in db.load_purchases()], [6, 2])

    def test_empty(self):
        self.assertIn("0 needs, 0 wants", spending_context([]))

    def test_target(self):
        self.add(4)
        self.assertEqual(get_price_watch_alerts(), [])
        self.add(5)
        self.assertIn("exceeds target", get_price_watch_alerts()[0])

    def test_budget(self):
        db.set_monthly_limit("Books", 4)
        self.add(5)
        self.assertEqual(len(check_spending_limits()), 1)

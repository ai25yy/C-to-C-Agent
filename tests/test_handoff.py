from dataclasses import replace
import unittest

from handoff import Ledger, Receipt


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger("example", "a" * 40)
        self.receipt = Receipt("example", "a" * 40, "first", "pass")

    def test_repeat_is_idempotent(self):
        self.assertEqual(self.ledger.accept(self.receipt), "accepted")
        self.assertEqual(self.ledger.accept(self.receipt), "duplicate")
        self.assertEqual(len(self.ledger.receipts), 1)

    def test_foreign_task_or_revision(self):
        for fields in ({"task": "another"}, {"revision": "b" * 40}):
            with self.assertRaises(ValueError):
                self.ledger.accept(replace(self.receipt, **fields))
        self.assertFalse(self.ledger.receipts)

    def test_invalid_input(self):
        for fields in ({"result": "unknown"}, {"delivery": ""}):
            with self.assertRaises(ValueError):
                self.ledger.accept(replace(self.receipt, **fields))
        with self.assertRaises(ValueError):
            Ledger("example", "abc")

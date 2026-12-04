import tempfile
from pathlib import Path
import unittest
from models import Account, Payment, open_database
import service


class PaymentsFixture:
    def __init__(self, test):
        self.test = test
        self.directory = tempfile.TemporaryDirectory(prefix="payments-case-")
        self.connections = {}

    def database(self, name):
        if name not in self.connections:
            self.connections[name] = open_database(
                str(Path(self.directory.name) / (name + ".db"))
            )
        return self.connections[name]

    def create(self, name, expected):
        self.test.assertEqual(service.create_account(self.database(name)), expected)

    def lookup(self, name, identifier, expected):
        self.test.assertEqual(
            service.get_account(self.database(name), identifier), expected
        )

    def pay(self, name, identifier, amount, expected):
        self.test.assertEqual(
            service.create_payment(self.database(name), identifier, amount), expected
        )

    def reopen(self, name):
        self.database(name).close()
        del self.connections[name]
        self.database(name)

    def close(self):
        for connection in self.connections.values():
            connection.close()
        self.directory.cleanup()


class TestPayments(unittest.TestCase):
    """Persistent account and payment behavior."""

    def test_example_balance(self):
        """The example creates an account and sums two payments."""
        fixture = PaymentsFixture(self)
        self.addCleanup(fixture.close)
        fixture.create("left", Account(1, 0))
        fixture.pay("left", 1, 1000, Payment(1, 1, 1000))
        fixture.pay("left", 1, 1500, Payment(2, 1, 1500))
        fixture.lookup("left", 1, Account(1, 2500))

    def test_second_account(self):
        """A second account starts with its own zero balance."""
        fixture = PaymentsFixture(self)
        self.addCleanup(fixture.close)
        fixture.create("left", Account(1, 0))
        fixture.pay("left", 1, 420, Payment(1, 1, 420))
        fixture.create("left", Account(2, 0))
        fixture.lookup("left", 2, Account(2, 0))

    def test_missing_account_and_id_sequence_preservation(self):
        """Missing accounts return None and missing payments consume no payment IDs."""
        fixture = PaymentsFixture(self)
        self.addCleanup(fixture.close)
        db = fixture.database("main")

        fixture.lookup("main", 1, None)
        fixture.pay("main", 1, 500, None)

        fixture.create("main", Account(1, 0))
        fixture.pay("main", 999, 250, None)
        fixture.lookup("main", 999, None)

        count = db.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
        self.assertEqual(count, 0)

        # First valid payment still receives id=1 after earlier missing-account rejections.
        fixture.pay("main", 1, 300, Payment(1, 1, 300))
        fixture.pay("main", 2, 100, None)
        fixture.pay("main", 1, 0, Payment(2, 1, 0))

        seq_row = db.execute(
            "SELECT seq FROM sqlite_sequence WHERE name = 'payments'"
        ).fetchone()
        self.assertEqual(seq_row[0], 2)

    def test_persistence_across_reopen_and_sequences(self):
        """Accounts, balances, and separate ID sequences survive closing and reopening."""
        fixture = PaymentsFixture(self)
        self.addCleanup(fixture.close)

        fixture.create("persist", Account(1, 0))
        fixture.create("persist", Account(2, 0))
        fixture.pay("persist", 1, 1000, Payment(1, 1, 1000))
        fixture.pay("persist", 1, 1000, Payment(2, 1, 1000))  # duplicate allowed
        fixture.pay("persist", 1, -2500, Payment(3, 1, -2500))  # negative balance allowed
        fixture.pay("persist", 1, 0, Payment(4, 1, 0))  # zero payment consumes id=4

        # Caller connection remains open and usable.
        db_before = fixture.database("persist")
        self.assertEqual(db_before.execute("SELECT 1").fetchone()[0], 1)

        fixture.reopen("persist")

        fixture.lookup("persist", 1, Account(1, -500))
        fixture.lookup("persist", 2, Account(2, 0))
        fixture.lookup("persist", 3, None)

        # Sequences continue from 3 (accounts) and 5 (payments) after reopen.
        fixture.create("persist", Account(3, 0))
        fixture.pay("persist", 2, 75, Payment(5, 2, 75))
        fixture.lookup("persist", 2, Account(2, 75))

    def test_independent_databases_isolated(self):
        """Separate database files maintain independent records and ID sequences."""
        fixture = PaymentsFixture(self)
        self.addCleanup(fixture.close)

        fixture.create("left", Account(1, 0))
        fixture.create("left", Account(2, 0))
        fixture.pay("left", 1, 900, Payment(1, 1, 900))
        fixture.pay("left", 2, -100, Payment(2, 2, -100))

        # Right database has no accounts yet and starts its own IDs at 1.
        fixture.lookup("right", 1, None)
        fixture.pay("right", 1, 50, None)
        fixture.create("right", Account(1, 0))
        fixture.pay("right", 1, 25, Payment(1, 1, 25))
        fixture.lookup("right", 1, Account(1, 25))
        fixture.lookup("left", 1, Account(1, 900))

    def test_exact_large_balances_and_cross_query_verification(self):
        """Cross-check service.get_account against independent raw SQL and Python sums."""
        fixture = PaymentsFixture(self)
        self.addCleanup(fixture.close)
        db = fixture.database("ledger")

        fixture.create("ledger", Account(1, 0))
        fixture.create("ledger", Account(2, 0))  # stays zero-payment

        amounts = [1_000_000_000, 1_000_000_000, 1_000_000_000, -500_000_000, 0, -1]
        for idx, amount in enumerate(amounts, start=1):
            fixture.pay("ledger", 1, amount, Payment(idx, 1, amount))

        fixture.reopen("ledger")
        db = fixture.database("ledger")

        for account_id in (1, 2):
            result = service.get_account(db, account_id)
            self.assertIsNotNone(result)
            self.assertIs(type(result.balance), int)

            # Independent check 1: raw payment rows summed in Python.
            raw_amounts = [
                row[0]
                for row in db.execute(
                    "SELECT amount FROM payments WHERE account_id = ? ORDER BY id",
                    (account_id,),
                ).fetchall()
            ]
            # Independent check 2: correlated scalar SQL subquery.
            row_count, scalar_sum = db.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM payments WHERE account_id = ?),
                    COALESCE((SELECT SUM(amount) FROM payments WHERE account_id = ?), 0)
                """,
                (account_id, account_id),
            ).fetchone()

            self.assertEqual(len(raw_amounts), row_count)
            self.assertEqual(result.balance, sum(raw_amounts))
            self.assertEqual(result.balance, scalar_sum)


if __name__ == "__main__":
    unittest.main()

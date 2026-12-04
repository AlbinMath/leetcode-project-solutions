import sqlite3
from models import Account, Payment


def create_account(database: sqlite3.Connection) -> Account:
    """Insert a new account row and return it with an initial zero balance."""
    cursor = database.execute("INSERT INTO accounts DEFAULT VALUES")
    database.commit()
    return Account(id=cursor.lastrowid, balance=0)


def get_account(database: sqlite3.Connection, account_id: int) -> Account | None:
    """Return the account and exact sum of its payments, or None if missing."""
    row = database.execute(
        """
        SELECT a.id, COALESCE(SUM(p.amount), 0)
        FROM accounts AS a
        LEFT JOIN payments AS p ON p.account_id = a.id
        WHERE a.id = ?
        GROUP BY a.id
        """,
        (account_id,),
    ).fetchone()
    if row is None:
        return None
    return Account(id=row[0], balance=row[1])


def create_payment(
    database: sqlite3.Connection, account_id: int, amount: int
) -> Payment | None:
    """Record a payment for an existing account, or return None without consuming an ID."""
    exists = database.execute(
        "SELECT 1 FROM accounts WHERE id = ?",
        (account_id,),
    ).fetchone()
    if exists is None:
        return None

    cursor = database.execute(
        "INSERT INTO payments (account_id, amount) VALUES (?, ?)",
        (account_id, amount),
    )
    database.commit()
    return Payment(id=cursor.lastrowid, account=account_id, amount=amount)

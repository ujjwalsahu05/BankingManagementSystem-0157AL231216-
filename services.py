from typing import List, Optional
import sqlite3

from db import get_connection
from models import Account


def create_customer(name: str, email: str, phone: str, address: str) -> int:
    """
    Create a new customer and return the new customer ID.
    """
    with get_connection() as conn:
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO customers (name, email, phone, address)
                VALUES (?, ?, ?, ?)
                """,
                (name, email, phone, address),
            )
        except sqlite3.IntegrityError as e:
            
            if "UNIQUE constraint failed: customers.email" in str(e):
                raise ValueError("A customer with this email already exists.") from e
            raise
        return cur.lastrowid




def create_account(customer_id: int, account_number: str, initial_deposit: float) -> int:
    """
    Create a new account for a customer and return the account ID.
    Optionally make an initial deposit.
    """
    if initial_deposit < 0:
        raise ValueError("Initial deposit cannot be negative.")

    with get_connection() as conn:
        cur = conn.cursor()

        
        cur.execute("SELECT id FROM customers WHERE id = ?", (customer_id,))
        if cur.fetchone() is None:
            raise ValueError("Customer ID not found.")

        
        try:
            cur.execute(
                """
                INSERT INTO accounts (customer_id, account_number, balance)
                VALUES (?, ?, ?)
                """,
                (customer_id, account_number, initial_deposit),
            )
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed: accounts.account_number" in str(e):
                raise ValueError("Account number already exists.") from e
            raise

        account_id = cur.lastrowid

        
        if initial_deposit > 0:
            cur.execute(
                """
                INSERT INTO transactions (account_id, type, amount, description)
                VALUES (?, 'DEPOSIT', ?, 'Initial deposit')
                """,
                (account_id, initial_deposit),
            )

        return account_id


def get_account_by_number(account_number: str) -> Optional[Account]:
    """
    Fetch account by account number. Returns Account object or None.
    """
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM accounts WHERE account_number = ?",
            (account_number,),
        )
        row = cur.fetchone()

        if row is None:
            return None

        return Account(
            id=row["id"],
            customer_id=row["customer_id"],
            account_number=row["account_number"],
            balance=row["balance"],
            status=row["status"],
            created_at=row["created_at"],
        )


def deposit(account_number: str, amount: float) -> None:
    """
    Deposit money into an account.
    """
    if amount <= 0:
        raise ValueError("Deposit amount must be positive.")

    with get_connection() as conn:
        cur = conn.cursor()

        
        cur.execute(
            "SELECT id FROM accounts WHERE account_number = ? AND status = 'ACTIVE'",
            (account_number,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError("Account not found or not active.")

        account_id = row["id"]

        
        cur.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ?",
            (amount, account_id),
        )

        
        cur.execute(
            """
            INSERT INTO transactions (account_id, type, amount, description)
            VALUES (?, 'DEPOSIT', ?, 'Deposit')
            """,
            (account_id, amount),
        )


def withdraw(account_number: str, amount: float) -> None:
    """
    Withdraw money from an account (if sufficient balance).
    """
    if amount <= 0:
        raise ValueError("Withdrawal amount must be positive.")

    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute(
            """
            SELECT id, balance
            FROM accounts
            WHERE account_number = ? AND status = 'ACTIVE'
            """,
            (account_number,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError("Account not found or not active.")

        account_id = row["id"]
        balance = float(row["balance"])

        if balance < amount:
            raise ValueError("Insufficient balance.")

        
        cur.execute(
            "UPDATE accounts SET balance = balance - ? WHERE id = ?",
            (amount, account_id),
        )

        
        cur.execute(
            """
            INSERT INTO transactions (account_id, type, amount, description)
            VALUES (?, 'WITHDRAW', ?, 'Withdrawal')
            """,
            (account_id, amount),
        )


def transfer(from_account_number: str, to_account_number: str, amount: float) -> None:
    """
    Transfer money from one account to another.
    """
    if amount <= 0:
        raise ValueError("Transfer amount must be positive.")
    if from_account_number == to_account_number:
        raise ValueError("Source and destination accounts must be different.")

    with get_connection() as conn:
        cur = conn.cursor()

        
        cur.execute(
            """
            SELECT id, balance
            FROM accounts
            WHERE account_number = ? AND status = 'ACTIVE'
            """,
            (from_account_number,),
        )
        from_row = cur.fetchone()
        if from_row is None:
            raise ValueError("Source account not found or not active.")

        from_id = from_row["id"]
        from_balance = float(from_row["balance"])

       
        cur.execute(
            """
            SELECT id
            FROM accounts
            WHERE account_number = ? AND status = 'ACTIVE'
            """,
            (to_account_number,),
        )
        to_row = cur.fetchone()
        if to_row is None:
            raise ValueError("Destination account not found or not active.")

        to_id = to_row["id"]

        if from_balance < amount:
            raise ValueError("Insufficient balance in source account.")

        
        cur.execute(
            "UPDATE accounts SET balance = balance - ? WHERE id = ?",
            (amount, from_id),
        )
        cur.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ?",
            (amount, to_id),
        )

       
        cur.execute(
            """
            INSERT INTO transactions (account_id, type, amount, description, related_account_id)
            VALUES (?, 'TRANSFER_OUT', ?, ?, ?)
            """,
            (from_id, amount, f"Transfer to {to_account_number}", to_id),
        )
        cur.execute(
            """
            INSERT INTO transactions (account_id, type, amount, description, related_account_id)
            VALUES (?, 'TRANSFER_IN', ?, ?, ?)
            """,
            (to_id, amount, f"Transfer from {from_account_number}", from_id),
        )


def get_balance(account_number: str) -> float:
    """
    Get the current balance of an account.
    """
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT balance FROM accounts WHERE account_number = ?",
            (account_number,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError("Account not found.")
        return float(row["balance"])


def get_transactions(account_number: str, limit: int = 10) -> List[sqlite3.Row]:
    """
    Get last N transactions for an account.
    Returns a list of rows (dict-like).
    """
    with get_connection() as conn:
        cur = conn.cursor()

        
        cur.execute(
            "SELECT id FROM accounts WHERE account_number = ?",
            (account_number,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError("Account not found.")

        account_id = row["id"]

        cur.execute(
            """
            SELECT *
            FROM transactions
            WHERE account_id = ?
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (account_id, limit),
        )
        return cur.fetchall()
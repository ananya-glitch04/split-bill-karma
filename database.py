"""
SQLite Database for tracking group splits and transaction history.

Tables:
  - groups: stores group information
  - expenses: individual expenses in a group
  - transactions: settled transactions between members
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debt_ledger.db")


def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            members TEXT NOT NULL  -- JSON array of member names
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER NOT NULL,
            payer TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            split_among TEXT NOT NULL,  -- JSON array of names
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (group_id) REFERENCES groups(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER NOT NULL,
            from_person TEXT NOT NULL,
            to_person TEXT NOT NULL,
            amount REAL NOT NULL,
            settled_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (group_id) REFERENCES groups(id)
        )
    """)
    
    conn.commit()
    conn.close()


def create_group(group_name: str, members: list) -> int:
    """Create a new group. Returns group id."""
    import json
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO groups (name, members) VALUES (?, ?)",
        (group_name, json.dumps(members))
    )
    group_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return group_id


def add_expense(group_id: int, payer: str, amount: float, 
                description: str, split_among: list) -> int:
    """Add an expense. Returns expense id."""
    import json
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO expenses (group_id, payer, amount, description, split_among) 
           VALUES (?, ?, ?, ?, ?)""",
        (group_id, payer, amount, description, json.dumps(split_among))
    )
    expense_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return expense_id


def get_group_expenses(group_id: int) -> list:
    """Get all expenses for a group."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM expenses WHERE group_id = ? ORDER BY created_at DESC",
        (group_id,)
    )
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def get_group(group_id: int) -> dict:
    """Get group info."""
    import json
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM groups WHERE id = ?", (group_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        result = dict(row)
        result["members"] = json.loads(result["members"])
        return result
    return None


def add_transaction(group_id: int, from_person: str, to_person: str, amount: float):
    """Record a settled transaction."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO transactions (group_id, from_person, to_person, amount) 
           VALUES (?, ?, ?, ?)""",
        (group_id, from_person, to_person, amount)
    )
    conn.commit()
    conn.close()


def get_transaction_history(group_id: int) -> list:
    """Get transaction history for a group."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM transactions WHERE group_id = ? ORDER BY settled_at DESC",
        (group_id,)
    )
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

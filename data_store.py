import os
import sqlite3
from datetime import datetime

DB = "spendmind.db"

def _connect():
    if os.getenv("SPENDMIND_PUBLIC_DEMO") != "1":
        return sqlite3.connect(DB)
    import streamlit as st
    if "_ledger" not in st.session_state:
        st.session_state["_ledger"] = sqlite3.connect(":memory:", check_same_thread=False)
    return st.session_state["_ledger"]


def _close(conn):
    if os.getenv("SPENDMIND_PUBLIC_DEMO") != "1":
        conn.close()


def init_db():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT,
            price REAL,
            category TEXT,
            mood TEXT,
            need_or_want TEXT,
            notes TEXT,
            is_recurring INTEGER,
            price_watch REAL,
            timestamp TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS limits (
            category TEXT PRIMARY KEY,
            monthly_limit REAL
        )
    """)
    conn.commit()
    _close(conn)

def save_purchase(item, price, category, mood, need_or_want, notes, is_recurring=0, price_watch=None):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO purchases (item, price, category, mood, need_or_want, notes, is_recurring, price_watch, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                   (item, price, category, mood, need_or_want, notes, is_recurring, price_watch, datetime.now().isoformat()))
    conn.commit()
    _close(conn)

def load_purchases():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("SELECT item, price, category, mood, need_or_want, notes, is_recurring, price_watch, timestamp FROM purchases ORDER BY timestamp ASC, id ASC")
    rows = cursor.fetchall()
    _close(conn)
    keys = ["item", "price", "category", "mood", "need_or_want", "notes", "is_recurring", "price_watch", "timestamp"]
    return [dict(zip(keys, row)) for row in rows]

def set_monthly_limit(category, limit_amount):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("REPLACE INTO limits (category, monthly_limit) VALUES (?, ?)", (category, limit_amount))
    conn.commit()
    _close(conn)

def get_monthly_limits():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("SELECT category, monthly_limit FROM limits")
    rows = cursor.fetchall()
    _close(conn)
    return dict(rows)

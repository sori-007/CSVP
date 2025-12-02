import sqlite3
from pathlib import Path

# Path to SQLite database file
DB_PATH = Path(__file__).parent / "mappings.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Table: mappings
    c.execute("""
        CREATE TABLE IF NOT EXISTS mappings (
            id INTEGER PRIMARY KEY,
            supplier_name TEXT,
            original_header TEXT,
            mapped_field TEXT
        )
    """)

    # Table: companies
    c.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY,
            canonical_name TEXT,
            alias TEXT
        )
    """)

    # Table: rules
    c.execute("""
        CREATE TABLE IF NOT EXISTS rules (
            id INTEGER PRIMARY KEY,
            name TEXT,
            condition TEXT,
            sales_engineer TEXT
        )
    """)

    conn.commit()
    conn.close()

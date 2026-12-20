
import sqlite3
from datetime import datetime

DB_NAME = "outreach.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_db():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            subject TEXT,
            email_body TEXT,
            status TEXT DEFAULT 'Pending',
            date_sent TEXT,
            response_received INTEGER DEFAULT 0,
            response_date TEXT,
            follow_up_sent INTEGER DEFAULT 0,
            follow_up_date TEXT
        )
    """)

    # Add new tracking columns to an existing database if missing
    cursor.execute("PRAGMA table_info(companies)")
    existing_columns = [column[1] for column in cursor.fetchall()]

    new_columns = {
        "response_date": "TEXT",
        "follow_up_date": "TEXT"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE companies ADD COLUMN {column} {data_type}"
            )

    conn.commit()
    conn.close()


def add_company(company_name, email):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO companies (company_name, email)
        VALUES (?, ?)
    """, (company_name, email))

    conn.commit()
    conn.close()


def save_email(email, subject, body):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE companies
        SET subject = ?, email_body = ?
        WHERE email = ?
    """, (subject, body, email))

    conn.commit()
    conn.close()


def update_status(email, status):
    conn = connect_db()
    cursor = conn.cursor()

    if status == "Sent":
        cursor.execute("""
            UPDATE companies
            SET status = ?, date_sent = ?
            WHERE email = ?
        """, (status, datetime.now().isoformat(), email))
    else:
        cursor.execute("""
            UPDATE companies
            SET status = ?
            WHERE email = ?
        """, (status, email))

    conn.commit()
    conn.close()


def mark_reply_received(email):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE companies
        SET status = 'Replied',
            response_received = 1,
            response_date = ?
        WHERE email = ?
    """, (datetime.now().isoformat(), email))

    conn.commit()
    conn.close()


def mark_follow_up_sent(email):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE companies
        SET follow_up_sent = 1,
            follow_up_date = ?
        WHERE email = ?
    """, (datetime.now().isoformat(), email))

    conn.commit()
    conn.close()


def get_all_companies():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM companies")
    records = cursor.fetchall()

    conn.close()
    return records

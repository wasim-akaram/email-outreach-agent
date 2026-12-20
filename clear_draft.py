
import sqlite3

DB_NAME = "outreach.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

cursor.execute("""
    UPDATE companies
    SET subject = NULL,
        email_body = NULL
    WHERE subject IS NOT NULL
       OR email_body IS NOT NULL
""")

deleted = cursor.rowcount

conn.commit()
conn.close()

print(f"Cleared {deleted} old email drafts.")
print("Company names, emails, and outreach history preserved.")

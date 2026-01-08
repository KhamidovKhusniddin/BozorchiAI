import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print("Columns:")
    for col in columns:
        print(f"{col[0]}: {col[1]} ({col[2]})")
    
    print("-" * 20)
    cursor.execute("SELECT * FROM users LIMIT 1")
    row = cursor.fetchone()
    if row:
        print(f"Sample row length: {len(row)}")
        print(f"Row data: {row}")
    else:
        print("Table is empty")
    conn.close()
except Exception as e:
    print(f"Error: {e}")

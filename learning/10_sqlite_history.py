import sqlite3
from pathlib import Path

path = Path(__file__).resolve().parent / "learning_history.sqlite3"
with sqlite3.connect(path) as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS readings (id INTEGER PRIMARY KEY, tag TEXT, value REAL)")
    conn.execute("INSERT INTO readings(tag, value) VALUES (?, ?)", ("TT-101", 32.0))
    for row in conn.execute("SELECT id, tag, value FROM readings ORDER BY id"):
        print(row)
# Run again: another row appears because the file persists.

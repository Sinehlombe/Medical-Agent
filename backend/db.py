import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent / "diagnosis.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS state (
        id INTEGER PRIMARY KEY,
        data TEXT NOT NULL
    )''')
    c.execute('SELECT COUNT(*) FROM state WHERE id=1')
    if c.fetchone()[0] == 0:
        default = {"symptoms": [], "confidence": 0.7, "differential": []}
        c.execute('INSERT INTO state (id, data) VALUES (1, ?)', (json.dumps(default),))
    conn.commit()
    conn.close()


def get_state():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT data FROM state WHERE id=1')
    row = c.fetchone()
    conn.close()
    if row and row[0]:
        try:
            return json.loads(row[0])
        except Exception:
            pass
    return {"symptoms": [], "confidence": 0.7, "differential": []}


def save_state(state: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE state SET data=? WHERE id=1', (json.dumps(state),))
    conn.commit()
    conn.close()

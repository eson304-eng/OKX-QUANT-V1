import sqlite3
from pathlib import Path
from .config import settings

def connect():
    Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(settings.database_path)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instrument TEXT NOT NULL,
            side TEXT NOT NULL,
            created_at TEXT NOT NULL,
            entry REAL NOT NULL,
            stop REAL NOT NULL,
            tp1 REAL NOT NULL,
            tp2 REAL NOT NULL,
            risk_usdt REAL NOT NULL,
            status TEXT NOT NULL DEFAULT '待確認',
            reason TEXT NOT NULL,
            UNIQUE(instrument, side, created_at)
        )
        ''')
        con.execute('''
        CREATE TABLE IF NOT EXISTS app_state (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        ''')
        con.commit()

def add_signal(s):
    with connect() as con:
        cur = con.execute('''
        INSERT OR IGNORE INTO signals
        (instrument,side,created_at,entry,stop,tp1,tp2,risk_usdt,status,reason)
        VALUES (?,?,?,?,?,?,?,?,'待確認',?)
        ''', (s["instrument"],s["side"],s["created_at"],s["entry"],s["stop"],
              s["tp1"],s["tp2"],s["risk_usdt"],s["reason"]))
        con.commit()
        return cur.rowcount > 0

def list_signals(limit=100):
    with connect() as con:
        rows = con.execute("SELECT * FROM signals ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

def update_signal(signal_id, status):
    with connect() as con:
        cur = con.execute("UPDATE signals SET status=? WHERE id=? AND status='待確認'", (status, signal_id))
        con.commit()
        return cur.rowcount > 0

"""SQLite connection and table schema (reports, notifications)."""
import sqlite3
import sys
from pathlib import Path

DB_NAME = "temukampus_en.db"


def db_path():
    # When bundled as an .exe, keep the database next to the .exe (not in PyInstaller's temp folder).
    base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    return base / DB_NAME


def connect():
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS reports(
      id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT, item_name TEXT,
      category TEXT, building TEXT, description TEXT, question TEXT,
      answer TEXT, safe_point TEXT, photo TEXT, time TEXT, reporter TEXT,
      status TEXT DEFAULT 'active');
    CREATE TABLE IF NOT EXISTS notifications(
      id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, message TEXT,
      time TEXT, is_read INTEGER DEFAULT 0);
    """)
    return conn

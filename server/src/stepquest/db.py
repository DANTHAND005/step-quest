import os
import sqlite3
from pathlib import Path

from stepquest import auth
from stepquest.crates import migrate_items

SCHEMA = Path(__file__).with_name("schema.sql")


def connect():
    conn = sqlite3.connect(os.environ.get("STEPQUEST_DB", "stepquest.db"), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as conn:
        conn.executescript(SCHEMA.read_text())
        migrate_items(conn)
        demo = os.environ.get("STEPQUEST_DEMO_USER"), os.environ.get("STEPQUEST_DEMO_PASSWORD")
        if all(demo):
            auth.ensure_user(conn, *demo)


def get_db():
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        yield conn
        conn.commit()
    finally:
        conn.close()

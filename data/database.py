"""
SQLite 数据库管理
"""

import sqlite3
import json
from pathlib import Path
from typing import Optional


class Database:
    """SQLite 数据库管理"""

    def __init__(self, db_path: str = ""):
        self.db_path = db_path or str(Path.home() / ".gto_review" / "hands.db")
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS hands (
                hand_id       TEXT PRIMARY KEY,
                timestamp     TEXT NOT NULL,
                table_type    TEXT DEFAULT '9-max',
                hero_position TEXT DEFAULT '',
                stack_depth   TEXT DEFAULT 'standard',
                hole_card_1   TEXT,
                hole_card_2   TEXT,
                community     TEXT,          -- JSON array
                streets       TEXT,          -- JSON object
                pot           REAL DEFAULT 0,
                result        REAL DEFAULT 0,
                note          TEXT DEFAULT '',
                corrected     INTEGER DEFAULT 0,
                error_count   INTEGER DEFAULT 0,
                created_at    TEXT DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
        """)
        self.conn.commit()

    def execute(self, sql: str, params=()):
        return self.conn.execute(sql, params)

    def executemany(self, sql: str, params_seq):
        return self.conn.executemany(sql, params_seq)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

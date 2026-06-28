"""
SQLite 数据库管理 — 占位
"""

import sqlite3
from pathlib import Path


class Database:
    """SQLite 数据库管理"""

    def __init__(self, db_path: str = ""):
        self.db_path = db_path or str(Path.home() / ".gto_review" / "hands.db")
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self._create_tables()

    def _create_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS hands (
                hand_id TEXT PRIMARY KEY,
                timestamp TEXT,
                table_type TEXT,
                hero_position TEXT,
                stack_depth TEXT,
                hole_cards TEXT,
                community TEXT,
                result REAL,
                note TEXT DEFAULT '',
                corrected INTEGER DEFAULT 0
            )
        """)
        self.conn.commit()

    def close(self):
        self.conn.close()

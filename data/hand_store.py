"""
手牌记录存取 — 数据库 CRUD
"""

import json
import logging
from datetime import datetime
from typing import Optional

from data.database import Database
from recognizer.models import HandRecord

logger = logging.getLogger(__name__)


class HandStore:
    """手牌记录的 CRUD 操作"""

    def __init__(self, db: Database):
        self.db = db

    # ── 增 ──────────────────────────────────────────────

    def save(self, hand: HandRecord) -> bool:
        """保存一手牌记录"""
        try:
            self.db.execute("""
                INSERT OR REPLACE INTO hands
                    (hand_id, timestamp, table_type, hero_position, stack_depth,
                     hole_card_1, hole_card_2, community, pot, result,
                     note, corrected, error_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                hand.hand_id,
                hand.timestamp.isoformat(),
                hand.table_type,
                hand.hero_position,
                hand.stack_depth,
                str(hand.hole_cards[0] or ""),
                str(hand.hole_cards[1] or ""),
                json.dumps([str(c) for c in hand.community]),
                hand.pot,
                hand.result,
                hand.note,
                1 if hand.corrected else 0,
                0,
            ))
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"保存牌局失败 {hand.hand_id}: {e}")
            return False

    # ── 查 ──────────────────────────────────────────────

    def get_by_date(self, date_str: str) -> list:
        """查询某日牌局列表

        Args:
            date_str: "2026-06-28" 格式

        Returns:
            list of dict
        """
        rows = self.db.execute(
            "SELECT * FROM hands WHERE timestamp LIKE ? ORDER BY timestamp DESC",
            (f"{date_str}%",)
        ).fetchall()
        return [dict(r) for r in rows]

    def get_by_id(self, hand_id: str) -> Optional[dict]:
        row = self.db.execute(
            "SELECT * FROM hands WHERE hand_id = ?", (hand_id,)
        ).fetchone()
        return dict(row) if row else None

    def get_recent(self, limit: int = 10) -> list:
        rows = self.db.execute(
            "SELECT * FROM hands ORDER BY timestamp DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]

    def get_all_dates(self) -> list:
        """获取有牌局记录的所有日期"""
        rows = self.db.execute(
            "SELECT DISTINCT substr(timestamp, 1, 10) AS d FROM hands ORDER BY d DESC"
        ).fetchall()
        return [r["d"] for r in rows]

    # ── 统计 ────────────────────────────────────────────

    def get_stats(self, days: int = 7) -> dict:
        """统计概览"""
        rows = self.db.execute("""
            SELECT
                COUNT(*)                                AS total_hands,
                SUM(CASE WHEN error_count > 0 THEN 1 ELSE 0 END) AS error_hands,
                COALESCE(SUM(result), 0)                AS total_result
            FROM hands
            WHERE timestamp >= datetime('now', ? || ' days', 'localtime')
        """, (f"-{days}",)).fetchone()

        error_types = self.db.execute("""
            SELECT 'unknown' AS error_type, COUNT(*) AS cnt
            FROM hands WHERE error_count > 0
        """).fetchall()

        total = rows["total_hands"] or 0
        errors = rows["error_hands"] or 0
        return {
            "total_hands": total,
            "error_hands": errors,
            "error_rate": round(errors / total * 100, 1) if total else 0,
            "win_rate": round(rows["total_result"] / total, 2) if total else 0,
            "error_types": [dict(r) for r in error_types],
        }

    # ── 更新 ────────────────────────────────────────────

    def update_note(self, hand_id: str, note: str) -> bool:
        try:
            self.db.execute(
                "UPDATE hands SET note = ? WHERE hand_id = ?", (note, hand_id)
            )
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"更新备注失败: {e}")
            return False

    def mark_corrected(self, hand_id: str) -> bool:
        try:
            self.db.execute(
                "UPDATE hands SET corrected = 1 WHERE hand_id = ?", (hand_id,)
            )
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"标记修正失败: {e}")
            return False

    def update_hand(self, hand_id: str, **kwargs) -> bool:
        cols = ", ".join(f"{k} = ?" for k in kwargs)
        vals = list(kwargs.values()) + [hand_id]
        try:
            self.db.execute(f"UPDATE hands SET {cols} WHERE hand_id = ?", vals)
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"更新牌局失败: {e}")
            return False

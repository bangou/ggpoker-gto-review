"""
手牌记录存取 — 占位
"""

from data.database import Database


class HandStore:
    """手牌记录的 CRUD 操作"""

    def __init__(self, db: Database):
        self.db = db

    def save(self, hand) -> bool:
        """保存一手牌记录 — 暂为占位"""
        return True

    def get_by_date(self, date_str: str) -> list:
        """查询某日牌局列表 — 暂为占位"""
        return []

    def get_by_id(self, hand_id: str):
        """查询单手牌 — 暂为占位"""
        return None

    def get_stats(self, days: int = 7) -> dict:
        """统计概览 — 暂为占位"""
        return {}

"""
手牌/公共牌/动作识别 — 占位
"""


class HandReader:
    """识别手牌、公共牌、动作"""

    def read_hole_cards(self, image) -> tuple:
        """识别底牌 — 暂为占位"""
        return None, None

    def read_community(self, image) -> list:
        """识别公共牌 — 暂为占位"""
        return []

    def read_actions(self, image) -> list:
        """识别动作序列 — 暂为占位"""
        return []

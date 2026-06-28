"""
策略建议引擎 — 分析入口
"""

import logging
from typing import List

from recognizer.models import HandRecord
from strategy.models import Suggestion
from strategy.preflop import analyze_preflop
from strategy.postflop import analyze_postflop

logger = logging.getLogger(__name__)


class StrategyEngine:
    """策略建议引擎

    对整手牌逐街分析，产出策略建议列表。

    用法：
        engine = StrategyEngine()
        suggestions = engine.analyze(hand_record)
    """

    def analyze(self, hand: HandRecord) -> List[Suggestion]:
        """分析一手牌，返回所有建议

        Args:
            hand: 完整的 HandRecord

        Returns:
            suggestion 列表（空表示没有发现错误）
        """
        suggestions = []

        # 翻前分析
        try:
            pf = analyze_preflop(hand)
            suggestions.extend(pf)
        except Exception as e:
            logger.error(f"翻前分析异常: {e}", exc_info=True)

        # 翻后分析（仅在有翻牌时执行）
        try:
            community_count = len([c for c in hand.community if c])
            if community_count >= 3:
                pf = analyze_postflop(hand)
                suggestions.extend(pf)
        except Exception as e:
            logger.error(f"翻后分析异常: {e}", exc_info=True)

        # 按 street 排序
        street_order = {"preflop": 0, "flop": 1, "turn": 2, "river": 3}
        suggestions.sort(key=lambda s: (street_order.get(s.street, 99), s.action_index))

        return suggestions

    def analyze_and_count_errors(self, hand: HandRecord) -> tuple:
        """分析并返回 (suggestions, error_count)"""
        suggestions = self.analyze(hand)
        return suggestions, len(suggestions)

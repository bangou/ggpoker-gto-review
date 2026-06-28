"""
策略引擎 — 数据模型
"""

from dataclasses import dataclass, field
from enum import Enum


class ErrorType(Enum):
    """错误类型 — 对应统计页的错误分类"""
    CALLING_TOO_LOOSE = "翻前跟注太松"
    THREEBET_NOT_ENOUGH = "3bet 不够"
    CBET_NOT_ENOUGH = "翻后持续下注不够"
    BAD_POSITION_PLAY = "位置不好时入池过多"
    FOLDING_TOO_MUCH = "弃牌过多"
    MISSED_VALUE = "丢失价值"
    OVERPLAYING = "过度游戏"
    RAISE_TOO_SMALL = "加注尺度偏小"
    RAISE_TOO_LARGE = "加注尺度偏大"


@dataclass
class Suggestion:
    """单个策略建议"""

    street: str               # "preflop" / "flop" / "turn" / "river"
    action_index: int         # 在 streets[street] 中的序号
    problem: str              # ❌ 问题：哪里错了
    recommended: str          # ✅ 推荐：应该怎么做
    reason: str               # 💡 原因：为什么
    error_type: ErrorType     # 归类到统计

    def to_error_msg(self) -> str:
        """格式化为回放页可用的多行文本"""
        return (
            f"❌ {self.problem}\n"
            f"✅ 推荐动作：{self.recommended}\n"
            f"💡 {self.reason}"
        )

    def error_lines(self) -> list:
        """拆分为单行列表，供 UI 直接使用"""
        return [
            f"❌ {self.problem}",
            f"✅ 推荐动作：{self.recommended}",
            f"💡 {self.reason}",
        ]

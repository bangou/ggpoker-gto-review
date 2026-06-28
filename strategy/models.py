"""
策略引擎 — 数据模型
"""

from dataclasses import dataclass, field
from enum import Enum


class Confidence(Enum):
    """建议可信度 — 帮助用户判断这条建议的可靠程度"""
    HIGH = "high"        # 翻前范围表精确匹配，可信度高
    MEDIUM = "medium"    # 翻后常见场景规则，有一定参考价值
    LOW = "low"          # 超出覆盖范围，仅供参考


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
    UNCOVERED_SCENE = "未覆盖场景"  # 专门给 confidence: low 使用


@dataclass
class Suggestion:
    """单个策略建议"""

    street: str               # "preflop" / "flop" / "turn" / "river"
    action_index: int         # 在 streets[street] 中的序号
    problem: str              # ❌ 问题：哪里错了
    recommended: str          # ✅ 推荐：应该怎么做
    reason: str               # 💡 原因：为什么
    error_type: ErrorType     # 归类到统计
    confidence: Confidence = Confidence.HIGH  # 建议可信度

    def to_error_msg(self) -> str:
        """格式化为回放页可用的多行文本"""
        conf_str = self._confidence_tag()
        return (
            f"❌ {self.problem}\n"
            f"✅ 推荐动作：{self.recommended}\n"
            f"💡 {self.reason}\n"
            f"{conf_str}"
        )

    def error_lines(self) -> list:
        """拆分为单行列表，供 UI 直接使用"""
        return [
            f"❌ {self.problem}",
            f"✅ 推荐动作：{self.recommended}",
            f"💡 {self.reason}",
            self._confidence_tag(),
        ]

    def _confidence_tag(self) -> str:
        mapping = {
            Confidence.HIGH: "🟢 可信度高（精确范围匹配）",
            Confidence.MEDIUM: "🟡 仅供参考（规则判断）",
            Confidence.LOW: "⚪ 此场景暂无建议，请自行判断",
        }
        return mapping.get(self.confidence, "")

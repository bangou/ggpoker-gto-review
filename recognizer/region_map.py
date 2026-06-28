"""
GGPoker 窗口各区域坐标定义

所有坐标以窗口客户区左上角为原点 (0, 0)，单位 px。
分辨率假设为 1920×1080 下的 GGPoker 窗口（约 1280×960 内容区）。

实际值需要在 GGPoker 上截图标定，这里给出占位参考值。
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class Region:
    x: int
    y: int
    w: int
    h: int

    def to_tuple(self) -> Tuple[int, int, int, int]:
        return (self.x, self.y, self.w, self.h)


# ── Hero 底牌区域（9人桌，Hero 在底部） ────────────────
# 两张底牌通常居底部中央，左右排列
HERO_CARD_LEFT = Region(540, 800, 60, 85)    # 左侧底牌
HERO_CARD_RIGHT = Region(620, 800, 60, 85)   # 右侧底牌

# ── 公共牌区域（桌面中央） ─────────────────────────────
COMMUNITY_CARDS = [
    Region(400, 395, 55, 75),   # 翻牌 1
    Region(465, 395, 55, 75),   # 翻牌 2
    Region(530, 395, 55, 75),   # 翻牌 3
    Region(595, 395, 55, 75),   # 转牌
    Region(660, 395, 55, 75),   # 河牌
]

# ── 底池信息 ──────────────────────────────────────────
POT_REGION = Region(560, 475, 160, 30)

# ── 玩家动作区域 ──────────────────────────────────────
# 每个玩家座位位置附近显示其动作
HERO_ACTION = Region(540, 890, 200, 30)

# ── 筹码信息 ──────────────────────────────────────────
HERO_STACK = Region(600, 750, 100, 25)

# ── 手牌编号/桌名 ─────────────────────────────────────
TABLE_INFO = Region(400, 20, 480, 25)

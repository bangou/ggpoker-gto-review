"""
GGPoker 窗口各区域坐标定义（百分比坐标）

所有坐标以窗口客户区 **宽高百分比** 表述，原点 (0%, 0%) 为左上角。
运行时通过 `compute_absolute()` 转换为实际像素坐标。

这样对于不同分辨率和窗口尺寸，只需一次定义，无需逐像素标定。
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class Region:
    """百分比坐标区域

    x, y: 距离左上角的百分比 (0.0 ~ 1.0)
    w, h: 宽度和高度百分比 (0.0 ~ 1.0)
    """
    x: float
    y: float
    w: float
    h: float

    def to_tuple(self) -> Tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)

    def compute_absolute(self, img_width: int, img_height: int) -> "AbsoluteRegion":
        """根据实际图像尺寸计算像素坐标"""
        return AbsoluteRegion(
            x=int(self.x * img_width),
            y=int(self.y * img_height),
            w=int(self.w * img_width),
            h=int(self.h * img_height),
        )


@dataclass
class AbsoluteRegion:
    """像素坐标区域（运行时计算）"""
    x: int
    y: int
    w: int
    h: int

    def clamp(self, max_w: int, max_h: int) -> "AbsoluteRegion":
        x1 = max(0, self.x)
        y1 = max(0, self.y)
        x2 = min(max_w, self.x + self.w)
        y2 = min(max_h, self.y + self.h)
        return AbsoluteRegion(x1, y1, x2 - x1, y2 - y1)


# ── 坐标定义（百分比） ─────────────────────────────────
#
# 以下百分比以 GGPoker 窗口客户区为基准：
#   - 底牌：Hero 在底部，两张居中央偏下
#   - 公共牌：桌面中央偏上水平排列
#   - 底池 / 动作 / 筹码：对应文字区域
#
# 默认近似值基于 1280×960 内容区推算，后续可通过
# tools/calibrate.py 截图验证后微调。

# Hero 底牌（9人桌，Hero 在底部中央）
HERO_CARD_LEFT  = Region(0.42, 0.83, 0.045, 0.09)   # 左侧底牌
HERO_CARD_RIGHT = Region(0.48, 0.83, 0.045, 0.09)   # 右侧底牌

# 公共牌（桌面中央偏上，5 张水平排列）
COMMUNITY_CARDS = [
    Region(0.31, 0.41, 0.042, 0.078),   # 翻牌 1
    Region(0.36, 0.41, 0.042, 0.078),   # 翻牌 2
    Region(0.41, 0.41, 0.042, 0.078),   # 翻牌 3
    Region(0.46, 0.41, 0.042, 0.078),   # 转牌
    Region(0.51, 0.41, 0.042, 0.078),   # 河牌
]

# 底池金额文字
POT_REGION = Region(0.44, 0.49, 0.12, 0.03)

# Hero 当前动作文字（底牌上方，显示 raise/call/fold 等）
HERO_ACTION = Region(0.42, 0.93, 0.15, 0.03)

# Hero 筹码量
HERO_STACK = Region(0.47, 0.78, 0.08, 0.025)

# 手牌编号 / 桌名（左上角信息文字）
TABLE_INFO = Region(0.31, 0.02, 0.38, 0.025)

"""
GGPoker 窗口区域标定工具

用法：
    1. 打开 GGPoker，坐到一张牌桌上（等发牌）
    2. 运行：python tools/calibrate.py
    3. 检查每个识别区域是否正确框住目标
    4. 按需调整 region_map.py 中的坐标

参数：
    --show-all    显示所有识别区域（默认）
    --dry-run     只显示窗口位置，不画框
"""

import sys
import argparse
from pathlib import Path

import cv2
import numpy as np

# 确保可以引入项目模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recognizer.window_manager import WindowManager
from recognizer.region_map import (
    HERO_CARD_LEFT, HERO_CARD_RIGHT,
    COMMUNITY_CARDS,
    POT_REGION, HERO_ACTION, HERO_STACK,
    Region,
)


REGIONS = {
    "底牌左": HERO_CARD_LEFT,
    "底牌右": HERO_CARD_RIGHT,
    "底池": POT_REGION,
    "Hero 动作": HERO_ACTION,
    "Hero 筹码": HERO_STACK,
}

# 为每个区域分配颜色
COLORS = [
    (0, 255, 0),    # 绿
    (255, 0, 0),    # 蓝
    (0, 255, 255),  # 黄
    (255, 0, 255),  # 紫
    (0, 165, 255),  # 橙
    (255, 255, 0),  # 青
]


def draw_regions(img: np.ndarray, show_all: bool = True):
    """在图像上绘制所有识别区域"""
    overlay = img.copy()

    for idx, (name, region) in enumerate(REGIONS.items()):
        color = COLORS[idx % len(COLORS)]
        x1, y1 = region.x, region.y
        x2, y2 = region.x + region.w, region.y + region.h
        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 2)
        cv2.putText(overlay, name, (x1, y1 - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    # 公共牌 5 张
    for idx, region in enumerate(COMMUNITY_CARDS):
        color = COLORS[5]
        x1, y1 = region.x, region.y
        x2, y2 = region.x + region.w, region.y + region.h
        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 2)
        cv2.putText(overlay, f"公共{idx+1}", (x1, y1 - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    return overlay


def dry_run():
    """只打印窗口信息和坐标"""
    wm = WindowManager()
    if not wm.find_window():
        print("未找到 GGPoker 窗口，请先打开游戏")
        return False

    print(f"GGPoker 窗口: {wm.title}")
    rect = wm.get_window_rect()
    print(f"窗口位置: x={rect.x()} y={rect.y()} w={rect.width()} h={rect.height()}")
    print(f"\n当前识别区域坐标（相对窗口）:")
    for name, region in REGIONS.items():
        print(f"  {name}: ({region.x}, {region.y}) {region.w}x{region.h}")
    print("\n公共牌:")
    for i, r in enumerate(COMMUNITY_CARDS):
        print(f"  位置 {i+1}: ({r.x}, {r.y}) {r.w}x{r.h}")
    return True


def interactive_calibrate():
    """实时显示识别区域框"""
    wm = WindowManager()
    if not wm.find_window():
        print("未找到 GGPoker 窗口，请先打开游戏")
        return

    print(f"已连接: {wm.title}")
    print("按 ESC 或 q 退出")
    print("按 s 保存当前截图到 assets/calibration/")

    save_dir = Path(__file__).resolve().parent.parent / "assets" / "calibration"
    save_dir.mkdir(parents=True, exist_ok=True)
    snapshot_count = 0

    while True:
        png = wm.capture_client_area()
        if not png:
            continue

        np_arr = np.frombuffer(png, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            continue

        annotated = draw_regions(img)
        cv2.imshow("GGPoker Calibration (ESC to exit)", annotated)

        key = cv2.waitKey(500) & 0xFF
        if key == 27 or key == ord('q'):
            break
        if key == ord('s'):
            path = save_dir / f"calibrate_{snapshot_count:03d}.png"
            cv2.imwrite(str(path), annotated)
            print(f"已保存: {path}")
            snapshot_count += 1

    cv2.destroyAllWindows()
    print("标定结束")


def main():
    parser = argparse.ArgumentParser(description="GGPoker 窗口区域标定工具")
    parser.add_argument("--dry-run", action="store_true", help="只打印坐标，不显示界面")
    args = parser.parse_args()

    if args.dry_run:
        dry_run()
    else:
        interactive_calibrate()


if __name__ == "__main__":
    main()

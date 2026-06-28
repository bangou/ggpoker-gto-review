"""
牌面识别 — 从截图区域中识别扑克牌点数和花色

采用多策略：
  1. OCR（pytesseract）— 识别牌面文字区域
  2. 模板匹配（OpenCV）— 备选，需预先准备模板库
"""

import logging
from typing import List, Optional, Tuple
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from recognizer.region_map import Region

logger = logging.getLogger(__name__)

# 牌面 rank 标准排序
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
# 花色符号（Unicode）
SUITS = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
SUIT_UNICODE = {"♠": "s", "♥": "h", "♦": "d", "♣": "c"}


class CardIdentifier:
    """识别单张扑克牌的 rank 和 suit"""

    def __init__(self, tesseract_cmd: str = ""):
        self._tesseract_configured = False
        if tesseract_cmd:
            import pytesseract
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            self._tesseract_configured = True

    # ── 对外接口 ────────────────────────────────────────

    def identify_card(self, card_image: np.ndarray) -> Optional[Tuple[str, str]]:
        """识别单张牌

        Args:
            card_image: 裁剪后的单张牌图像 (BGR)

        Returns:
            (rank, suit_symbol) 如 ("A", "♠"), 失败返回 None
        """
        # 策略 1: OCR
        if self._tesseract_configured:
            result = self._ocr_card(card_image)
            if result:
                return result

        # 策略 2: 模板匹配（需预先准备模板）
        result = self._template_match(card_image)
        if result:
            return result

        logger.debug("牌面识别失败")
        return None

    def identify_community(self, images: List[np.ndarray]) -> List[Tuple[str, str]]:
        """识别公共牌序列，最多 5 张"""
        results = []
        for img in images:
            card = self.identify_card(img)
            if card:
                results.append(card)
        return results

    def identify_hole_cards(self, left: np.ndarray, right: np.ndarray) -> Tuple[Optional[Tuple[str, str]], Optional[Tuple[str, str]]]:
        """识别底牌两张"""
        return (
            self.identify_card(left),
            self.identify_card(right),
        )

    # ── OCR 策略 ─────────────────────────────────────────

    def _ocr_card(self, img: np.ndarray) -> Optional[Tuple[str, str]]:
        """通过 OCR 识别牌面文字"""
        try:
            import pytesseract
        except ImportError:
            return None

        # 预处理：放大 + 灰度 + 二值化
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # 放大 2x 提升 OCR 准确率
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        # 自适应二值化
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 15, 8
        )

        custom_config = r"--oem 3 --psm 7 -c tessedit_char_whitelist=23456789AJQK10shdc"
        text = pytesseract.image_to_string(binary, config=custom_config).strip()

        return self._parse_ocr_text(text)

    @staticmethod
    def _parse_ocr_text(text: str) -> Optional[Tuple[str, str]]:
        """解析 OCR 结果，提取 rank 和 suit"""
        if not text:
            return None

        # 清理
        text = text.replace(" ", "").replace("\n", "").upper()
        if len(text) < 2:
            return None

        # 分离 rank 和 suit
        # rank 可能为 "10"（2 字符）或 "A"/"K"/"Q"/"J"/"2"-"9"（1 字符）
        if text.startswith("10"):
            rank, suit_char = "10", text[2:3]
        else:
            rank, suit_char = text[0], text[1:2]

        if rank not in RANKS:
            return None

        suit_char = suit_char.lower()
        if suit_char in SUITS:
            return (rank, SUITS[suit_char])

        return None

    # ── 模板匹配策略 ─────────────────────────────────────

    def _template_match(self, img: np.ndarray) -> Optional[Tuple[str, str]]:
        """用 OpenCV 模板匹配识别 — 需要预先准备卡牌模板目录

        模板目录结构:
            assets/templates/
                Ah.png, Ad.png, Ac.png, As.png  ... 每张牌一张小图
        """
        return None  # 占位，待后续实现

    # ── 工具 ─────────────────────────────────────────────

    @staticmethod
    def card_to_str(rank: str, suit: str) -> str:
        return f"{rank}{suit}"

    @staticmethod
    def normalize_card_text(text: str) -> Optional[str]:
        """将各种格式标准化为 'A♠' 形式"""
        text = text.strip().upper()
        if len(text) < 2:
            return None
        if text.startswith("10"):
            rank = "10"
            suit_c = text[2:3]
        else:
            rank = text[0]
            suit_c = text[1:2]

        suit = SUITS.get(suit_c.lower())
        if rank in RANKS and suit:
            return f"{rank}{suit}"
        return None

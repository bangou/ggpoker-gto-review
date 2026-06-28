"""
手牌/公共牌/动作识别 — 从 GGPoker 截图中抓取牌局信息
"""

import logging
from typing import List, Optional, Tuple
from io import BytesIO

import cv2
import numpy as np
from PIL import Image

from recognizer.region_map import Region, HERO_CARD_LEFT, HERO_CARD_RIGHT, COMMUNITY_CARDS, HERO_ACTION, POT_REGION, HERO_STACK
from recognizer.card_identifier import CardIdentifier
from recognizer.models import Action, ActionType, Street, StreetActions

logger = logging.getLogger(__name__)


class HandReader:
    """从 GGPoker 窗口截图中识别底牌、公共牌、动作"""

    def __init__(self, tesseract_cmd: str = ""):
        self.card_id = CardIdentifier(tesseract_cmd=tesseract_cmd)

    # ── 主入口 ──────────────────────────────────────────

    def read_from_bytes(self, png_bytes: bytes) -> dict:
        """从窗口截图字节流中读取全部牌局信息

        Args:
            png_bytes: 窗口截图的 PNG 字节流

        Returns:
            dict: {hole_cards, community, pot, hero_action, hero_stack}
        """
        # bytes → OpenCV image (BGR)
        np_arr = np.frombuffer(png_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("无法解码截图")

        return self._read_all(img)

    def read_from_image(self, img: np.ndarray) -> dict:
        """从 OpenCV 图像中读取牌局信息"""
        return self._read_all(img)

    # ── 内部识别逻辑 ────────────────────────────────────

    def _read_all(self, img: np.ndarray) -> dict:
        return {
            "hole_cards": self.read_hole_cards(img),
            "community": self.read_community(img),
            "pot": self.read_pot(img),
            "hero_action": self.read_hero_action(img),
            "hero_stack": self.read_hero_stack(img),
        }

    def read_hole_cards(self, img: np.ndarray) -> Tuple[Optional[str], Optional[str]]:
        """识别底牌两张"""
        left_img = self._crop(img, HERO_CARD_LEFT)
        right_img = self._crop(img, HERO_CARD_RIGHT)
        cards = self.card_id.identify_hole_cards(left_img, right_img)
        # 转换为 "A♠" 格式字符串
        return (
            self._card_str(cards[0]),
            self._card_str(cards[1]),
        )

    def read_community(self, img: np.ndarray) -> List[str]:
        """识别公共牌（0-5 张）"""
        images = [self._crop(img, r) for r in COMMUNITY_CARDS]
        cards = self.card_id.identify_community(images)
        return [self._card_str(c) for c in cards]

    def read_pot(self, img: np.ndarray) -> str:
        """识别底池文字"""
        region = self._crop(img, POT_REGION)
        text = self._ocr_region(region)
        return text.strip() if text else ""

    def read_hero_action(self, img: np.ndarray) -> Optional[str]:
        """识别 Hero 当前动作文字"""
        region = self._crop(img, HERO_ACTION)
        text = self._ocr_region(region)
        return text.strip() if text else None

    def read_hero_stack(self, img: np.ndarray) -> Optional[str]:
        """识别 Hero 筹码量"""
        region = self._crop(img, HERO_STACK)
        text = self._ocr_region(region)
        return text.strip() if text else None

    # ── 工具方法 ────────────────────────────────────────

    @staticmethod
    def _crop(img: np.ndarray, region: Region) -> np.ndarray:
        """从图像中裁剪指定区域"""
        h, w = img.shape[:2]
        x1 = max(0, region.x)
        y1 = max(0, region.y)
        x2 = min(w, region.x + region.w)
        y2 = min(h, region.y + region.h)
        return img[y1:y2, x1:x2]

    @staticmethod
    def _ocr_region(img: np.ndarray) -> str:
        """对区域做 OCR"""
        try:
            import pytesseract
        except ImportError:
            return ""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        custom_config = r"--oem 3 --psm 6"
        return pytesseract.image_to_string(binary, config=custom_config)

    @staticmethod
    def _card_str(card: Optional[Tuple[str, str]]) -> Optional[str]:
        if card:
            rank, suit = card
            return f"{rank}{suit}"
        return None

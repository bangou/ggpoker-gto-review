"""
窗口连接管理 — 定位 GGPoker 窗口并截图
"""

import logging
from typing import Optional

import pygetwindow as gw
from PySide6.QtCore import QRect

logger = logging.getLogger(__name__)

# GGPoker 窗口标题关键词（可能随版本变化，可扩展）
GGPOKER_KEYWORDS = ["GGPoker", "GG Poker", "GGpoker"]


class WindowManager:
    """GGPoker 窗口扫描与连接管理"""

    def __init__(self):
        self.hwnd = None
        self.title = ""
        self._window = None
        self._region: Optional[QRect] = None

    # ── 窗口扫描 ──────────────────────────────────────────

    def find_window(self) -> bool:
        """扫描系统中所有窗口，找到 GGPoker 窗口

        Returns:
            True 表示已找到并锁定窗口
        """
        all_wins = gw.getWindowsWithTitle("")
        logger.debug(f"扫描到 {len(all_wins)} 个顶层窗口")

        for win in all_wins:
            if not win.title:
                continue
            for kw in GGPOKER_KEYWORDS:
                if kw.lower() in win.title.lower():
                    self._window = win
                    self.title = win.title
                    self.hwnd = win._hWnd
                    self._update_region()
                    logger.info(f"已识别 GGPoker 窗口: {self.title}")
                    return True

        logger.info("未找到 GGPoker 窗口")
        return False

    def find_window_by_title(self, title_contains: str) -> bool:
        """按标题关键词查找（扩展用）"""
        for kw in [title_contains]:
            wins = gw.getWindowsWithTitle(kw)
            if wins:
                self._window = wins[0]
                self.title = wins[0].title
                self.hwnd = wins[0]._hWnd
                self._update_region()
                return True
        return False

    # ── 窗口状态 ──────────────────────────────────────────

    @property
    def is_connected(self) -> bool:
        return self._window is not None

    def is_window_active(self) -> bool:
        """检查窗口是否仍然存在且未最小化"""
        if not self._window:
            return False
        try:
            return self._window.visible and not self._window.isMinimized
        except Exception:
            return False

    def bring_to_front(self):
        """将窗口提到前台"""
        if self._window:
            try:
                self._window.activate()
            except Exception as e:
                logger.warning(f"激活窗口失败: {e}")

    # ── 截图 ──────────────────────────────────────────────

    def capture_client_area(self) -> Optional[bytes]:
        """截取 GGPoker 窗口客户区截图

        Returns:
            PNG 格式的字节流，失败返回 None
        """
        if not self._window or not self._region:
            return None

        try:
            import mss
            with mss.mss() as sct:
                monitor = {
                    "left": self._region.x(),
                    "top": self._region.y(),
                    "width": self._region.width(),
                    "height": self._region.height(),
                }
                sct_img = sct.grab(monitor)
                return mss.tools.to_png(sct_img.rgb, sct_img.size)
        except ImportError:
            # fallback: 用 pyautogui
            import pyautogui
            img = pyautogui.screenshot(
                region=(
                    self._region.x(),
                    self._region.y(),
                    self._region.width(),
                    self._region.height(),
                )
            )
            from io import BytesIO
            buf = BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()

    def get_window_rect(self) -> Optional[QRect]:
        """获取窗口矩形"""
        return self._region

    # ── 内部 ──────────────────────────────────────────────

    def _update_region(self):
        """从 pygetwindow 的 Win32Window 读取位置和尺寸"""
        if not self._window:
            self._region = None
            return
        try:
            # pygetwindow 的 Win32Window 属性
            self._region = QRect(
                self._window.left,
                self._window.top,
                self._window.width,
                self._window.height,
            )
        except Exception as e:
            logger.error(f"读取窗口区域失败: {e}")
            self._region = None

    def refresh(self) -> bool:
        """刷新窗口状态（处理窗口移动/缩放后重新读取位置）"""
        if not self._window:
            return False
        try:
            self._update_region()
            return True
        except Exception:
            return False

    def __repr__(self):
        return f"<WindowManager connected={self.is_connected} title={self.title!r}>"

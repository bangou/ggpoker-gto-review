"""
识别循环调度器 — 周期性扫描 GGPoker 窗口并识别牌局
"""

import logging
import time
import threading
from typing import Callable, Optional
from datetime import datetime

from recognizer.window_manager import WindowManager
from recognizer.hand_reader import HandReader
from recognizer.models import HandRecord, Street

logger = logging.getLogger(__name__)


class SessionEngine:
    """识别会话调度器

    工作流程:
        启动 → 周期性截图 → 识别牌局 → 检测状态变化 → 触发回调
    """

    def __init__(self, window_mgr: WindowManager, hand_reader: HandReader):
        self.window_mgr = window_mgr
        self.hand_reader = hand_reader
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._interval = 1.0  # 识别间隔（秒）
        self._current_hand_id = None

        # 回调
        self.on_hand_start: Optional[Callable] = None   # 新牌局开始
        self.on_hand_end: Optional[Callable] = None     # 牌局结束
        self.on_hand_update: Optional[Callable] = None  # 牌局状态更新
        self.on_error: Optional[Callable[[str], None]] = None

    # ── 启停控制 ────────────────────────────────────────

    def start(self):
        """启动识别循环（非阻塞）"""
        if self._running:
            logger.warning("识别循环已在运行")
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        logger.info("识别循环已启动")

    def stop(self):
        """停止识别循环"""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3)
        logger.info("识别循环已停止")

    @property
    def is_running(self) -> bool:
        return self._running

    # ── 循环逻辑 ────────────────────────────────────────

    def _loop(self):
        """主循环：截图 → 识别 → 状态判断"""
        idle_count = 0
        prev_state = self._get_empty_state()

        while self._running:
            try:
                # 检查窗口
                if not self.window_mgr.is_connected:
                    self.window_mgr.find_window()
                    if not self.window_mgr.is_connected:
                        time.sleep(self._interval * 2)
                        continue

                if not self.window_mgr.is_window_active():
                    idle_count += 1
                    if idle_count > 30:  # ~30s 无窗口则重新扫描
                        self.window_mgr.find_window()
                        idle_count = 0
                    time.sleep(self._interval)
                    continue
                idle_count = 0

                # 截图 + 识别
                png = self.window_mgr.capture_client_area()
                if not png:
                    time.sleep(self._interval)
                    continue

                result = self.hand_reader.read_from_bytes(png)

                # 状态判断
                self._process_state(result, prev_state)

                prev_state = result

            except Exception as e:
                logger.error(f"识别循环异常: {e}", exc_info=True)
                if self.on_error:
                    self.on_error(str(e))

            time.sleep(self._interval)

    # ── 简单状态机 ──────────────────────────────────────

    def _process_state(self, current: dict, prev: dict):
        """根据识别结果变化判断牌局生命周期"""
        hole = current.get("hole_cards", (None, None))
        community = current.get("community", [])
        has_hole = hole[0] is not None or hole[1] is not None
        prev_hole = prev.get("hole_cards", (None, None))
        prev_has_hole = prev_hole[0] is not None or prev_hole[1] is not None

        # 新牌局开始：之前无底牌 → 现在有底牌
        if has_hole and not prev_has_hole:
            self._on_new_hand(current)

        # 牌局更新：底牌或公共牌变化
        elif has_hole and prev_has_hole and current != prev:
            self._on_update(current)

        # 牌局结束：之前有底牌 → 现在无底牌
        elif prev_has_hole and not has_hole:
            self._on_hand_done(prev)

    def _on_new_hand(self, state: dict):
        hand_id = f"H{datetime.now().strftime('%H%M%S')}"
        self._current_hand_id = hand_id
        logger.info(f"新牌局: {hand_id} | 底牌: {state.get('hole_cards')}")
        if self.on_hand_start:
            self.on_hand_start(hand_id, state)

    def _on_update(self, state: dict):
        if self._current_hand_id and self.on_hand_update:
            self.on_hand_update(self._current_hand_id, state)

    def _on_hand_done(self, last_state: dict):
        hand_id = self._current_hand_id
        self._current_hand_id = None
        logger.info(f"牌局结束: {hand_id}")
        if hand_id and self.on_hand_end:
            self.on_hand_end(hand_id, last_state)

    @staticmethod
    def _get_empty_state() -> dict:
        return {"hole_cards": (None, None), "community": [], "pot": ""}

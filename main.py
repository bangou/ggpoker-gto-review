"""
GGPoker GTO 复盘分析软件 — 启动入口

用法：
    python main.py
"""

import sys
import logging

from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
from data.database import Database
from data.hand_store import HandStore
from recognizer.window_manager import WindowManager
from recognizer.hand_reader import HandReader
from recognizer.session_engine import SessionEngine
from recognizer.models import HandRecord
from strategy.engine import StrategyEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class Application:
    """应用主控制器 — 串联 UI、识别、数据、策略层"""

    def __init__(self):
        # 数据层
        self.db = Database()
        self.store = HandStore(self.db)

        # 识别层
        self.window_mgr = WindowManager()
        self.hand_reader = HandReader()
        self.engine = SessionEngine(self.window_mgr, self.hand_reader)

        # 策略层
        self.strategy = StrategyEngine()

        # UI 层
        self.window = MainWindow()
        self._connect_signals()

        # 启动后自动扫描窗口
        self._auto_connect()

    def _connect_signals(self):
        """绑定各页面信号到应用层动作"""
        lp = self.window.launchpad

        lp.navigate_to_list.connect(self._open_hand_list)
        lp.navigate_to_stats.connect(self._open_statistics)
        lp.navigate_to_replay.connect(self._open_replay)
        lp.request_start_record.connect(self._start_recording)
        lp.request_stop_record.connect(self._stop_recording)
        lp.request_reconnect.connect(self._reconnect)

        # 识别引擎回调
        self.engine.on_hand_start = self._on_hand_start
        self.engine.on_hand_end = self._on_hand_end
        self.engine.on_error = self._on_recognition_error

    def _auto_connect(self):
        """启动时自动扫描 GGPoker"""
        if self.window_mgr.find_window():
            self.window.set_connected(True, self.window_mgr.title)
        else:
            self.window.set_connected(False)

    def _reconnect(self):
        self.window_mgr.find_window()
        if self.window_mgr.is_connected:
            self.window.set_connected(True, self.window_mgr.title)
        else:
            self.window.set_connected(False)

    def _start_recording(self):
        self.engine.start()
        logger.info("开始记录")

    def _stop_recording(self):
        self.engine.stop()
        logger.info("停止记录")

    def _open_hand_list(self):
        hands = self.store.get_recent(50)
        self.window.show_hand_list(hands)

    def _open_statistics(self):
        stats = self.store.get_stats(days=7)
        self.window.show_statistics(stats)

    def _open_replay(self, hand_id: str):
        """打开回放页并加载数据"""
        row = self.store.get_by_id(hand_id)
        if row:
            # 从 DB row 重建 HandRecord（简化版本）
            from datetime import datetime
            import json
            from recognizer.models import Street, StreetActions, Action, ActionType
            from data.hand_store import _streets_from_json

            hand = HandRecord(
                hand_id=row.get("hand_id", hand_id),
                timestamp=datetime.fromisoformat(row["timestamp"]) if row.get("timestamp") else datetime.now(),
                table_type=row.get("table_type", "9-max"),
                hero_position=row.get("hero_position", ""),
                stack_depth=row.get("stack_depth", "standard"),
                hole_cards=(row.get("hole_card_1") or None, row.get("hole_card_2") or None),
                community=json.loads(row["community"]) if row.get("community") else [],
                pot=row.get("pot", 0.0),
                result=row.get("result", 0.0),
                error_count=row.get("error_count", 0),
                note=row.get("note", ""),
                corrected=bool(row.get("corrected", 0)),
                streets=_streets_from_json(row.get("streets", "")),
            )
            self.window.replay_page.load_hand(hand)
        self.window.show_replay(hand_id)

    def _on_hand_start(self, hand_id: str, state: dict):
        cards = state.get("hole_cards", (None, None))
        label = f"{hand_id}  {cards[0] or '?'} {cards[1] or '?'}"
        self.window.add_recent_hand(label)
        lp = self.window.launchpad
        lp.update_hand_count(lp._hand_count + 1)

    def _on_hand_end(self, hand_id: str, last_state: dict):
        """牌局结束时执行策略分析并保存"""
        try:
            # 构建 HandRecord
            from datetime import datetime
            from recognizer.models import Street, Action, ActionType, StreetActions

            cards = last_state.get("hole_cards", (None, None))
            community = last_state.get("community", [])

            hand = HandRecord(
                hand_id=hand_id,
                timestamp=datetime.now(),
                hole_cards=(cards[0] or None, cards[1] or None),
                community=community,
                pot=float(last_state.get("pot", "0").replace("BB", "").strip() or 0),
            )

            # 策略分析
            suggestions = self.strategy.analyze(hand)
            hand.suggestions = suggestions
            hand.error_count = len(suggestions)

            # 保存到数据库
            self.store.save(hand)
            logger.info(f"牌局 {hand_id}: 分析完成，{len(suggestions)} 条建议")

        except Exception as e:
            logger.error(f"保存/分析牌局失败 {hand_id}: {e}", exc_info=True)

    def _on_recognition_error(self, msg: str):
        logger.warning(f"识别异常: {msg}")

    def show(self):
        self.window.show()

    def shutdown(self):
        self.engine.stop()
        self.db.close()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("GTO 复盘分析")
    app.setOrganizationName("GTO Review")

    ctrl = Application()
    ctrl.show()

    exit_code = app.exec()
    ctrl.shutdown()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

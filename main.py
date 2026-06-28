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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class Application:
    """应用主控制器 — 串联 UI、识别、数据层"""

    def __init__(self):
        # 数据层
        self.db = Database()
        self.store = HandStore(self.db)

        # 识别层
        self.window_mgr = WindowManager()
        self.hand_reader = HandReader()
        self.engine = SessionEngine(self.window_mgr, self.hand_reader)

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
        # hand_id 可能是从最近牌局列表传来的标签，暂简单跳转
        self.window.show_replay(hand_id)

    def _on_hand_start(self, hand_id: str, state: dict):
        cards = state.get("hole_cards", (None, None))
        label = f"{hand_id}  {cards[0] or '?'} {cards[1] or '?'}"
        self.window.add_recent_hand(label)
        # 更新手牌计数
        lp = self.window.launchpad
        lp.update_hand_count(lp._hand_count + 1)

    def _on_hand_end(self, hand_id: str, last_state: dict):
        logger.info(f"牌局 {hand_id} 结束")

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

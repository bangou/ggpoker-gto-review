"""
主窗口 — QStackedWidget 容器，管理多页面导航
"""

from typing import Optional

from PySide6.QtWidgets import QMainWindow, QStackedWidget, QWidget
from PySide6.QtCore import Signal

from ui.launchpad import LaunchpadPage
from ui.hand_list import HandListPage
from ui.hand_replay import HandReplayPage
from ui.statistics import StatisticsPage


class MainWindow(QMainWindow):
    """应用主窗口 — 管理所有页面的切换"""

    # 应用层信号
    request_start_record = Signal()
    request_stop_record = Signal()
    request_reconnect = Signal()
    navigate_to_replay = Signal(str)

    PAGE_LAUNCHPAD = 0
    PAGE_HAND_LIST = 1
    PAGE_REPLAY = 2
    PAGE_STATISTICS = 3

    def __init__(self):
        super().__init__()
        self.setWindowTitle("GTO 复盘分析")
        self.setFixedSize(1280, 800)
        self._apply_style()

        # 堆叠容器
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # 创建所有页面
        self.launchpad = LaunchpadPage()
        self.hand_list = HandListPage()
        self.replay_page = HandReplayPage()
        self.stats_page = StatisticsPage()

        # 按固定顺序加入
        self.stack.addWidget(self.launchpad)   # 0
        self.stack.addWidget(self.hand_list)   # 1
        self.stack.addWidget(self.replay_page) # 2
        self.stack.addWidget(self.stats_page)  # 3

        # 默认显示启动台
        self.stack.setCurrentIndex(self.PAGE_LAUNCHPAD)

        # 绑定页面内导航信号
        self._connect_signals()

    def _connect_signals(self):
        # 启动台
        self.launchpad.navigate_to_list.connect(
            lambda: self.stack.setCurrentIndex(self.PAGE_HAND_LIST))
        self.launchpad.navigate_to_stats.connect(
            lambda: self.stack.setCurrentIndex(self.PAGE_STATISTICS))
        self.launchpad.navigate_to_replay.connect(
            lambda hid: self.stack.setCurrentIndex(self.PAGE_REPLAY))
        self.launchpad.request_start_record.connect(
            self.request_start_record.emit)
        self.launchpad.request_stop_record.connect(
            self.request_stop_record.emit)
        self.launchpad.request_reconnect.connect(
            self.request_reconnect.emit)

        # 牌局列表
        self.hand_list.navigate_back.connect(
            lambda: self.stack.setCurrentIndex(self.PAGE_LAUNCHPAD))
        self.hand_list.navigate_to_replay.connect(
            lambda hid: self.stack.setCurrentIndex(self.PAGE_REPLAY))

        # 回放页
        self.replay_page.navigate_back.connect(
            lambda: self.stack.setCurrentIndex(self.PAGE_HAND_LIST))
        self.replay_page.edit_hand.connect(
            self._show_settings)

        # 统计页
        self.stats_page.navigate_back.connect(
            lambda: self.stack.setCurrentIndex(self.PAGE_LAUNCHPAD))
        self.stats_page.navigate_to_filtered_list.connect(
            lambda e: self.stack.setCurrentIndex(self.PAGE_HAND_LIST))

    # ── 转发给 Launchpad 的公开方法 ────────────────────

    def set_connected(self, connected: bool, title: str = ""):
        self.launchpad.set_connected(connected, title)

    def update_hand_count(self, count: int):
        self.launchpad.update_hand_count(count)

    def add_recent_hand(self, label: str):
        self.launchpad.add_recent_hand(label)

    def show_hand_list(self, hands: list):
        self.hand_list.load_hands(hands)
        self.stack.setCurrentIndex(self.PAGE_HAND_LIST)

    def show_statistics(self, stats: dict):
        self.stats_page.load_stats(stats)
        self.stack.setCurrentIndex(self.PAGE_STATISTICS)

    def show_replay(self, hand_id: str):
        """切换至回放页（数据由应用层通过 set_replay_data 预先设置）"""
        self.stack.setCurrentIndex(self.PAGE_REPLAY)

    # ── 弹窗 ──────────────────────────────────────────

    def _show_settings(self):
        from ui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(self)
        dlg.exec()

    # ── 样式 ──────────────────────────────────────────

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1d23;
                color: #e8eaed;
                font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
                font-size: 13px;
            }
            QWidget {
                background-color: #1a1d23;
                color: #e8eaed;
                font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
                font-size: 13px;
            }
            QFrame#card {
                background-color: #252830;
                border: 1px solid #363a45;
                border-radius: 8px;
                padding: 20px;
            }
            QLabel#status_label {
                font-size: 16px;
                font-weight: bold;
                padding: 12px 0;
                color: #9aa0a6;
            }
            QLabel#section_title {
                font-size: 14px;
                font-weight: bold;
                color: #e8eaed;
                padding-bottom: 4px;
            }
            QLabel#count_label {
                color: #9aa0a6;
                font-size: 13px;
            }
            QLabel#page_title {
                font-size: 18px;
                font-weight: bold;
                color: #e8eaed;
                padding: 0 12px;
            }
            QLabel#date_label {
                font-size: 15px;
                font-weight: bold;
                color: #e8eaed;
                padding: 0 8px;
            }
            QLabel#hand_header {
                font-size: 13px;
                color: #9aa0a6;
            }
            QLabel#hand_cards {
                font-size: 20px;
                font-weight: bold;
                font-family: Consolas, monospace;
                color: #e8eaed;
                padding: 4px 0;
            }
            QLabel#community {
                font-size: 14px;
                color: #9aa0a6;
            }
            QLabel#eval_label {
                font-size: 13px;
                color: #ea4335;
                font-weight: bold;
            }
            QLabel#kpi_value {
                font-size: 24px;
                font-weight: bold;
                color: #e8eaed;
                text-align: center;
            }
            QLabel#kpi_label {
                font-size: 12px;
                color: #9aa0a6;
                text-align: center;
            }
            QLabel#street_title {
                font-size: 13px;
                font-weight: bold;
                color: #5b9cf5;
                padding: 4px 0;
            }
            QLabel#street_title_error {
                font-size: 13px;
                font-weight: bold;
                color: #ea4335;
                padding: 4px 0;
            }
            QLabel#action_line {
                font-size: 13px;
                color: #e8eaed;
                padding: 1px 0;
            }
            QLabel#hero_line {
                font-size: 13px;
                font-weight: bold;
                color: #fbbc04;
                padding: 1px 0;
            }
            QLabel#info_line {
                font-size: 13px;
                color: #9aa0a6;
                padding: 1px 0;
            }
            QLabel#good_line {
                font-size: 13px;
                color: #34a853;
                padding: 1px 0;
            }
            QLabel#error_text {
                font-size: 13px;
                color: #ea4335;
                font-weight: bold;
            }
            QLabel#suggest_text {
                font-size: 13px;
                color: #34a853;
            }
            QLabel#reason_text {
                font-size: 13px;
                color: #fbbc04;
            }
            QLabel#hint_text {
                font-size: 12px;
                color: #9aa0a6;
                font-style: italic;
            }
            QLabel#trend_placeholder {
                font-size: 14px;
                color: #9aa0a6;
                padding: 40px 0;
            }
            QPushButton#primary_btn {
                background: #5b9cf5; color: #fff; border: none;
                padding: 14px; font-size: 16px; font-weight: bold;
                border-radius: 6px;
            }
            QPushButton#primary_btn:hover { background: #4a8be5; }
            QPushButton#primary_btn:disabled { background: #363a45; color: #9aa0a6; }
            QPushButton#secondary_btn {
                background: #363a45; color: #e8eaed; border: none;
                padding: 10px; font-size: 13px; border-radius: 6px;
            }
            QPushButton#secondary_btn:hover { background: #404450; }
            QPushButton#nav_btn {
                background: #2d303a; color: #e8eaed; border: 1px solid #363a45;
                padding: 12px; font-size: 14px; border-radius: 6px;
                text-align: left;
            }
            QPushButton#nav_btn:hover { background: #363a45; }
            QPushButton#back_btn {
                background: transparent; color: #9aa0a6; border: none;
                font-size: 13px; padding: 4px 8px;
            }
            QPushButton#back_btn:hover { color: #e8eaed; }
            QPushButton#nav_small {
                background: #2d303a; color: #9aa0a6; border: 1px solid #363a45;
                padding: 6px 14px; font-size: 12px; border-radius: 4px;
            }
            QPushButton#nav_small:hover { background: #363a45; color: #e8eaed; }
            QPushButton#search_btn {
                background: #2d303a; color: #9aa0a6; border: 1px solid #363a45;
                padding: 6px 16px; font-size: 13px; border-radius: 16px;
                text-align: left;
            }
            QPushButton#search_btn:hover { background: #363a45; }
            QPushButton#date_nav {
                background: transparent; color: #9aa0a6; border: none;
                font-size: 16px; padding: 4px 8px;
            }
            QPushButton#date_nav:hover { color: #e8eaed; }
            QPushButton#filter_active {
                background: #5b9cf5; color: #fff; border: none;
                padding: 6px 14px; font-size: 12px; border-radius: 12px;
            }
            QPushButton#filter_inactive {
                background: #2d303a; color: #9aa0a6; border: 1px solid #363a45;
                padding: 6px 14px; font-size: 12px; border-radius: 12px;
            }
            QPushButton#filter_inactive:hover { background: #363a45; color: #e8eaed; }
            QFrame#street_card {
                background-color: #252830;
                border: 1px solid #363a45;
                border-radius: 6px;
                padding: 12px;
            }
            QFrame#error_panel {
                background-color: #2d1f1f;
                border: 1px solid #5c2a2a;
                border-radius: 4px;
                padding: 8px;
                margin-top: 6px;
            }
            QFrame#kpi_card {
                background-color: #252830;
                border: 1px solid #363a45;
                border-radius: 6px;
                padding: 12px;
                min-width: 120px;
            }
            QTableWidget {
                background-color: #252830;
                color: #e8eaed;
                border: 1px solid #363a45;
                border-radius: 4px;
                gridline-color: #363a45;
                font-size: 13px;
            }
            QTableWidget::item { padding: 6px 8px; }
            QTableWidget::item:selected {
                background-color: #363a45;
                color: #e8eaed;
            }
            QHeaderView::section {
                background-color: #2d303a;
                color: #9aa0a6;
                border: none;
                border-bottom: 1px solid #363a45;
                padding: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QListWidget#hand_list {
                background: transparent;
                border: none;
                font-size: 13px;
                color: #e8eaed;
            }
            QListWidget#hand_list::item {
                padding: 8px 4px;
                border-bottom: 1px solid #363a45;
            }
            QListWidget#hand_list::item:hover {
                background: #2d303a;
                border-radius: 4px;
            }
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)

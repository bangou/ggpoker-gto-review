"""
主界面（启动台）
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class MainWindow(QWidget):
    """应用主界面 — 启动台"""

    navigate_to_list = Signal()
    navigate_to_stats = Signal()
    navigate_to_replay = Signal(str)  # hand_id

    def __init__(self):
        super().__init__()
        self.setWindowTitle("GTO 复盘分析")
        self.setFixedSize(1280, 800)
        self.setStyleSheet(self._dark_style())
        self._connected = False
        self._recording = False
        self._hand_count = 0
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(24)

        # 左侧面板：连接状态 + 主操作
        left = QFrame()
        left.setObjectName("card")
        left.setFixedWidth(320)
        left_layout = QVBoxLayout(left)
        left_layout.setSpacing(16)

        self.status_icon = QLabel("○  未连接")
        self.status_icon.setObjectName("status_label")
        self.status_icon.setAlignment(Qt.AlignCenter)

        self.reconnect_btn = QPushButton("重新识别")
        self.reconnect_btn.setObjectName("secondary_btn")
        self.reconnect_btn.clicked.connect(self._on_reconnect)

        self.record_btn = QPushButton("开始记录")
        self.record_btn.setObjectName("primary_btn")
        self.record_btn.setEnabled(False)
        self.record_btn.clicked.connect(self._on_toggle_record)

        self.list_btn = QPushButton("查看牌局")
        self.list_btn.setObjectName("nav_btn")
        self.list_btn.clicked.connect(self.navigate_to_list.emit)

        self.stats_btn = QPushButton("统计概览")
        self.stats_btn.setObjectName("nav_btn")
        self.stats_btn.clicked.connect(self.navigate_to_stats.emit)

        self.count_label = QLabel("本场: 0 手牌")
        self.count_label.setObjectName("count_label")
        self.count_label.setAlignment(Qt.AlignCenter)

        left_layout.addWidget(self.status_icon)
        left_layout.addWidget(self.reconnect_btn)
        left_layout.addSpacing(8)
        left_layout.addWidget(self.record_btn)
        left_layout.addSpacing(8)
        left_layout.addWidget(self.list_btn)
        left_layout.addWidget(self.stats_btn)
        left_layout.addStretch()
        left_layout.addWidget(self.count_label)

        # 右侧面板：最近牌局
        right = QFrame()
        right.setObjectName("card")
        right_layout = QVBoxLayout(right)
        right_layout.setSpacing(8)

        right_title = QLabel("最近牌局")
        right_title.setObjectName("section_title")

        self.recent_list = QListWidget()
        self.recent_list.setObjectName("hand_list")
        self.recent_list.itemClicked.connect(self._on_recent_clicked)

        right_layout.addWidget(right_title)
        right_layout.addWidget(self.recent_list)

        layout.addWidget(left)
        layout.addWidget(right)

    def _on_reconnect(self):
        """点击重新识别 — 暂为占位"""
        self.status_icon.setText("●  GGPoker #1  已连接")
        self.status_icon.setStyleSheet("color: #34a853;")
        self._connected = True
        self.record_btn.setEnabled(True)

    def _on_toggle_record(self):
        """开始/停止记录 — 暂为占位"""
        if not self._recording:
            self._recording = True
            self.record_btn.setText("停止记录")
            self.record_btn.setObjectName("danger_btn")
            self.record_btn.setStyleSheet(self._danger_btn_style())
        else:
            self._recording = False
            self.record_btn.setText("开始记录")
            self.record_btn.setObjectName("primary_btn")
            self.record_btn.setStyleSheet("")

    def _on_recent_clicked(self, item):
        """点击最近牌局跳转 — 暂为占位"""
        self.navigate_to_replay.emit(item.text())

    def update_hand_count(self, count: int):
        self._hand_count = count
        self.count_label.setText(f"本场: {count} 手牌")

    def add_recent_hand(self, label: str):
        item = QListWidgetItem(label)
        self.recent_list.insertItem(0, item)

    @staticmethod
    def _primary_btn_style():
        return """
            QPushButton#primary_btn {
                background: #5b9cf5; color: #fff; border: none;
                padding: 14px; font-size: 16px; font-weight: bold;
                border-radius: 6px;
            }
            QPushButton#primary_btn:hover { background: #4a8be5; }
            QPushButton#primary_btn:disabled { background: #363a45; color: #9aa0a6; }
        """

    @staticmethod
    def _danger_btn_style():
        return """
            QPushButton#danger_btn {
                background: #ea4335; color: #fff; border: none;
                padding: 14px; font-size: 16px; font-weight: bold;
                border-radius: 6px;
            }
            QPushButton#danger_btn:hover { background: #d33426; }
        """

    def _dark_style(self):
        return """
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
        """ + self._primary_btn_style()

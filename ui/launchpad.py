"""
启动台（主界面）— 提取为独立页面组件
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt, Signal


class LaunchpadPage(QWidget):
    """应用启动台页面"""

    navigate_to_list = Signal()
    navigate_to_stats = Signal()
    navigate_to_replay = Signal(str)  # hand_id
    request_start_record = Signal()
    request_stop_record = Signal()
    request_reconnect = Signal()

    def __init__(self):
        super().__init__()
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

    # ── 按钮事件 ──────────────────────────────────────

    def _on_reconnect(self):
        self.status_icon.setText("○  识别中...")
        self.status_icon.setStyleSheet("color: #fbbc04;")
        self.request_reconnect.emit()

    def _on_toggle_record(self):
        if not self._recording:
            self._recording = True
            self.record_btn.setText("停止记录")
            self.record_btn.setObjectName("danger_btn")
            self.record_btn.setStyleSheet(self._danger_btn_style())
            self.request_start_record.emit()
        else:
            self._recording = False
            self.record_btn.setText("开始记录")
            self.record_btn.setObjectName("primary_btn")
            self.record_btn.setStyleSheet("")
            self.request_stop_record.emit()

    def _on_recent_clicked(self, item):
        self.navigate_to_replay.emit(item.text())

    # ── 公开方法 ──────────────────────────────────────

    def set_connected(self, connected: bool, title: str = ""):
        self._connected = connected
        if connected:
            self.status_icon.setText(f"●  {title}  已连接")
            self.status_icon.setStyleSheet("color: #34a853;")
            self.record_btn.setEnabled(True)
        else:
            self.status_icon.setText("○  未连接")
            self.status_icon.setStyleSheet("color: #9aa0a6;")
            self.record_btn.setEnabled(False)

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

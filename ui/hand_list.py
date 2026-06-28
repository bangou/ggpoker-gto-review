"""
牌局列表页
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame
)
from PySide6.QtCore import Qt, Signal


class HandListPage(QWidget):
    """牌局列表页 — 按日期查看"""

    navigate_back = Signal()
    navigate_to_replay = Signal(str)  # hand_id

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(12)

        # 顶栏
        top = QHBoxLayout()
        back_btn = QPushButton("← 返回主界面")
        back_btn.setObjectName("back_btn")
        back_btn.clicked.connect(self.navigate_back.emit)
        title = QLabel("牌局列表")
        title.setObjectName("page_title")
        search_btn = QPushButton("搜索...")
        search_btn.setObjectName("search_btn")
        top.addWidget(back_btn)
        top.addWidget(title)
        top.addStretch()
        top.addWidget(search_btn)
        layout.addLayout(top)

        # 日期导航 + 筛选
        nav = QHBoxLayout()
        prev_btn = QPushButton("◀")
        prev_btn.setObjectName("date_nav")
        self.date_label = QLabel("2026-06-28  周日")
        self.date_label.setObjectName("date_label")
        next_btn = QPushButton("▶")
        next_btn.setObjectName("date_nav")
        self.filter_all = QPushButton("全部")
        self.filter_all.setObjectName("filter_active")
        self.filter_error = QPushButton("有失误")
        self.filter_error.setObjectName("filter_inactive")
        nav.addWidget(prev_btn)
        nav.addWidget(self.date_label)
        nav.addWidget(next_btn)
        nav.addStretch()
        nav.addWidget(self.filter_all)
        nav.addWidget(self.filter_error)
        layout.addLayout(nav)

        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["时间", "手牌", "位置", "翻前", "底池", "结果", "备注"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.itemDoubleClicked.connect(self._on_row_clicked)
        layout.addWidget(self.table)

    def _on_row_clicked(self, item):
        row = item.row()
        hand_id = self.table.item(row, 1).text()  # 暂用 hand 列文本代替
        self.navigate_to_replay.emit(hand_id)

    def load_hands(self, hands: list):
        """加载牌局数据到表格 — 暂为占位"""
        self.table.setRowCount(len(hands))
        for i, h in enumerate(hands):
            for j, val in enumerate(h):
                self.table.setItem(i, j, QTableWidgetItem(str(val)))

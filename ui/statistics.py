"""
统计页
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, Signal


class StatisticsPage(QWidget):
    """统计概览页"""

    navigate_back = Signal()
    navigate_to_filtered_list = Signal(str)  # error_type

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(16)

        # 顶栏
        top = QHBoxLayout()
        back_btn = QPushButton("← 返回主界面")
        back_btn.setObjectName("back_btn")
        back_btn.clicked.connect(self.navigate_back.emit)
        title = QLabel("统计概览")
        title.setObjectName("page_title")
        top.addWidget(back_btn)
        top.addWidget(title)
        top.addStretch()
        layout.addLayout(top)

        # 时间范围
        time_filter = QHBoxLayout()
        for label in ["最近 7 天", "最近 30 天", "自定义"]:
            btn = QPushButton(label)
            btn.setObjectName("filter_active" if label == "最近 7 天" else "filter_inactive")
            time_filter.addWidget(btn)
        time_filter.addStretch()
        layout.addLayout(time_filter)

        # KPI 卡片行
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        kpis = [("总手数", "248"), ("失误数", "36"), ("失误率", "14.5/100"), ("赢率", "+3.2/100")]
        for label, value in kpis:
            card = QFrame()
            card.setObjectName("kpi_card")
            card_layout = QVBoxLayout(card)
            card_layout.setAlignment(Qt.AlignCenter)
            val = QLabel(value)
            val.setObjectName("kpi_value")
            lbl = QLabel(label)
            lbl.setObjectName("kpi_label")
            card_layout.addWidget(val)
            card_layout.addWidget(lbl)
            kpi_row.addWidget(card)
        layout.addLayout(kpi_row)

        # 错误类型分布 + 趋势图
        mid = QHBoxLayout()
        mid.setSpacing(16)

        # 错误类型表
        error_table = QFrame()
        error_table.setObjectName("card")
        error_layout = QVBoxLayout(error_table)
        error_layout.setSpacing(8)
        et_title = QLabel("常见错误类型")
        et_title.setObjectName("section_title")
        error_layout.addWidget(et_title)

        self.error_table = QTableWidget()
        self.error_table.setColumnCount(3)
        self.error_table.setHorizontalHeaderLabels(["错误类型", "次数", "占比"])
        self.error_table.horizontalHeader().setStretchLastSection(True)
        self.error_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.error_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.error_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.error_table.verticalHeader().setVisible(False)
        self.error_table.itemDoubleClicked.connect(self._on_error_clicked)

        sample_errors = [
            ("翻前跟注太松", "12", "33%"),
            ("3bet 不够", "8", "22%"),
            ("翻后持续下注不够", "6", "17%"),
            ("位置不好时入池过多", "5", "14%"),
            ("弃牌过多", "5", "14%"),
        ]
        self.error_table.setRowCount(len(sample_errors))
        for i, row_data in enumerate(sample_errors):
            for j, val in enumerate(row_data):
                self.error_table.setItem(i, j, QTableWidgetItem(val))
        error_layout.addWidget(self.error_table)
        mid.addWidget(error_table)

        # 趋势图占位
        trend_card = QFrame()
        trend_card.setObjectName("card")
        trend_layout = QVBoxLayout(trend_card)
        trend_title = QLabel("近期趋势")
        trend_title.setObjectName("section_title")
        trend_layout.addWidget(trend_title)
        trend_placeholder = QLabel("（趋势图区域 — 每场失误数趋势）\n█▇█▆██▅█▇███▅██▄██▆█▇")
        trend_placeholder.setObjectName("trend_placeholder")
        trend_placeholder.setAlignment(Qt.AlignCenter)
        trend_layout.addWidget(trend_placeholder)
        mid.addWidget(trend_card)

        layout.addLayout(mid)

    def load_stats(self, stats: dict):
        """从 HandStore 获取的统计数据刷新界面"""
        total = stats.get("total_hands", 0)
        errors = stats.get("error_hands", 0)
        rate = stats.get("error_rate", 0)
        win = stats.get("win_rate", 0)

        # 更新 KPI — 找到对应的 label 控件
        for card in self.findChildren(QFrame, "kpi_card"):
            labels = card.findChildren(QLabel)
            if not labels:
                continue
            key = labels[-1].text()
            if key == "总手数":
                labels[0].setText(str(total))
            elif key == "失误数":
                labels[0].setText(str(errors))
            elif key == "失误率":
                labels[0].setText(f"{rate}/100")
            elif key == "赢率":
                labels[0].setText(f"{win:+.1f}/100")

    def _on_error_clicked(self, item):
        row = item.row()
        error_type = self.error_table.item(row, 0).text()
        self.navigate_to_filtered_list.emit(error_type)

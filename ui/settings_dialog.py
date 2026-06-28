"""
手动设置弹窗（模态）
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QCheckBox, QFrame
)
from PySide6.QtCore import Qt


class SettingsDialog(QDialog):
    """牌局设置弹窗 — 桌型/位置/筹码深度"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("牌局设置")
        self.setFixedSize(420, 340)
        self.setModal(True)
        self.setStyleSheet(self._dialog_style())
        self._result = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 20, 24, 20)

        # 标题
        title = QLabel("牌局设置")
        title.setObjectName("dialog_title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # 桌型
        layout.addWidget(QLabel("桌型"))
        table_type = QHBoxLayout()
        self.table_9 = QPushButton("9人桌")
        self.table_9.setObjectName("option_btn_active")
        self.table_6 = QPushButton("6人桌")
        self.table_6.setObjectName("option_btn")
        table_type.addWidget(self.table_9)
        table_type.addWidget(self.table_6)
        layout.addLayout(table_type)

        # 位置
        layout.addWidget(QLabel("我的位置"))
        pos = QHBoxLayout()
        positions = ["UTG", "MP", "CO", "BTN", "SB", "BB"]
        self.pos_btns = {}
        for p in positions:
            btn = QPushButton(p)
            btn.setObjectName("option_btn")
            btn.clicked.connect(lambda checked, name=p: self._select_pos(name))
            self.pos_btns[p] = btn
            pos.addWidget(btn)
        layout.addLayout(pos)

        # 筹码深度
        layout.addWidget(QLabel("筹码深度"))
        stack = QHBoxLayout()
        self.stack_short = QPushButton("短码\n<40BB")
        self.stack_short.setObjectName("stack_btn")
        self.stack_std = QPushButton("标准\n50-100BB")
        self.stack_std.setObjectName("stack_btn_active")
        self.stack_deep = QPushButton("深码\n>100BB")
        self.stack_deep.setObjectName("stack_btn")
        stack.addWidget(self.stack_short)
        stack.addWidget(self.stack_std)
        stack.addWidget(self.stack_deep)
        layout.addLayout(stack)

        # 记住设置
        self.remember_cb = QCheckBox("记住这次设置")
        self.remember_cb.setObjectName("remember_cb")
        layout.addWidget(self.remember_cb)

        layout.addStretch()

        # 按钮
        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancel_btn")
        cancel_btn.clicked.connect(self.reject)
        confirm_btn = QPushButton("确认")
        confirm_btn.setObjectName("confirm_btn")
        confirm_btn.clicked.connect(self.accept)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(confirm_btn)
        layout.addLayout(btn_row)

    def _select_pos(self, name: str):
        for p, btn in self.pos_btns.items():
            btn.setObjectName("option_btn" if p != name else "option_btn_active")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def get_settings(self) -> dict:
        return self._result

    @staticmethod
    def _dialog_style():
        return """
            QDialog {
                background-color: #252830;
                color: #e8eaed;
                font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
                font-size: 13px;
            }
            QLabel#dialog_title {
                font-size: 16px;
                font-weight: bold;
                color: #e8eaed;
                padding-bottom: 8px;
            }
            QPushButton#option_btn {
                background: #2d303a; color: #9aa0a6; border: 1px solid #363a45;
                padding: 8px 16px; border-radius: 6px; font-size: 13px;
            }
            QPushButton#option_btn:hover { background: #363a45; color: #e8eaed; }
            QPushButton#option_btn_active {
                background: #5b9cf5; color: #fff; border: none;
                padding: 8px 16px; border-radius: 6px; font-size: 13px;
            }
            QPushButton#stack_btn {
                background: #2d303a; color: #9aa0a6; border: 1px solid #363a45;
                padding: 12px; border-radius: 6px; font-size: 13px;
            }
            QPushButton#stack_btn:hover { background: #363a45; }
            QPushButton#stack_btn_active {
                background: #5b9cf5; color: #fff; border: none;
                padding: 12px; border-radius: 6px; font-size: 13px;
            }
            QPushButton#cancel_btn {
                background: #363a45; color: #e8eaed; border: none;
                padding: 10px 24px; border-radius: 6px; font-size: 13px;
            }
            QPushButton#cancel_btn:hover { background: #404450; }
            QPushButton#confirm_btn {
                background: #5b9cf5; color: #fff; border: none;
                padding: 10px 24px; border-radius: 6px; font-size: 14px; font-weight: bold;
            }
            QPushButton#confirm_btn:hover { background: #4a8be5; }
            QCheckBox#remember_cb {
                color: #9aa0a6;
                font-size: 13px;
                spacing: 8px;
            }
        """

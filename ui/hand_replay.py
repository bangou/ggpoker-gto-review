"""
单手牌回放页
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QScrollArea
)
from PySide6.QtCore import Qt, Signal


class HandReplayPage(QWidget):
    """单手牌回放页 — 复盘核心"""

    navigate_back = Signal()
    navigate_prev = Signal()
    navigate_next = Signal()
    edit_hand = Signal()
    add_note = Signal()

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(12)

        # 顶栏
        top = QHBoxLayout()
        back_btn = QPushButton("← 返回列表")
        back_btn.setObjectName("back_btn")
        back_btn.clicked.connect(self.navigate_back.emit)
        title = QLabel("手牌 #42")
        title.setObjectName("page_title")
        prev_btn = QPushButton("◀ 上一手")
        prev_btn.setObjectName("nav_small")
        prev_btn.clicked.connect(self.navigate_prev.emit)
        next_btn = QPushButton("下一手 ▶")
        next_btn.setObjectName("nav_small")
        next_btn.clicked.connect(self.navigate_next.emit)
        top.addWidget(back_btn)
        top.addWidget(title)
        top.addStretch()
        top.addWidget(prev_btn)
        top.addWidget(next_btn)
        layout.addLayout(top)

        # 牌局头信息卡片
        header = QFrame()
        header.setObjectName("card")
        header_layout = QVBoxLayout(header)
        self.header_info = QLabel(
            "2026-06-28 20:30  |  9人桌  |  BTN  |  100BB\n"
            "底池: 12.5BB  |  结果: +6.5BB"
        )
        self.header_info.setObjectName("hand_header")
        self.hand_cards = QLabel("A♠  K♥")
        self.hand_cards.setObjectName("hand_cards")
        self.community = QLabel("公共牌: [K♠ 7♦ 2♣] [Q♥] [3♠]")
        self.community.setObjectName("community")
        header_layout.addWidget(self.header_info)
        header_layout.addWidget(self.hand_cards)
        header_layout.addWidget(self.community)
        layout.addWidget(header)

        # 逐街回放区域（滚动）
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll_content = QWidget()
        self.streets_layout = QVBoxLayout(scroll_content)
        self.streets_layout.setSpacing(8)

        # 占位回放内容
        self.streets_layout.addWidget(self._make_street_card(
            "翻前 (Preflop)", False,
            ["UTG Fold", "MP Fold", "CO Fold", "HERO Raise 2.5BB", "SB Fold", "BB Call",
             "→ 底池: 5.5BB",
             "✓ 建议：翻前加注尺度正确，标准 2.5BB"]
        ))
        self.streets_layout.addWidget(self._make_street_card(
            "翻牌 (Flop) K♠7♦2♣", True,
            ["BB Check", "HERO Bet 3BB  ← 你的动作", "BB Fold",
             "→ 底池: 8.5BB  |  你赢得 8.5BB"],
            error=True,
            error_msg="❌ 翻牌圈应持续下注\n✅ 推荐动作：下注 3BB\n💡 原因：你是翻前加注方，在此牌面优势大"
        ))
        self.streets_layout.addStretch()

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        # 底部操作栏
        bottom = QHBoxLayout()
        edit_btn = QPushButton("编辑手牌信息")
        edit_btn.setObjectName("secondary_btn")
        edit_btn.clicked.connect(self.edit_hand.emit)
        note_btn = QPushButton("添加备注")
        note_btn.setObjectName("secondary_btn")
        note_btn.clicked.connect(self.add_note.emit)
        bottom.addWidget(edit_btn)
        bottom.addWidget(note_btn)
        bottom.addStretch()
        eval_label = QLabel("本手评价: ⚠ 有失误  |  失误: 1")
        eval_label.setObjectName("eval_label")
        bottom.addWidget(eval_label)
        layout.addLayout(bottom)

    def _make_street_card(self, title: str, expanded: bool, lines: list,
                          error: bool = False, error_msg: str = ""):
        card = QFrame()
        card.setObjectName("street_card")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setObjectName("street_title" if not error else "street_title_error")
        card_layout.addWidget(title_label)

        if expanded:
            for line in lines:
                label = QLabel(line)
                label.setObjectName("action_line" if not line.startswith("→") else "info_line")
                if "HERO" in line:
                    label.setObjectName("hero_line")
                if line.startswith("✓"):
                    label.setObjectName("good_line")
                card_layout.addWidget(label)

            if error and error_msg:
                error_frame = QFrame()
                error_frame.setObjectName("error_panel")
                error_layout = QVBoxLayout(error_frame)
                for err_line in error_msg.split("\n"):
                    el = QLabel(err_line)
                    if err_line.startswith("❌"):
                        el.setObjectName("error_text")
                    elif err_line.startswith("✅"):
                        el.setObjectName("suggest_text")
                    elif err_line.startswith("💡"):
                        el.setObjectName("reason_text")
                    error_layout.addWidget(el)
                card_layout.addWidget(error_frame)
        else:
            hint = QLabel("（点击展开）")
            hint.setObjectName("hint_text")
            card_layout.addWidget(hint)

        return card

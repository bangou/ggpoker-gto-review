"""
单手牌回放页
"""

from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QScrollArea, QLayout
)
from PySide6.QtCore import Qt, Signal

from recognizer.models import HandRecord, Street, ActionType

# UI 使用的 street 名称
STREET_LABELS = {
    Street.PREFLOP: "翻前 (Preflop)",
    Street.FLOP: "翻牌 (Flop)",
    Street.TURN: "转牌 (Turn)",
    Street.RIVER: "河牌 (River)",
}

ACTION_NAMES = {
    ActionType.FOLD: "弃牌",
    ActionType.CHECK: "过牌",
    ActionType.CALL: "跟注",
    ActionType.BET: "下注",
    ActionType.RAISE: "加注",
    ActionType.ALLIN: "全下",
}


class HandReplayPage(QWidget):
    """单手牌回放页 — 复盘核心"""

    navigate_back = Signal()
    navigate_prev = Signal()
    navigate_next = Signal()
    edit_hand = Signal()
    add_note = Signal()

    def __init__(self):
        super().__init__()
        self._current_hand_id = ""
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
        self.title_label = QLabel("手牌")
        self.title_label.setObjectName("page_title")
        prev_btn = QPushButton("◀ 上一手")
        prev_btn.setObjectName("nav_small")
        prev_btn.clicked.connect(self.navigate_prev.emit)
        next_btn = QPushButton("下一手 ▶")
        next_btn.setObjectName("nav_small")
        next_btn.clicked.connect(self.navigate_next.emit)
        top.addWidget(back_btn)
        top.addWidget(self.title_label)
        top.addStretch()
        top.addWidget(prev_btn)
        top.addWidget(next_btn)
        layout.addLayout(top)

        # 牌局头信息卡片
        header = QFrame()
        header.setObjectName("card")
        header_layout = QVBoxLayout(header)
        self.header_info = QLabel()
        self.header_info.setObjectName("hand_header")
        self.hand_cards = QLabel()
        self.hand_cards.setObjectName("hand_cards")
        self.community = QLabel()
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
        self.eval_label = QLabel()
        self.eval_label.setObjectName("eval_label")
        bottom.addWidget(self.eval_label)
        layout.addLayout(bottom)

    # ── 加载一手牌 ──────────────────────────────────────

    def load_hand(self, hand: HandRecord):
        """从 HandRecord 加载数据到页面"""
        self._current_hand_id = hand.hand_id
        self.title_label.setText(f"手牌 #{hand.hand_id}")

        # 牌局头
        ts = hand.timestamp.strftime("%Y-%m-%d %H:%M") if hasattr(hand.timestamp, "strftime") else str(hand.timestamp)
        self.header_info.setText(
            f"{ts}  |  {hand.table_type}  |  {hand.hero_position}  |  {hand.stack_depth}\n"
            f"底池: {hand.pot:.1f}BB  |  结果: {hand.result:+.1f}BB"
        )

        # 底牌
        c1, c2 = hand.hole_cards
        c1_text = f" {c1}" if c1 else " ?"
        c2_text = f" {c2}" if c2 else " ?"
        self.hand_cards.setText(f"{c1_text}  {c2_text}")

        # 公共牌
        comm = [str(c) for c in hand.community if c]
        if comm:
            self.community.setText(f"公共牌: {'  '.join(comm)}")
        else:
            self.community.setText("")

        # 清空并重建街卡片
        self._clear_streets()

        if hand.streets:
            has_community = len(comm) >= 3
            for street in [Street.PREFLOP, Street.FLOP, Street.TURN, Street.RIVER]:
                sa = hand.streets.get(street)
                if not sa or not sa.actions:
                    continue

                # 翻后但公共牌不够就跳过
                if street != Street.PREFLOP and not has_community:
                    continue

                title = STREET_LABELS.get(street, street.value)
                if street != Street.PREFLOP and comm:
                    visible = comm[:3] if street == Street.FLOP else \
                              comm[:4] if street == Street.TURN else comm
                    title += f"  {' '.join(visible)}"

                # 构建 action lines
                lines = []
                for act in sa.actions:
                    name = act.player.upper() if act.is_hero else act.player
                    action_text = ACTION_NAMES.get(act.action, str(act.action))
                    if act.size > 0:
                        line = f"{name} {action_text} {act.size:.1f}BB"
                    else:
                        line = f"{name} {action_text}"
                    lines.append(line)

                lines.append(f"→ 底池: {sa.pot:.1f}BB")

                # 查找对应 street 的建议
                error = False
                error_msg = ""
                for sug in getattr(hand, "suggestions", []):
                    if sug.street == (street.value if hasattr(sug, "street") else ""):
                        error = True
                        if error_msg:
                            error_msg += "\n"
                        error_msg += sug.to_error_msg()
                        break

                if not error:
                    lines.append("✓ 动作合理")

                # 默认展开有错误的街
                expanded = error or (len(comm) < 3 and street == Street.PREFLOP)

                self.streets_layout.addWidget(self._make_street_card(
                    title, expanded, lines, error=error, error_msg=error_msg
                ))

        self.streets_layout.addStretch()

        # 底部评价
        error_count = getattr(hand, "error_count", len(getattr(hand, "suggestions", [])))
        if error_count > 0:
            self.eval_label.setText(f"本手评价: ⚠ 有失误  |  失误: {error_count}")
        else:
            self.eval_label.setText("本手评价: ✓ 良好  |  失误: 0")

    def _clear_streets(self):
        """清空街区域的所有组件"""
        while self.streets_layout.count():
            item = self.streets_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ── 街卡片渲染 ──────────────────────────────────────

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
                if line.startswith("→"):
                    label.setObjectName("info_line")
                elif "HERO" in line or "你" in line:
                    label.setObjectName("hero_line")
                elif line.startswith("✓"):
                    label.setObjectName("good_line")
                else:
                    label.setObjectName("action_line")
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

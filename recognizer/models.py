"""
识别数据模型
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Street(Enum):
    PREFLOP = "preflop"
    FLOP = "flop"
    TURN = "turn"
    RIVER = "river"


class ActionType(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    BET = "bet"
    RAISE = "raise"
    ALLIN = "allin"


@dataclass
class Action:
    player: str
    action: ActionType
    size: float = 0.0
    is_hero: bool = False


@dataclass
class StreetActions:
    street: Street
    actions: list = field(default_factory=list)
    pot: float = 0.0


@dataclass
class HandRecord:
    """一手牌的完整结构化记录"""
    hand_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    table_type: str = "9-max"
    hero_position: str = ""
    stack_depth: str = "standard"
    hole_cards: tuple = (None, None)
    community: list = field(default_factory=list)
    streets: dict = field(default_factory=dict)
    pot: float = 0.0
    result: float = 0.0
    suggestions: list = field(default_factory=list)  # list[Suggestion]
    error_count: int = 0
    note: str = ""
    corrected: bool = False

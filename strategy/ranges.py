"""
翻前范围表 — 标准 100BB 简化开局范围

每类牌用模式字符串表示：
    "22+"  = 所有对子 22 到 AA
    "A2s+" = A2s, A3s, ... AKs
    "ATo+" = ATo, AJo, AQo, AKo
    "KTs+" = KTs, KJs, KQs
    "QJs+" = QJs, KJs (只有 QJs+)
    "JTs"  = 仅 JTs 这一手
"""

from typing import Set, Tuple

# ── 牌型分类工具 ──────────────────────────────────────

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "T", "J", "Q", "K", "A"]
RANK_VALUES = {r: i for i, r in enumerate(RANKS)}
SUITS = ["s", "o"]  # suited / offsuit


def _pairs(from_rank: str, to_rank: str) -> Set[str]:
    """返回 [from, to] 范围内的对子，如 pairs("8", "A") → 88,99,TT,JJ,QQ,KK,AA

    Args:
        from_rank: 单字符 rank，如 "8"
        to_rank:   单字符 rank，如 "A"
    """
    # 去重：兼容 "88" → "8"
    from_rank = from_rank[0]
    to_rank = to_rank[0]
    start = RANK_VALUES[from_rank]
    end = RANK_VALUES[to_rank]
    return {RANKS[i] + RANKS[i] for i in range(start, end + 1)}


def _suited(from_: Tuple[str, str], to_: Tuple[str, str]) -> Set[str]:
    """返回指定范围内的同花牌，如 suited(("A","2"), ("A","5")) → A2s,A3s,A4s,A5s"""
    s_rank, s_kick = from_
    e_rank, e_kick = to_
    result = set()
    s_rv = RANK_VALUES[s_rank]
    e_rv = RANK_VALUES[e_rank]
    for rv in range(s_rv, e_rv + 1):
        rank = RANKS[rv]
        # 同一种 rank 的 kicker range: [start_kicker, rank-1]
        start_kv = RANK_VALUES[s_kick] if rank == s_rank else 0
        end_kv = RANK_VALUES[e_kick] if rank == e_rank else (rv - 1)
        for kv in range(start_kv, end_kv + 1):
            kicker = RANKS[kv]
            result.add(f"{rank}{kicker}s")
    return result


def _offsuit(from_: Tuple[str, str], to_: Tuple[str, str]) -> Set[str]:
    """非同花牌"""
    s_rank, s_kick = from_
    e_rank, e_kick = to_
    result = set()
    s_rv = RANK_VALUES[s_rank]
    e_rv = RANK_VALUES[e_rank]
    for rv in range(s_rv, e_rv + 1):
        rank = RANKS[rv]
        start_kv = RANK_VALUES[s_kick] if rank == s_rank else 0
        end_kv = RANK_VALUES[e_kick] if rank == e_rank else (rv - 1)
        for kv in range(start_kv, end_kv + 1):
            kicker = RANKS[kv]
            result.add(f"{rank}{kicker}o")
    return result


def _combo(rank1: str, rank2: str, suited: str) -> str:
    """构造一手牌字符串，如 ('A','K','s') → 'AKs'"""
    return f"{rank1}{rank2}{suited}"


def _all_combos(rank1: str, rank2: str) -> Set[str]:
    """A,K → AKs, AKo"""
    return {f"{rank1}{rank2}s", f"{rank1}{rank2}o"}


def _all_suited_connectors(from_: str, to_: str) -> Set[str]:
    """同花连牌范围：54s+ → 54s, 65s, 76s, 87s, 98s, T9s, JTs"""
    start = RANK_VALUES[from_]
    end = RANK_VALUES[to_]
    result = set()
    for rv in range(start, end + 1):
        higher = RANKS[rv]
        lower = RANKS[rv - 1]
        result.add(f"{higher}{lower}s")
    return result


# ── 位置开局范围（RFI = 前面所有人都弃牌时的加注） ────

def _build_rfi_range(pos: str) -> Set[str]:
    """构建指定位置的 RFI 开局范围"""
    if pos == "UTG":
        return (
            _pairs("88", "AA")
            | _suited(("A", "J"), ("A", "5"))   # AJs+ ATs+ A9s+ A8s+ A7s+ A6s+ A5s+
            | _offsuit(("A", "Q"), ("A", "K"))  # AQo+
            | _suited(("K", "Q"), ("K", "Q"))   # KQs
            | {"ATs", "KJs", "KTs", "QJs", "JTs", "T9s", "98s", "87s"}
        )
    elif pos == "MP":
        return (
            _pairs("66", "AA")
            | _suited(("A", "T"), ("A", "2"))   # ATs-A2s
            | _offsuit(("A", "J"), ("A", "K"))  # AJo+
            | _suited(("K", "J"), ("K", "Q"))   # KJs+
            | {"KTs", "K9s", "QTs", "Q9s", "JTs", "J9s", "T9s", "T8s", "98s", "87s", "76s"}
            | _offsuit(("K", "Q"), ("K", "Q"))  # KQo
            | {"QJo"}
        )
    elif pos == "CO":
        return (
            _pairs("44", "AA")
            | _suited(("A", "8"), ("A", "2"))   # A8s-A2s
            | _offsuit(("A", "T"), ("A", "K"))  # ATo+
            | _suited(("K", "T"), ("K", "Q"))   # KTs+
            | {"K9s", "K8s", "Q9s", "Q8s", "J9s", "T9s", "T8s", "98s", "97s", "87s", "86s", "76s", "75s", "65s", "54s"}
            | _offsuit(("K", "T"), ("K", "Q"))  # KTo+
            | {"QTo+", "JTo"}
            | _offsuit(("Q", "J"), ("Q", "J"))  # QJo
            | {"JTo"}
        )
    elif pos == "BTN":
        return (
            _pairs("22", "AA")
            | _suited(("A", "2"), ("A", "K"))   # A2s+
            | _offsuit(("A", "9"), ("A", "K"))  # A9o+
            | _suited(("K", "2"), ("K", "Q"))   # K2s+
            | _offsuit(("K", "9"), ("K", "Q"))  # K9o+
            | {"KTo+"}
            | _suited(("Q", "2"), ("Q", "K"))   # Q2s+
            | _offsuit(("Q", "9"), ("Q", "K"))  # Q9o+
            | {"QTo+"}
            | _suited(("J", "2"), ("J", "K"))   # J2s+
            | _offsuit(("J", "9"), ("J", "K"))  # J9o+
            | {"JTo"}
            | _suited(("T", "2"), ("T", "K"))   # T2s+
            | {"T9o"}
            | _all_suited_connectors("3", "9")   # 同花连牌 32s+
            | _suited(("9", "2"), ("9", "5"))    # 9xs
        )
    else:  # SB
        return (
            _pairs("22", "AA")
            | _suited(("A", "2"), ("A", "K"))
            | _offsuit(("A", "9"), ("A", "K"))
            | _suited(("K", "3"), ("K", "Q"))
            | {"KTo+"}
            | _suited(("Q", "6"), ("Q", "K"))
            | {"QTo+"}
            | _suited(("J", "6"), ("J", "K"))
            | {"JTo"}
            | _suited(("T", "6"), ("T", "K"))
            | _suited(("9", "6"), ("9", "K"))
            | _suited(("8", "6"), ("8", "J"))
            | {"87s", "86s", "76s", "75s", "65s", "64s", "54s"}
        )


# ── 面对加注的跟注范围 ────────────────────────────────

def _build_call_vs_open_range(pos: str) -> Set[str]:
    """前面有人加注(2-3BB)，Hero 跟注的范围"""
    if pos in ("UTG", "MP"):
        return (
            _pairs("66", "AA")
            | _suited(("A", "T"), ("A", "5"))
            | _offsuit(("A", "J"), ("A", "K"))
            | {"KQs", "KJs"}
        )
    elif pos == "CO":
        return (
            _pairs("55", "AA")
            | _suited(("A", "8"), ("A", "2"))
            | _offsuit(("A", "T"), ("A", "K"))
            | {"KJs+", "QJs", "JTs", "T9s", "98s"}
            | _offsuit(("K", "Q"), ("K", "Q"))
        )
    elif pos == "BTN":
        return (
            _pairs("22", "AA")
            | _suited(("A", "2"), ("A", "K"))
            | _offsuit(("A", "T"), ("A", "K"))
            | _suited(("K", "7"), ("K", "Q"))
            | {"KJo+"}
            | _suited(("Q", "8"), ("Q", "K"))
            | {"QJo+"}
            | _suited(("J", "9"), ("J", "K"))
            | _suited(("T", "8"), ("T", "K"))
            | _all_suited_connectors("4", "9")
            | {"98o", "87o"}
        )
    else:  # BB (defending)
        return (
            _pairs("22", "AA")
            | _suited(("A", "2"), ("A", "K"))
            | _offsuit(("A", "6"), ("A", "K"))
            | _suited(("K", "2"), ("K", "Q"))
            | {"KTo+"}
            | _suited(("Q", "6"), ("Q", "K"))
            | {"QTo+"}
            | _suited(("J", "6"), ("J", "K"))
            | {"JTo"}
            | _suited(("T", "6"), ("T", "K"))
            | {"T9o"}
            | _suited(("9", "5"), ("9", "K"))
            | {"98o"}
            | _suited(("8", "5"), ("8", "J"))
            | {"87o", "76o"}
            | _all_suited_connectors("4", "9")
        )


# ── 3-bet 范围 ─────────────────────────────────────────

def _build_threebet_range(pos: str) -> Set[str]:
    """Hero 对加注者做 3bet 的范围（包括价值+诈唬）"""
    if pos in ("UTG", "MP"):
        return _pairs("QQ", "AA") | _all_combos("A", "K")
    elif pos == "CO":
        return _pairs("JJ", "AA") | _all_combos("A", "K") | {"A5s", "KQs"}
    elif pos == "BTN":
        return _pairs("TT", "AA") | _all_combos("A", "Q") | {"KQs", "A5s", "A4s"}
    else:  # SB/BB
        return _pairs("JJ", "AA") | _all_combos("A", "K")


# ── 面对 3bet 的继续范围 ──────────────────────────────

def _build_call_vs_threebet_range(pos: str) -> Set[str]:
    """面对 3bet，Hero 跟注或加注的范围"""
    if pos in ("UTG", "MP"):
        return _pairs("KK", "AA")  # 只 AA/KK，QQ 都可弃
    elif pos == "CO":
        return _pairs("QQ", "AA") | _all_combos("A", "K")
    elif pos == "BTN":
        return _pairs("JJ", "AA") | _all_combos("A", "K") | {"AQs"}
    else:
        return _pairs("QQ", "AA") | _all_combos("A", "K")


# ── 公开访问的字典 ────────────────────────────────────

# 缓存已构建的范围
_rfi_cache = {}
_call_cache = {}
_3bet_cache = {}
_vs3bet_cache = {}

POSITIONS = ["UTG", "MP", "CO", "BTN", "SB", "BB"]


def get_rfi_range(pos: str) -> Set[str]:
    """获取指定位置的 RFI 范围"""
    if pos not in _rfi_cache:
        _rfi_cache[pos] = _build_rfi_range(pos)
    return _rfi_cache[pos]


def get_call_range(pos: str) -> Set[str]:
    """获取指定位置跟注加注的范围"""
    if pos not in _call_cache:
        _call_cache[pos] = _build_call_vs_open_range(pos)
    return _call_cache[pos]


def get_threebet_range(pos: str) -> Set[str]:
    """获取指定位置的 3bet 范围"""
    if pos not in _3bet_cache:
        _3bet_cache[pos] = _build_threebet_range(pos)
    return _3bet_cache[pos]


def get_call_vs_threebet_range(pos: str) -> Set[str]:
    """面对 3bet 的继续范围"""
    if pos not in _vs3bet_cache:
        _vs3bet_cache[pos] = _build_call_vs_threebet_range(pos)
    return _vs3bet_cache[pos]


def card_to_key(rank1: str, rank2: str, suited: bool) -> str:
    """将 A, K, suited=True → AKs"""
    # 按 rank 排列
    r1, r2 = (rank1, rank2) if RANK_VALUES[rank1] >= RANK_VALUES[rank2] else (rank2, rank1)
    suit_char = "s" if suited else "o"
    if r1 == r2:
        return f"{r1}{r2}"  # 对子
    return f"{r1}{r2}{suit_char}"


def hand_in_range(hole_cards: tuple, range_set: Set[str]) -> bool:
    """判断一手牌是否在给定范围内"""
    if not hole_cards or hole_cards[0] is None or hole_cards[1] is None:
        return False
    r1 = hole_cards[0][0]   # rank 字符（A/K/Q/J/T/2-9）
    s1 = hole_cards[0][-1]  # 花色字符
    r2 = hole_cards[1][0]
    s2 = hole_cards[1][-1]
    suited = s1 == s2
    key = card_to_key(r1, r2, suited)
    return key in range_set


# ── 工具函数 ──────────────────────────────────────────

def classify_card_text(card_text: str):
    """'A♠' → ('A', 's')；'10♠' → ('T', 's')

    注意：识别模块输出 '10♠' 格式，内部用 'T' 表示 10。
    """
    if not card_text:
        return None
    card_text = card_text.strip()
    # 花色映射
    suit_map = {"♠": "s", "♥": "h", "♦": "d", "♣": "c"}

    if len(card_text) == 2:
        rank = card_text[0]
        suit = suit_map.get(card_text[-1], card_text[-1])
    elif len(card_text) == 3:
        if card_text[0] == "1" and card_text[1] == "0":
            rank = "T"
        else:
            rank = card_text[0]
        suit = suit_map.get(card_text[-1], card_text[-1])
    else:
        return None

    if rank in RANK_VALUES and suit in "shdc":
        return (rank, suit)
    return None

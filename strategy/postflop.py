"""
翻后策略 — 只覆盖最常见的翻后场景

场景覆盖（PRD v1：少量常见翻后场景）：
  1. C-bet 场景 — Hero 翻前加注 → 翻牌对手过牌 → Hero 是否该下注
  2. 被 C-bet 场景 — Hero 翻前跟注 → 翻牌对手下注 → Hero 是否该跟注
  3. Hero 翻前加注 → 翻牌 Hero 未击中 → 是否该过牌
"""

from typing import List

from recognizer.models import HandRecord, Street, ActionType, Action
from strategy.models import Suggestion, ErrorType, Confidence
from strategy.ranges import RANKS, RANK_VALUES


# ── 公共牌面分析 ──────────────────────────────────────

def _card_rank(card_str: str) -> str:
    """'K♠' → 'K'"""
    if not card_str:
        return ""
    return card_str[0]


def _community_ranks(community: list) -> List[str]:
    """['K♠', '7♦', '2♣'] → ['K', '7', '2']"""
    return [_card_rank(c) for c in community]


def _hero_ranks(hole_cards: tuple) -> tuple:
    """从 hole_cards 中提取 rank tuple"""
    if not hole_cards or len(hole_cards) < 2:
        return ("", "")
    return (_card_rank(hole_cards[0]), _card_rank(hole_cards[1]))


def _hero_cards_are_pair(hole_cards: tuple) -> bool:
    """Hero 底牌是否对子"""
    r1, r2 = _hero_ranks(hole_cards)
    return r1 == r2 and r1 != ""


def _hero_hits_top_pair(hole_cards: tuple, community: list) -> bool:
    """Hero 是否击中顶对（公共牌最大 rank 与 Hero 一张底牌匹配）"""
    hr = _hero_ranks(hole_cards)
    cr = _community_ranks(community)
    if not cr:
        return False
    max_comm_rank = max(cr, key=lambda r: RANK_VALUES.get(r, -1))
    return max_comm_rank in hr


def _hero_hits_overpair(hole_cards: tuple, community: list) -> bool:
    """Hero 是否超对（对子底牌 > 公共牌最大 rank）"""
    if not _hero_cards_are_pair(hole_cards):
        return False
    pair_rank = _card_rank(hole_cards[0])
    cr = _community_ranks(community)
    if not cr:
        return False
    max_comm = max(cr, key=lambda r: RANK_VALUES.get(r, -1))
    return RANK_VALUES.get(pair_rank, 0) > RANK_VALUES.get(max_comm, 0)


def _flop_texture(community: list) -> str:
    """判断翻牌纹理：dry / wet / very_wet"""
    ranks = _community_ranks(community)
    if len(ranks) < 3:
        return "unknown"

    rank_set = set(ranks)
    unique_ranks = len(rank_set)

    # 听牌可能性判断
    suited_count = max(
        sum(1 for c in community if c[-1] == s)
        for s in ["♠", "♥", "♦", "♣"]
    )

    if unique_ranks == 1:
        return "dry"          # KKK 牌面
    if unique_ranks == 2:
        if suited_count >= 2:
            return "wet"      # 对子+同花听牌可能
        return "dry"           # 两同色但无听牌
    # unique_ranks == 3
    is_straight_possible = any(
        (RANK_VALUES[ranks[i]] - RANK_VALUES[ranks[j]]) <= 4
        for i in range(3) for j in range(i + 1, 3)
    ) or (
        "A" in rank_set and any(
            RANK_VALUES.get(r, 0) <= 4
            for r in [r for r in ranks if r != "A"]
        )
    )
    if suited_count >= 3 or (suited_count >= 2 and is_straight_possible):
        return "very_wet"
    if is_straight_possible and suited_count >= 2:
        return "wet"
    return "dry"


def _hero_has_draw(hole_cards: tuple, community: list) -> bool:
    """简单判断 Hero 是否有听牌（仅基于 rank 关系，粗糙）"""
    # 更完整的听牌判断需要花色 + rank 组合分析
    # 这里做一个简化版
    hr = _hero_ranks(hole_cards)
    cr = _community_ranks(community)
    all_ranks = [hr[0], hr[1]] + cr

    # 同花听牌判断：Hero 与公共牌同色 >=2
    h_suits = [c[-1] for c in hole_cards if c]
    c_suits = [c[-1] for c in community if c]
    both = h_suits + c_suits
    if both and max(both.count(s) for s in set(both)) >= 4:
        return True

    # 顺子听牌：粗略判断
    if len(cr) >= 3:
        rv = sorted(RANK_VALUES.get(r, -1) for r in set(all_ranks) if r in RANK_VALUES)
        if len(rv) >= 4:
            max_gap = max(rv[i + 1] - rv[i] for i in range(len(rv) - 1))
            if max_gap == 1 and len(rv) >= 4:
                return True
            # 缺一张的顺子听牌
            if len(rv) >= 4 and abs(rv[0] - rv[-1]) <= 4:
                return True

    return False


# ── 翻后分析 ──────────────────────────────────────────

def analyze_postflop(hand: HandRecord) -> List[Suggestion]:
    """翻后分析主入口"""
    suggestions = []

    for street_name in ("flop", "turn", "river"):
        street = Street(street_name) if street_name != "flop" else Street.FLOP
        street_actions = hand.streets.get(street)
        if not street_actions or not street_actions.actions:
            continue

        for i, action in enumerate(street_actions.actions):
            if not action.is_hero:
                continue

            hero_action = action.action
            community = hand.community

            # 场景 1: C-bet — Hero 翻前加注，此街对手先过牌
            if hero_action == ActionType.CHECK:
                s = _check_cbet_scene(hand, street, i, community)
                if s:
                    suggestions.append(s)

            # 场景 2: C-bet 时 Hero 竟然弃牌
            elif hero_action == ActionType.FOLD:
                s = _fold_to_cbet(hand, street, i, community)
                if s:
                    suggestions.append(s)

            # 场景 3: Hero 跟注
            elif hero_action == ActionType.CALL:
                s = _call_cbet(hand, street, i, community)
                if s:
                    suggestions.append(s)

            # 场景 4: 下注
            elif hero_action == ActionType.BET:
                s = _hero_bet(hand, street, i, community)
                if s:
                    suggestions.append(s)

            break  # 只分析 Hero 该街的第一个动作

    return suggestions


def _was_preflop_raiser(hand: HandRecord) -> bool:
    """翻前 Hero 是否加注过"""
    pf = hand.streets.get(Street.PREFLOP)
    if not pf:
        return False
    return any(a.is_hero and a.action in (ActionType.BET, ActionType.RAISE) for a in pf.actions)


def _best_fold_hand_on_wet_board(hole_cards: tuple, community: list) -> bool:
    """在湿润牌面 Hero 未击中时建议弃牌"""
    if len(community) < 3:
        return False
    texture = _flop_texture(community)
    if texture == "very_wet" and not _hero_hits_top_pair(hole_cards, community):
        return True
    return False


def _check_cbet_scene(hand, street, i, community) -> Suggestion:
    """场景：Hero 翻前加注 → 翻牌对手过牌 → Hero 也过牌（未 c-bet）"""
    if street != Street.FLOP or not _was_preflop_raiser(hand):
        return None
    if len(community) < 3:
        return None

    hole = hand.hole_cards
    texture = _flop_texture(community)

    # 干燥牌面应当 c-bet
    if texture == "dry":
        return Suggestion(
            street="flop",
            action_index=i,
            problem="翻牌牌面干燥，作为翻前加注方应该持续下注",
            recommended="下注约 1/3 底池",
            reason="干燥牌面你的范围优势大，c-bet 迫使对手弃牌或跟注弱牌",
            error_type=ErrorType.CBET_NOT_ENOUGH,
            confidence=Confidence.MEDIUM,
        )
    # 湿润牌面，Hero 有牌时可下注
    if texture in ("wet", "very_wet"):
        if _hero_hits_top_pair(hole, community) or _hero_has_draw(hole, community):
            return Suggestion(
                street="flop",
                action_index=i,
                problem=f"虽然牌面较湿，但你有听牌/顶对，应下注半池",
                recommended="下注约 1/2 底池",
                reason="有摊牌价值或听牌时应持续攻击，过牌损失价值",
                error_type=ErrorType.MISSED_VALUE,
                confidence=Confidence.MEDIUM,
            )
    return None


def _fold_to_cbet(hand, street, i, community) -> Suggestion:
    """场景：Hero 面对 C-bet 弃牌（检查是否该弃）"""
    if street != Street.FLOP:
        return None
    if len(community) < 3:
        return None

    hole = hand.hole_cards
    # 如果有顶对/听牌却弃牌
    if _hero_hits_top_pair(hole, community) or _hero_has_draw(hole, community):
        return Suggestion(
            street="flop",
            action_index=i,
            problem="有顶对或听牌的情况下不应弃牌",
            recommended="跟注或加注",
            reason="弃牌使听牌价值为零，跟注看下一张的期望值更高",
            error_type=ErrorType.FOLDING_TOO_MUCH,
            confidence=Confidence.MEDIUM,
        )
    # 完全没碰到的干燥牌面且无听牌 → 弃牌正确，无建议
    return None


def _call_cbet(hand, street, i, community) -> Suggestion:
    """场景：Hero 翻前跟注 → 翻牌对手下注 → Hero 跟注"""
    if len(community) < 3:
        return None

    hole = hand.hole_cards
    texture = _flop_texture(community)

    # 非常湿润的牌面，Hero 除底牌对外什么都没有
    if texture == "very_wet":
        if not _hero_hits_top_pair(hole, community) and not _hero_has_draw(hole, community):
            return Suggestion(
                street="flop",
                action_index=i,
                problem="牌面非常湿润，且你没有任何听牌，被 c-bet 时应弃牌",
                recommended="弃牌",
                reason="在湿润牌面用空气牌跟注，转牌河牌很难实现胜率",
                error_type=ErrorType.CALLING_TOO_LOOSE,
                confidence=Confidence.MEDIUM,
            )
    return None


def _hero_bet(hand, street, i, community) -> Suggestion:
    """场景：Hero 主动下注（非 c-bet）"""
    if street != Street.FLOP:
        return None
    if len(community) < 3:
        return None

    hole = hand.hole_cards
    texture = _flop_texture(community)

    # 在干燥牌面过度游戏
    if texture == "dry":
        if not _hero_hits_top_pair(hole, community) and not _hero_cards_are_pair(hole):
            return Suggestion(
                street="flop",
                action_index=i,
                problem="在干燥牌面没有顶对/对子时不应下注",
                recommended="过牌，看免费牌",
                reason="干燥牌面中了就是中了，没中可能面对对手的加注难以继续",
                error_type=ErrorType.OVERPLAYING,
                confidence=Confidence.MEDIUM,
            )
    return None

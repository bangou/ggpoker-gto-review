"""
翻前策略 — 基于 Hero 位置、底牌、前面对手的动作判断是否犯错
"""

from typing import List

from recognizer.models import HandRecord, Street, ActionType
from strategy.models import Suggestion, ErrorType
from strategy.ranges import (
    get_rfi_range, get_call_range, get_threebet_range,
    get_call_vs_threebet_range, hand_in_range, POSITIONS,
)


def hero_hand_key(hand: HandRecord) -> str:
    """将 hole_cards 转换为 'AKs' 这种 key，用于范围查询"""
    c1, c2 = hand.hole_cards
    if not c1 or not c2:
        return ""
    from strategy.ranges import classify_card_text, card_to_key
    a = classify_card_text(c1)
    b = classify_card_text(c2)
    if not a or not b:
        return ""
    r1, s1 = a
    r2, s2 = b
    suited = s1 == s2
    return card_to_key(r1, r2, suited)


def preflop_action_name(action_type: ActionType) -> str:
    mapping = {
        ActionType.FOLD: "弃牌",
        ActionType.CHECK: "过牌",
        ActionType.CALL: "跟注",
        ActionType.BET: "加注",
        ActionType.RAISE: "再加注",
        ActionType.ALLIN: "全下",
    }
    return mapping.get(action_type, str(action_type))


def analyze_preflop(hand: HandRecord) -> List[Suggestion]:
    """
    翻前分析主入口

    场景树：
      1. 前面所有人都弃牌 → Hero 是不是该 RFI？
      2. 有人加注(2-3BB) → Hero 该跟注/3bet 还是弃牌？
      3. 有人 3bet → Hero 该继续还是弃牌？
    """
    suggestions = []
    position = hand.hero_position
    if position not in POSITIONS:
        return suggestions

    pf = hand.streets.get(Street.PREFLOP)
    if not pf or not pf.actions:
        return suggestions

    hand_key = hero_hand_key(hand)
    if not hand_key:
        return suggestions

    for i, action in enumerate(pf.actions):
        if not action.is_hero:
            continue

        # 判断 Hero 动作类型
        hero_action = action.action

        # 场景 1: 前面所有人弃牌 → Hero 该 RFI
        if hero_action == ActionType.FOLD:
            # 查 RFI 范围
            rfi_range = get_rfi_range(position)
            if hand_key in rfi_range:
                suggestions.append(Suggestion(
                    street="preflop",
                    action_index=i,
                    problem=f"在 {position} 位置 {hand_key} 是标准开局牌，不应弃牌",
                    recommended=f"加注到 2.5BB 开局",
                    reason=f"{position} 位置 {hand_key} 在 RFI 范围内，弃牌损失价值",
                    error_type=ErrorType.FOLDING_TOO_MUCH,
                ))
            return suggestions  # Hero 弃牌后不再有动作

        # 场景 2: Hero 加注（RFI 或 3bet）
        elif hero_action in (ActionType.BET, ActionType.RAISE):
            # 判断是否是 RFI（前面都是弃牌）
            prev_actions = pf.actions[:i]
            facing_raise = any(a.action in (ActionType.BET, ActionType.RAISE, ActionType.CALL) for a in prev_actions)
            facing_threebet = any(
                a.action in (ActionType.RAISE, ActionType.ALLIN) for a in prev_actions
            )

            if not facing_raise:
                # RFI 场景
                rfi_range = get_rfi_range(position)
                if hand_key not in rfi_range:
                    suggestions.append(Suggestion(
                        street="preflop",
                        action_index=i,
                        problem=f"在 {position} 位置 {hand_key} 不应加注开局",
                        recommended="弃牌",
                        reason=f"{position} 位置 {hand_key} 不在开局范围内，强行入池长期 EV 为负",
                        error_type=ErrorType.BAD_POSITION_PLAY,
                    ))
            elif facing_threebet:
                # 面对 3bet 的继续范围
                vs3bet_range = get_call_vs_threebet_range(position)
                # Hero 做了 4bet？只检查范围合理性
                threebet_range = get_threebet_range(position)
                if hand_key not in threebet_range and hand_key not in vs3bet_range:
                    suggestions.append(Suggestion(
                        street="preflop",
                        action_index=i,
                        problem=f"面对 3bet 时 {hand_key} 在 {position} 位不应再加注",
                        recommended="弃牌或跟注",
                        reason=f"面对 3bet 时 {position} 位的继续范围是 {_range_summary(vs3bet_range)}，{hand_key} 不在其中",
                        error_type=ErrorType.OVERPLAYING,
                    ))
            else:
                # 反加注（3bet）场景
                threebet_range = get_threebet_range(position)
                if hand_key not in threebet_range:
                    suggestions.append(Suggestion(
                        street="preflop",
                        action_index=i,
                        problem=f"面对加注时 {hand_key} 在 {position} 位不应 3bet",
                        recommended="跟注或弃牌",
                        reason=f"在 {position} 位 {hand_key} 不在 3bet 范围内，加注价值不足",
                        error_type=ErrorType.THREEBET_NOT_ENOUGH,
                    ))

        # 场景 3: Hero 跟注
        elif hero_action == ActionType.CALL:
            prev_actions = pf.actions[:i]
            facing_raise = any(a.action in (ActionType.BET, ActionType.RAISE) for a in prev_actions)

            if facing_raise:
                # 前面有人加注，Hero 跟注
                call_range = get_call_range(position)
                if hand_key not in call_range:
                    suggestions.append(Suggestion(
                        street="preflop",
                        action_index=i,
                        problem=f"在 {position} 位面对加注不应跟注 {hand_key}",
                        recommended="弃牌（或 3bet 如果范围支持）",
                        reason=f"{hand_key} 在 {position} 位的跟注范围外，跟注长期损失 BB",
                        error_type=ErrorType.CALLING_TOO_LOOSE,
                    ))
            else:
                # 没人加注但 Hero 跟注（跛入）
                rfi_range = get_rfi_range(position)
                if hand_key in rfi_range:
                    suggestions.append(Suggestion(
                        street="preflop",
                        action_index=i,
                        problem=f"{hand_key} 在 {position} 位应加注开局，不应跛入",
                        recommended="加注到 2.5BB",
                        reason="跛入（limping）降低翻前侵略性，应改用标准加注开局",
                        error_type=ErrorType.MISSED_VALUE,
                    ))
                else:
                    suggestions.append(Suggestion(
                        street="preflop",
                        action_index=i,
                        problem=f"在 {position} 位 {hand_key} 不应入池",
                        recommended="弃牌",
                        reason=f"{hand_key} 在 {position} 位不在可玩范围内，长期入池必定亏钱",
                        error_type=ErrorType.BAD_POSITION_PLAY,
                    ))

        break  # 处理完 Hero 的第一个动作就行

    return suggestions


def _range_summary(range_set) -> str:
    """返回范围的简短文字说明"""
    if "AA" in range_set:
        return "AA/KK"
    if "KK" in range_set:
        return "JJ+/AK"
    if "JJ" in range_set:
        return "TT+/AQ+"
    if "TT" in range_set:
        return "99+/AJ+"
    return "标准范围"

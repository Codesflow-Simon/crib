"""Scoring logic for cribbage game."""

from typing import List, Set, Tuple
from game_engine.card import Card, Rank
from game_engine.hand import Hand


def score_pegging(played_cards: List[Card], running_total: int) -> Tuple[int, str]:
    """
    Score during pegging phase.
    
    Returns:
        Tuple of (points scored, description of scoring)
    """
    # Before proceeding, assert that the sum of pegging values matches running_total if played_cards is non-empty
    if played_cards:
        pegging_sum = sum(card.rank.value for card in played_cards)
        if pegging_sum != running_total:
            raise ValueError(
                f"Inconsistent pegging: sum of card values ({pegging_sum}) "
                f"does not match running_total ({running_total})"
            )


    if not played_cards:
        return (0, "")
    
    points = 0
    descriptions = []
    
    # Check for 15 or 31
    if running_total == 15:
        points += 2
        descriptions.append("Fifteen (2)")
    elif running_total == 31:
        points += 2
        descriptions.append("Thirty-one (2)")
    
    # Need at least 2 cards for pairs/runs
    if len(played_cards) < 2:
        description = "; ".join(descriptions) if descriptions else ""
        return (points, description)
    
    # Check for pairs (last 2, 3, or 4 cards are same rank)
    last_card = played_cards[-1]
    count_same_rank = sum(1 for c in reversed(played_cards) if c.rank == last_card.rank)
    
    if count_same_rank >= 2:
        if count_same_rank == 2:
            points += 2
            descriptions.append("Pair (2)")
        elif count_same_rank == 3:
            points += 6
            descriptions.append("Pair royal (6)")
        elif count_same_rank == 4:
            points += 12
            descriptions.append("Double pair royal (12)")
    
    # Check for runs (consecutive ranks in last 3+ cards)
    if len(played_cards) >= 3:
        # Check all possible runs ending with last card
        max_run_length = min(len(played_cards), 7)  # Max 7 card run
        for run_length in range(max_run_length, 2, -1):
            if len(played_cards) >= run_length:
                last_n = played_cards[-run_length:]
                if _is_run(last_n):
                    points += run_length
                    descriptions.append(f"Run of {run_length} ({run_length})")
                    break  # Only count longest run
    
    description = "; ".join(descriptions) if descriptions else ""
    return (points, description)


def score_hand(hand: Hand, cut_card: Card, is_crib: bool = False) -> Tuple[int, str]:
    """
    Score a hand (or crib) with the cut card.
    
    Args:
        hand: The hand to score
        cut_card: The cut card
        is_crib: True if scoring the crib (flushes must be all 5 cards)
    
    Returns:
        Tuple of (total points, detailed description)
    """
    # Combine hand and cut card for scoring
    all_cards = hand | Hand([cut_card])
    cards_list = all_cards.to_list()
    
    total_points = 0
    descriptions = []
    
    # Score pairs
    pair_points = _score_pairs(cards_list)
    if pair_points > 0:
        total_points += pair_points
        descriptions.append(f"Pairs: {pair_points}")
    
    # Score runs
    run_points = _score_runs(cards_list)
    if run_points > 0:
        total_points += run_points
        descriptions.append(f"Runs: {run_points}")
    
    # Score 15s
    fifteen_points = _score_fifteens(cards_list)
    if fifteen_points > 0:
        total_points += fifteen_points
        descriptions.append(f"Fifteens: {fifteen_points}")
    
    # Score flush
    flush_points = _score_flush(hand, cut_card, is_crib)
    if flush_points > 0:
        total_points += flush_points
        descriptions.append(f"Flush: {flush_points}")
    
    # Score nobs (jack of same suit as cut card)
    nobs_points = _score_nobs(hand, cut_card)
    if nobs_points > 0:
        total_points += nobs_points
        descriptions.append(f"Nobs: {nobs_points}")
    
    description = "; ".join(descriptions) if descriptions else "No points"
    return (total_points, description)


def _score_pairs(cards: List[Card]) -> int:
    """Score pairs in a hand."""
    points = 0
    # Count cards by rank
    rank_counts: dict = {}
    for card in cards:
        rank = card.rank
        rank_counts[rank] = rank_counts.get(rank, 0) + 1
    
    # Score pairs
    for rank, count in rank_counts.items():
        if count == 2:
            points += 2
        elif count == 3:
            points += 6  # Three of a kind = 3 pairs
        elif count == 4:
            points += 12  # Four of a kind = 6 pairs
    
    return points


def _score_runs(cards: List[Card]) -> int:
    """Score runs in a hand."""
    if len(cards) < 3:
        return 0
    
    # Find all runs of length 3, 4, or 5
    runs = _find_all_runs(cards)
    
    if not runs:
        return 0
    
    # Discard any run that is a subset of another run
    # Convert each run to a set of Card objects
    run_sets = [set(run) for run in runs]
    non_sub_runs = []
    for i, s in enumerate(run_sets):
        # Keep s only if there is no other run t (with t != s) such that s < t
        if not any(s < t for j, t in enumerate(run_sets) if i != j):
            non_sub_runs.append(runs[i])
    
    if not non_sub_runs:
        return 0
    # Sum the total cards in all distinct runs
    total_run_cards = sum(len(run) for run in non_sub_runs)
    return total_run_cards


def _find_all_runs(cards: List[Card]) -> List[List[Card]]:
    """Find all possible runs in the cards."""
    runs = []

    # Take all possible combinations of 3, 4, 5 cards from the five cards,
    # and test each subset for a run. If it is, add to the runs list.

    from itertools import combinations

    n = len(cards)
    if n < 3:
        return runs  # no runs possible

    for size in [3, 4, 5]:
        if n >= size:
            for subset in combinations(cards, size):
                subset = list(subset)
                if _is_run(subset):
                    runs.append(subset)

    return runs


def _is_run(cards: List[Card]) -> bool:
    """Check if cards form a run (consecutive ranks)."""
    if len(cards) < 2:
        return False
    
    sorted_cards = sorted(cards, key=lambda c: c.rank.rank)
    for i in range(1, len(sorted_cards)):
        if sorted_cards[i].rank.rank != sorted_cards[i-1].rank.rank + 1:
            return False
    return True


def _score_fifteens(cards: List[Card]) -> int:
    """Score combinations that sum to 15 (worth 2 points each)."""
    points = 0
    
    # Generate all possible combinations (2 to 5 cards)
    for combo_size in range(2, min(len(cards) + 1, 6)):
        for combo in _generate_combinations(cards, combo_size):
            total = sum(card.value for card in combo)
            if total == 15:
                points += 2
    
    return points


def _score_flush(hand: Hand, cut_card: Card, is_crib: bool) -> int:
    """Score flush (4 or 5 cards of same suit)."""
    if len(hand) < 4:
        return 0
    
    # Count suits in hand
    suit_counts: dict = {}
    for card in hand:
        suit = card.suit
        suit_counts[suit] = suit_counts.get(suit, 0) + 1
    
    # Find suits with at least 4 cards
    flush_suits = [suit for suit, count in suit_counts.items() if count >= 4]
    
    if not flush_suits:
        return 0
    
    # Check if cut card matches (for 5-card flush)
    flush_suit = flush_suits[0]
    if cut_card.suit == flush_suit and len(hand) >= 4:
        # 5-card flush
        if is_crib:
            # Crib requires all 5 cards
            if suit_counts[flush_suit] == 4:
                return 5
        else:
            # Hand scores 5 if all 5 match
            if suit_counts[flush_suit] == 4:
                return 5
    
    # 4-card flush in hand (only if cut doesn't match)
    if cut_card.suit != flush_suit and suit_counts[flush_suit] == 4:
        if not is_crib:  # Hand can score 4-card flush, crib cannot
            return 4
    
    return 0


def _score_nobs(hand: Hand, cut_card: Card) -> int:
    """Score nobs (jack of same suit as cut card) - 1 point."""
    for card in hand:
        if card.rank == Rank.JACK and card.suit == cut_card.suit:
            return 1
    return 0


def _generate_combinations(cards: List[Card], size: int) -> List[List[Card]]:
    """Generate all combinations of cards of given size."""
    if size == 0:
        return [[]]
    if not cards:
        return []
    
    combinations = []
    for i in range(len(cards)):
        card = cards[i]
        remaining = cards[i+1:]
        for combo in _generate_combinations(remaining, size - 1):
            combinations.append([card] + combo)
    
    return combinations

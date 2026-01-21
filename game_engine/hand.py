"""Hand class representing a collection of cards with set operations."""

from typing import Iterable, Set, Iterator, Optional
from game_engine.card import Card


class Hand:
    """Represents a hand of cards with set operations."""

    def __init__(self, cards: Optional[Iterable[Card]] = None):
        """Initialize a hand with cards (default empty)."""
        self._cards: Set[Card] = set(cards) if cards else set()

    def __len__(self) -> int:
        """Return the number of cards in the hand."""
        return len(self._cards)

    def __iter__(self) -> Iterator[Card]:
        """Iterate over cards in the hand."""
        return iter(self._cards)

    def __contains__(self, card: Card) -> bool:
        """Check if a card is in the hand."""
        return card in self._cards

    def __str__(self) -> str:
        """Return string representation of hand."""
        sorted_cards = sorted(self._cards)
        return " ".join(str(card) for card in sorted_cards)

    def __repr__(self) -> str:
        """Return detailed string representation."""
        return f"Hand({list(self._cards)})"

    def __eq__(self, other: object) -> bool:
        """Check equality based on card set."""
        if not isinstance(other, Hand):
            return NotImplemented
        return self._cards == other._cards

    def __hash__(self) -> int:
        """Make hand hashable (using frozenset of cards)."""
        return hash(frozenset(self._cards))

    # Set operations
    def __or__(self, other: 'Hand') -> 'Hand':
        """Union operator: combine two hands (|)."""
        return Hand(self._cards | other._cards)

    def union(self, other: 'Hand') -> 'Hand':
        """Return union of this hand and another."""
        return self | other

    def __and__(self, other: 'Hand') -> 'Hand':
        """Intersection operator: find common cards (&)."""
        return Hand(self._cards & other._cards)

    def intersection(self, other: 'Hand') -> 'Hand':
        """Return intersection of this hand and another."""
        return self & other

    def __sub__(self, other: 'Hand') -> 'Hand':
        """Difference operator: cards in this hand but not in other (-)."""
        return Hand(self._cards - other._cards)

    def difference(self, other: 'Hand') -> 'Hand':
        """Return difference of this hand and another."""
        return self - other

    def __xor__(self, other: 'Hand') -> 'Hand':
        """Symmetric difference operator (^)."""
        return Hand(self._cards ^ other._cards)

    def symmetric_difference(self, other: 'Hand') -> 'Hand':
        """Return symmetric difference of this hand and another."""
        return self ^ other

    def complement(self, full_set: 'Hand') -> 'Hand':
        """Return complement: cards in full_set but not in this hand."""
        return full_set - self

    def add(self, card: Card) -> None:
        """Add a card to the hand."""
        self._cards.add(card)

    def remove(self, card: Card) -> None:
        """Remove a card from the hand."""
        self._cards.remove(card)

    def discard(self, card: Card) -> None:
        """Remove a card from the hand if present (no error if missing)."""
        self._cards.discard(card)

    def copy(self) -> 'Hand':
        """Return a shallow copy of the hand."""
        return Hand(self._cards.copy())

    def is_subset(self, other: 'Hand') -> bool:
        """Check if this hand is a subset of another."""
        return self._cards.issubset(other._cards)

    def is_superset(self, other: 'Hand') -> bool:
        """Check if this hand is a superset of another."""
        return self._cards.issuperset(other._cards)

    def is_disjoint(self, other: 'Hand') -> bool:
        """Check if this hand has no cards in common with another."""
        return self._cards.isdisjoint(other._cards)

    def clear(self) -> None:
        """Remove all cards from the hand."""
        self._cards.clear()

    def get_cards(self) -> Set[Card]:
        """Return the underlying set of cards (read-only view)."""
        return self._cards.copy()

    def to_list(self) -> list[Card]:
        """Return a sorted list of cards."""
        return sorted(self._cards)

    @classmethod
    def from_string_list(cls, string_list: list[str]) -> 'Hand':
        """
        Construct a Hand from a list of card strings (e.g., ['AH', 'KD', '10C']).
        Assumes each string consists of rank followed by suit (case-insensitive).
        Handles both single-character ranks (A, 2-9, J, Q, K) and two-character ranks (10).
        Examples: 'AS', 'TH', '7D', '10C'.
        """
        from game_engine.card import Card

        cards = []
        for card_str in string_list:
            # Use Card.from_string which already handles parsing correctly, including "10"
            card = Card.from_string(card_str)
            cards.append(card)
        return cls(cards)

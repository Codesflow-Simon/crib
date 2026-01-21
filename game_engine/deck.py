"""Deck of cards for cribbage game."""

import random
from typing import Optional
from game_engine.card import Card, Suit, Rank
from game_engine.hand import Hand


class Deck:
    """Standard 52-card deck."""

    def __init__(self):
        """Initialize a full deck of 52 cards."""
        self._cards: list[Card] = []
        self._initialize_deck()

    def _initialize_deck(self) -> None:
        """Create all 52 cards in the deck."""
        self._cards = []
        for suit in Suit:
            for rank in Rank:
                self._cards.append(Card(suit, rank))

    def set_deck_with_hand(self, hand: Hand) -> None:
        """Set the deck to contain only the cards from the provided hand. Used in testing to set the deck to a specific hand."""
        self._cards = hand.to_list()

    def move_card_to_top(self, card: Card) -> None:
        """Move a card to the top of the deck. Used in testing to move a card to the top of the deck."""
        self._cards.remove(card)
        self._cards.insert(0, card)

    def shuffle(self) -> None:
        """Shuffle the deck."""
        random.shuffle(self._cards)

    def deal(self, num_cards: int) -> Hand:
        """Deal a specified number of cards and return as Hand."""
        if num_cards > len(self._cards):
            raise ValueError(f"Cannot deal {num_cards} cards, only {len(self._cards)} remaining")
        
        dealt = Hand(self._cards[:num_cards])
        self._cards = self._cards[num_cards:]
        return dealt

    def cut(self) -> Optional[Card]:
        """Cut the deck and return the top card (None if deck is empty)."""
        if not self._cards:
            return None
        return self._cards.pop(0)

    def draw(self) -> Optional[Card]:
        """Draw a single card from the top (None if deck is empty)."""
        if not self._cards:
            return None
        return self._cards.pop(0)

    def size(self) -> int:
        """Return the number of cards remaining in the deck."""
        return len(self._cards)

    def __len__(self) -> int:
        """Return the number of cards remaining in the deck."""
        return len(self._cards)

    def is_empty(self) -> bool:
        """Check if the deck is empty."""
        return len(self._cards) == 0

    def get_full_deck_as_hand(self) -> Hand:
        """Return all 52 cards as a Hand (for complement operations)."""
        # Create a new deck to get all cards without modifying this one
        all_cards = []
        for suit in Suit:
            for rank in Rank:
                all_cards.append(Card(suit, rank))
        return Hand(all_cards)

    def reset(self) -> None:
        """Reset the deck to a full 52-card deck (not shuffled)."""
        self._initialize_deck()

    def reset_and_shuffle(self) -> None:
        """Reset the deck to a full 52-card deck and shuffle."""
        self.reset()
        self.shuffle()

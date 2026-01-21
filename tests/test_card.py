"""Tests for card module."""

import pytest
from game_engine.card import Card, Suit, Rank


class TestCard:
    """Test cases for Card class."""
    
    def test_card_round_trip_conversion(self):
        """Test converting a card to string and back."""
        # Test various cards
        test_cases = [
            (Card(Suit.HEARTS, Rank.ACE), "AH"),
            (Card(Suit.DIAMONDS, Rank.TEN), "10D"),
            (Card(Suit.CLUBS, Rank.JACK), "JC"),
            (Card(Suit.SPADES, Rank.QUEEN), "QS"),
            (Card(Suit.HEARTS, Rank.KING), "KH"),
            (Card(Suit.DIAMONDS, Rank.FIVE), "5D"),
        ]
        
        for original_card, expected_string in test_cases:
            # Convert card to string
            card_string = str(original_card)
            assert card_string == expected_string
            
            # Convert string back to card
            restored_card = Card.from_string(card_string)
            
            # Verify the round trip
            assert restored_card == original_card
            assert restored_card.suit == original_card.suit
            assert restored_card.rank == original_card.rank

    def test_bad_string_conversion(self):
        """Test converting a bad string to a card."""
        with pytest.raises(ValueError):
            Card.from_string("11H")
        with pytest.raises(ValueError):
            Card.from_string("10X")
        with pytest.raises(ValueError):
            Card.from_string("")
        with pytest.raises(ValueError):
            Card.from_string("10")


class TestSuit:
    """Test cases for Suit enum."""
    pass


class TestRank:
    """Test cases for Rank enum."""
    pass

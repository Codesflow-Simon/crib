"""Tests for game_engine module."""

import pytest
from game_engine.game_engine import GameEngine
from game_engine.game_state import GamePhase, GameState
from game_engine.card import Card, Suit, Rank
from game_engine.hand import Hand
from tests.conftest import MockAgent, MockUI


class TestGameEngine:
    """Test cases for GameEngine class."""
    pass


class TestPeggingGo:    
    def test_sample_turn(self, mock_ui):
        """Test a sample turn of pegging."""
        player_0 = MockAgent("Player 0")
        player_1 = MockAgent("Player 1")
        game_engine = GameEngine(player_0, player_1, mock_ui)
        player_0_hand = Hand.from_string_list(["AD", "JC", "JH", "JD", "10H", "KH"])
        player_1_hand = Hand.from_string_list(["2C", "3H", "QS", "7S", "5H", "6H"])

        player_0.discard_sequence = [[Card.from_string("AD"), Card.from_string("KH")]]
        player_1.discard_sequence = [[Card.from_string("6H"), Card.from_string("7S")]]
        player_0.play_sequence = [Card.from_string("JD"), Card.from_string("10H")]
        player_1.play_sequence = [Card.from_string("5H"), Card.from_string("3H"), Card.from_string("2C")]
        # Play:
        # Player 0 plays JD, 10 (0 point)
        # Player 1 plays 5H, 15 (2 points)
        # Player 0 plays 10H, 25 (0 points)
        # Player 0 go
        # Player 1 plays 3H, 28 (0 points)
        # Player 1 plays 2C, 30 (go) (1 point)

        # Use Hand set operations to find all remaining cards not in either player's hand
        all_cards = Hand([Card(suit, rank) for suit in Suit for rank in Rank])
        cards_in_hands = player_0_hand | player_1_hand
        remaining_cards = all_cards - cards_in_hands  # Complement: cards NOT in hands

        # Create a Deck with the remaining cards and put 4D on top
        from game_engine.deck import Deck
        game_engine.deck = Deck()
        game_engine.deck.set_deck_with_hand(remaining_cards)
        game_engine.deck.move_card_to_top(Card.from_string("4D"))

        # Set up the game state with player hands
        game_engine.state.phase = GamePhase.DISCARD
        game_engine.state.player_0_hand = player_0_hand.copy()
        game_engine.state.player_1_hand = player_1_hand.copy()
        
        game_engine._discard_phase()

        # Discard tests
        # Test that the crib contains the union of the discards
        expected_crib = Hand.from_string_list(["AD", "KH", "6H", "7S"])
        assert isinstance(game_engine.state.crib, Hand)
        assert game_engine.state.crib == expected_crib

        game_engine.state.phase = GamePhase.CUT
        game_engine._cut_phase()

        # Cut tests
        assert game_engine.state.cut_card == Card.from_string("4D")

        game_engine.state.phase = GamePhase.PEGGING
        game_engine._pegging_phase()

        # Pegging tests
        assert game_engine.state.pegging_total == 30
        assert game_engine.state.pegging_cards == [Card.from_string("JD"), Card.from_string("5H"), Card.from_string("10H"), Card.from_string("3H"), Card.from_string("2C")]
        assert game_engine.state.last_pegging_player == 1
        assert game_engine.state.current_player == 0
        assert game_engine.state.player_0_score == 0
        assert game_engine.state.player_1_score == 3
        assert game_engine.state.player_0_pegs == 0
        assert game_engine.state.player_1_pegs == 3

        # Pegging tests
        game_engine.state.phase = GamePhase.SHOW
        # Reset hands to simulate a fresh state for the SHOW phase.
        # Restore original hands, remove the crib cards

        game_engine.state.player_0_hand = player_0_hand - game_engine.state.crib
        game_engine.state.player_1_hand = player_1_hand - game_engine.state.crib
        
        game_engine._show_phase()
        assert game_engine.state.player_0_show_score == 7
        assert game_engine.crib_points == 2
        assert game_engine.state.player_1_show_score == 8
        assert game_engine.state.player_0_score == 9
        assert game_engine.state.player_1_score == 11
        assert game_engine.state.player_0_pegs == 0
        assert game_engine.state.player_1_pegs == 3

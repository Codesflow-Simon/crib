"""Pytest configuration and shared fixtures."""

import pytest
from typing import List, Optional
from game_engine.card import Card, Suit, Rank
from game_engine.hand import Hand
from game_engine.deck import Deck
from game_engine.game_state import GameState, GamePhase
from game_engine.agent_interface import AgentInterface
from ui.ui import UI


@pytest.fixture
def sample_card():
    """Create a sample card for testing."""
    return Card(Suit.HEARTS, Rank.ACE)


@pytest.fixture
def sample_hand():
    """Create a sample hand for testing."""
    cards = [
        Card(Suit.HEARTS, Rank.ACE),
        Card(Suit.DIAMONDS, Rank.TWO),
        Card(Suit.CLUBS, Rank.THREE),
        Card(Suit.SPADES, Rank.FOUR),
    ]
    return Hand(cards)


@pytest.fixture
def full_deck():
    """Create a full shuffled deck for testing."""
    deck = Deck()
    deck.shuffle()
    return deck


@pytest.fixture
def empty_game_state():
    """Create an empty game state for testing."""
    return GameState()


@pytest.fixture
def initial_game_state():
    """Create an initial game state (after deal) for testing."""
    deck = Deck()
    deck.shuffle()
    state = GameState(phase=GamePhase.DISCARD)
    state.player_0_hand = deck.deal(6)
    state.player_1_hand = deck.deal(6)
    return state


class MockAgent(AgentInterface):
    """Mock agent that can be configured to play specific cards or pass."""
    
    def __init__(self, name: str):
        self._name = name
        self.discard_sequence: List[List[Card]] = []  # List of discard lists to return
        self.play_sequence: List[Optional[Card]] = []  # List of cards to play (None = go)
        self.discard_index = 0
        self.play_index = 0
        self.discard_calls: List[tuple] = []  # Track discard calls
        self.play_calls: List[tuple] = []  # Track play calls
    
    def get_name(self) -> str:
        return self._name
    
    def discard_cards(self, hand: List[Card], num_to_discard: int, game_state: GameState) -> List[Card]:
        """Return the next discard from the sequence."""
        self.discard_calls.append((hand.copy(), num_to_discard, game_state))
        if self.discard_index < len(self.discard_sequence):
            result = self.discard_sequence[self.discard_index]
            self.discard_index += 1
            return result
        # Default: discard first N cards
        return hand[:num_to_discard]
    
    def play_card(self, hand: List[Card], game_state: GameState) -> Optional[Card]:
        """Return the next play from the sequence (None = go)."""
        self.play_calls.append((hand.copy(), game_state))
        if self.play_index < len(self.play_sequence):
            result = self.play_sequence[self.play_index]
            self.play_index += 1
            return result
        # Default: play first valid card, or None if none valid
        pegging_total = game_state.pegging_total if game_state else 0
        for card in hand:
            if pegging_total + card.value <= 31:
                return card
        return None
    
    def get_game_state(self) -> Optional[GameState]:
        return None


class MockUI(UI):
    """Mock UI that captures calls for testing."""
    
    def __init__(self):
        self.messages: List[str] = []
        self.pegging_results: List[tuple] = []  # (card, points, description, total)
        self.game_states: List[GameState] = []
        self.hands_shown: List[tuple] = []  # (hand, player_name)
        self.scores_shown: List[tuple] = []  # (score0, score1, name0, name1)
        self.user_inputs: List[str] = []
        self.input_index = 0
        self.input_sequence: List[str] = []
    
    def display_game_state(self, game_state: GameState) -> None:
        self.game_states.append(game_state)
    
    def display_message(self, message: str) -> None:
        self.messages.append(message)
    
    def display_pegging_result(self, card_played: Optional[Card], points: int, description: str, pegging_total: int) -> None:
        self.pegging_results.append((card_played, points, description, pegging_total))
    
    def get_user_input(self) -> str:
        if self.input_index < len(self.input_sequence):
            result = self.input_sequence[self.input_index]
            self.input_index += 1
            return result
        return ""
    
    def display_hand(self, hand: List[Card], player_name: str) -> None:
        self.hands_shown.append((hand.copy(), player_name))
    
    def display_score(self, player_0_score: int, player_1_score: int, player_0_name: str = "Player 0", player_1_name: str = "Player 1") -> None:
        self.scores_shown.append((player_0_score, player_1_score, player_0_name, player_1_name))
    
    def count_go_messages(self) -> int:
        """Count the number of go messages displayed."""
        go_count = 0
        for card, points, description, total in self.pegging_results:
            if card is None and description == "Go":
                go_count += 1
        for message in self.messages:
            if "Go:" in message:
                go_count += 1
        return go_count
    
    def get_go_results(self) -> List[tuple]:
        """Get all pegging results where a go occurred (card is None)."""
        return [r for r in self.pegging_results if r[0] is None]
    
    def get_go_count(self) -> int:
        """Get the count of go's during pegging."""
        return len(self.get_go_results())


@pytest.fixture
def mock_agent():
    """Create a mock agent for testing."""
    return MockAgent("MockAgent")


@pytest.fixture
def mock_ui():
    """Create a mock UI for testing."""
    return MockUI()

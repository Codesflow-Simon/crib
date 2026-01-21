"""Abstract UI base class."""

from abc import ABC, abstractmethod
from typing import List, Optional
from game_engine.card import Card
from game_engine.game_state import GameState


class UI(ABC):
    """Abstract base class for user interfaces."""
    
    @abstractmethod
    def display_game_state(self, game_state: GameState) -> None:
        """Display the current game state."""
        pass
    
    @abstractmethod
    def display_message(self, message: str) -> None:
        """Display a message to the user."""
        pass

    @abstractmethod
    def display_pegging_result(self, card_played: Card, points: int, description: str, pegging_total: int) -> None:
        """Display the pegging result."""
        pass
    
    @abstractmethod
    def get_user_input(self) -> str:
        """Get user input (returns string)."""
        pass
    
    @abstractmethod
    def display_hand(self, hand: List[Card], player_name: str) -> None:
        """Display a player's hand."""
        pass
    
    @abstractmethod
    def display_score(self, player_0_score: int, player_1_score: int, player_0_name: str = "Player 0", player_1_name: str = "Player 1") -> None:
        """Display current scores."""
        pass

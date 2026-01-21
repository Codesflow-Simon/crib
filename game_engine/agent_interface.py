"""Abstract interface for game agents."""

from abc import ABC, abstractmethod
from typing import List, Optional
from game_engine.card import Card
from game_engine.game_state import GameState


class AgentInterface(ABC):
    """Abstract base class defining the interface for all game agents."""

    @abstractmethod
    def discard_cards(self, hand: List[Card], num_to_discard: int, game_state: GameState) -> List[Card]:
        """
        Request agent to discard cards from hand.
        
        Args:
            hand: Current hand of cards
            num_to_discard: Number of cards to discard
            game_state: Current game state
        
        Returns:
            List of cards to discard
        """
        pass

    @abstractmethod
    def play_card(self, hand: List[Card], game_state: GameState) -> Optional[Card]:
        """
        Request agent to play a card during pegging.
        
        Args:
            hand: Current hand of cards
            game_state: Current game state
        
        Returns:
            Card to play, or None if agent cannot play (go)
        """
        pass

    @abstractmethod
    def get_game_state(self) -> Optional[GameState]:
        """
        Get the standard game state description for AI agents.
        
        Returns:
            Current game state, or None if not applicable
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Get the name/identifier of this agent."""
        pass

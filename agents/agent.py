"""Abstract base class for game agents."""

from typing import Optional, List
from abc import ABC
from game_engine.agent_interface import AgentInterface
from game_engine.game_state import GameState
from game_engine.card import Card


class Agent(AgentInterface, ABC):
    """Abstract base class for all game agents."""
    
    def __init__(self, name: str):
        """Initialize agent with a name."""
        self._name = name
        self._game_state: Optional[GameState] = None
    
    def get_name(self) -> str:
        """Get the name/identifier of this agent."""
        return self._name
    
    def get_game_state(self) -> Optional[GameState]:
        """Get the current game state (may be None for human agents)."""
        return self._game_state
    
    def set_game_state(self, game_state: GameState) -> None:
        """Set the current game state (for AI agents)."""
        self._game_state = game_state
    
    def _get_playable_cards(self, hand: List[Card], game_state: GameState) -> List[Card]:
        """
        Get list of cards that can be played without exceeding 31.
        
        Args:
            hand: List of cards in hand
            game_state: Current game state
            
        Returns:
            List of playable cards (empty if none can be played)
        """
        if not game_state:
            return hand
        
        pegging_total = game_state.pegging_total
        playable = [
            card for card in hand
            if pegging_total + card.value <= 31
        ]
        return playable
    
    def _can_play_any_card(self, hand: List[Card], game_state: GameState) -> bool:
        """
        Check if any cards can be played without exceeding 31.
        
        Args:
            hand: List of cards in hand
            game_state: Current game state
            
        Returns:
            True if at least one card can be played, False otherwise (go)
        """
        return len(self._get_playable_cards(hand, game_state)) > 0
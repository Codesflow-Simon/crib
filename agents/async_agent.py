"""Async agent interface for future asynchronous agent implementations."""

from abc import ABC, abstractmethod
from typing import List, Optional, Coroutine
from agents.agent import Agent
from game_engine.card import Card
from game_engine.game_state import GameState


class AsyncAgent(Agent, ABC):
    """Abstract base class for asynchronous agents."""
    
    @abstractmethod
    async def discard_cards(self, hand: List[Card], num_to_discard: int, game_state: GameState) -> Coroutine[None, None, List[Card]]:
        """
        Request agent to discard cards (async).
        
        Args:
            hand: Current hand of cards
            num_to_discard: Number of cards to discard
            game_state: Current game state
        
        Returns:
            Coroutine that resolves to list of cards to discard
        """
        pass
    
    @abstractmethod
    async def play_card(self, hand: List[Card], game_state: GameState) -> Coroutine[None, None, Optional[Card]]:
        """
        Request agent to play a card during pegging (async).
        
        Args:
            hand: Current hand of cards
            game_state: Current game state
        
        Returns:
            Coroutine that resolves to card to play, or None if passing (go)
        """
        pass
    
    @abstractmethod
    async def get_game_state(self) -> Coroutine[None, None, Optional[GameState]]:
        """
        Get the standard game state description (async).
        
        Returns:
            Coroutine that resolves to current game state, or None
        """
        pass

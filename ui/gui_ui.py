"""GUI UI placeholder for future GUI implementation."""

from typing import List, Optional
from game_engine.card import Card
from game_engine.game_state import GameState
from ui.ui import UI


class GUIUI(UI):
    """Placeholder for future GUI implementation."""
    
    def __init__(self, **kwargs):
        """Initialize GUI UI (placeholder)."""
        self.initialized = False
        # TODO: Initialize GUI framework here
    
    def display_game_state(self, game_state: GameState) -> None:
        """Display the current game state (placeholder)."""
        if not self.initialized:
            print("GUI not implemented yet. Using text fallback.")
            print(f"Phase: {game_state.phase.value}")
            self.initialized = True
        # TODO: Update GUI with game state
    
    def display_message(self, message: str) -> None:
        """Display a message (placeholder)."""
        print(f"[GUI] {message}")  # Fallback to print
    
    def get_user_input(self) -> str:
        """Get user input (placeholder)."""
        # TODO: Get input from GUI
        return input("> ").strip()  # Fallback to input
    
    def display_hand(self, hand: List[Card], player_name: str) -> None:
        """Display a player's hand (placeholder)."""
        hand_str = " ".join(str(card) for card in sorted(hand))
        print(f"{player_name}'s hand: {hand_str}")  # Fallback to print
    
    def display_score(self, player_0_score: int, player_1_score: int, player_0_name: str = "Player 0", player_1_name: str = "Player 1") -> None:
        """Display current scores (placeholder)."""
        print(f"{player_0_name}: {player_0_score} | {player_1_name}: {player_1_score}")  # Fallback to print

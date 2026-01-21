"""Command-line UI implementation."""

from typing import List, Optional
from game_engine.card import Card
from game_engine.game_state import GameState, GamePhase
from ui.ui import UI


class CLIUI(UI):
    """Command-line interface for cribbage game."""
    
    def __init__(self, use_colors: bool = True):
        """Initialize CLI UI."""
        self.use_colors = use_colors
    
    def display_game_state(self, game_state: GameState) -> None:
        """Display the current game state."""
        print("\n" + "="*60)
        print(f"Phase: {game_state.phase.value.upper()}")
        print(f"Player 0 Score: {game_state.player_0_score}")
        print(f"Player 1 Score: {game_state.player_1_score}")
        
        if game_state.phase == GamePhase.PEGGING:
            print(f"\nPegging Total: {game_state.pegging_total}")
            if game_state.pegging_cards:
                print(f"Played Cards: {self._format_cards(game_state.pegging_cards)}")
            print(f"Current Player: {game_state.current_player}")
        
        if game_state.cut_card:
            print(f"Cut Card: {game_state.cut_card}")
        
        print("="*60 + "\n")
    
    def display_message(self, message: str) -> None:
        """Display a message to the user."""
        print(message)
    
    def display_pegging_result(self, card_played: Card, points: int, description: str, pegging_total: int) -> None:
        """Display the pegging result."""
        print(f"Played: {card_played} for {points} points ({description})")
        print(f"Pegging total: {pegging_total}")
    
    def get_user_input(self) -> str:
        """Get user input."""
        return input("> ").strip()
    
    def display_hand(self, hand: List[Card], player_name: str) -> None:
        """Display a player's hand."""
        sorted_hand = sorted(hand, key=lambda c: (c.suit.value, c.rank.rank))
        hand_str = " ".join(str(card) for card in sorted_hand)
        print(f"{player_name}'s hand: {hand_str}")
    
    def display_score(self, player_0_score: int, player_1_score: int, player_0_name: str = "Player 0", player_1_name: str = "Player 1") -> None:
        """Display current scores."""
        print(f"\n{player_0_name}: {player_0_score} | {player_1_name}: {player_1_score}\n")
    
    def _format_cards(self, cards: List[Card]) -> str:
        """Format list of cards for display."""
        return " ".join(str(card) for card in cards)

"""Human agent implementation with string-based command interface."""

from typing import List, Optional
from game_engine.card import Card
from game_engine.game_state import GameState
from agents.agent import Agent


class HumanAgent(Agent):
    """Human player agent with string-based command interface."""
    
    def __init__(self, name: str = "Human"):
        """Initialize human agent."""
        super().__init__(name)
        self._ui = None  # Will be set by game engine
    
    def set_ui(self, ui) -> None:
        """Set the UI for interaction (optional)."""
        self._ui = ui
    
    def discard_cards(self, hand: List[Card], num_to_discard: int, game_state: GameState) -> List[Card]:
        """
        Request human to discard cards.
        
        Args:
            hand: Current hand
            num_to_discard: Number of cards to discard
            game_state: Current game state
        
        Returns:
            List of cards to discard
        """
        if self._ui:
            self._ui.display_hand(hand, self.get_name())
            self._ui.display_message(f"Discard {num_to_discard} card(s):")
            input_str = self._ui.get_user_input()
        else:
            print(f"Your hand: {self._format_hand(hand)}")
            input_str = input(f"Discard {num_to_discard} card(s) (e.g., '3H 5S'): ").strip()
        
        cards = self._parse_cards(input_str, hand)
        
        if len(cards) != num_to_discard:
            raise ValueError(f"Must discard exactly {num_to_discard} cards, got {len(cards)}")
        
        return cards
    
    def play_card(self, hand: List[Card], game_state: GameState) -> Optional[Card]:
        """
        Request human to play a card.
        
        Args:
            hand: Current hand
            game_state: Current game state
        
        Returns:
            Card to play, or None if passing (go)
        """
        if self._ui:
            self._ui.display_hand(hand, self.get_name())
            self._ui.display_message(f"Pegging total: {game_state.pegging_total}")
            if game_state.pegging_cards:
                self._ui.display_message(f"Played: {self._format_cards(game_state.pegging_cards)}")
            input_str = self._ui.get_user_input()
        else:
            print(f"Your hand: {self._format_hand(hand)}")
            print(f"Pegging total: {game_state.pegging_total}")
            if game_state.pegging_cards:
                print(f"Played: {self._format_cards(game_state.pegging_cards)}")
            input_str = input("Play a card (e.g., '7C') or 'go' to pass: ").strip()
        
        if input_str.lower() == 'go':
            return None
        
        cards = self._parse_cards(input_str, hand)
        if len(cards) != 1:
            raise ValueError("Must play exactly one card")
        
        return cards[0]
    
    def _parse_cards(self, input_str: str, hand: List[Card]) -> List[Card]:
        """Parse card string into Card objects."""
        if not input_str:
            raise ValueError("Empty input")
        
        # Split by spaces
        card_strings = input_str.upper().split()
        cards = []
        hand_set = {card: card for card in hand}
        
        for card_str in card_strings:
            try:
                card = Card.from_string(card_str)
                # Find matching card in hand
                if card in hand_set:
                    cards.append(hand_set[card])
                    del hand_set[card]
                else:
                    raise ValueError(f"Card {card_str} not in hand")
            except ValueError as e:
                raise ValueError(f"Invalid card format '{card_str}': {e}")
        
        return cards
    
    def _format_hand(self, hand: List[Card]) -> str:
        """Format hand for display."""
        return " ".join(str(card) for card in sorted(hand, key=lambda c: (c.suit.value, c.rank.rank)))
    
    def _format_cards(self, cards: List[Card]) -> str:
        """Format list of cards for display."""
        return " ".join(str(card) for card in cards)

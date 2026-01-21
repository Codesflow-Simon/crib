"""Main game engine for cribbage."""

from typing import List, Optional, Tuple
from game_engine.deck import Deck
from game_engine.card import Card
from game_engine.hand import Hand
from game_engine.game_state import GameState, GamePhase
from game_engine.scoring import score_pegging, score_hand
from game_engine.agent_interface import AgentInterface
from ui.ui import UI


class GameEngine:
    """Main game orchestrator that manages game flow and turns."""

    WINNING_SCORE = 121

    def __init__(self, player_0: AgentInterface, player_1: AgentInterface, ui: UI):
        """Initialize game engine with two agents."""
        self.player_0 = player_0
        self.player_1 = player_1
        self.ui = ui
        self.deck = Deck()
        self.state = GameState()
        self._initialized = False

    def initialize(self) -> None:
        """Initialize a new game."""
        self.deck.reset_and_shuffle()
        self.state = GameState(phase=GamePhase.DEAL)
        self._deal()
        self._initialized = True

    def _deal(self) -> None:
        """Deal 6 cards to each player."""
        self.state.player_0_hand = self.deck.deal(6)
        self.state.player_1_hand = self.deck.deal(6)
        self.state.phase = GamePhase.DISCARD
        self.state.current_player = 0

    def play_game(self) -> Tuple[int, int]:
        """
        Play a complete game.
        
        Returns:
            Tuple of (player_0_final_score, player_1_final_score)
        """
        if not self._initialized:
            self.initialize()
        
        while self.state.phase != GamePhase.GAME_OVER:
            self._play_round()
            if self.state.player_0_score >= self.WINNING_SCORE or self.state.player_1_score >= self.WINNING_SCORE:
                self.state.phase = GamePhase.GAME_OVER
        
        return (self.state.player_0_score, self.state.player_1_score)

    def _play_round(self) -> None:
        """Play a single round of cribbage."""
        # Discard phase
        if self.state.phase == GamePhase.DISCARD:
            self._discard_phase()
        
        # Cut phase
        if self.state.phase == GamePhase.CUT:
            self._cut_phase()
        
        # Pegging phase
        if self.state.phase == GamePhase.PEGGING:
            self._pegging_phase()
        
        # Show phase
        if self.state.phase == GamePhase.SHOW:
            self._show_phase()

    def _discard_phase(self) -> None:
        """Handle discard phase where players discard 2 cards each."""
        # Player 0 discards
        hand_0 = self.state.player_0_hand.to_list()
        discarded_0 = self.player_0.discard_cards(hand_0, 2, self.state)
        self._validate_discard(discarded_0, hand_0, 2)
        
        for card in discarded_0:
            self.state.player_0_hand.remove(card)
            self.state.player_0_discarded.add(card)
            self.state.crib.add(card)
        
        # Player 1 discards
        hand_1 = self.state.player_1_hand.to_list()
        discarded_1 = self.player_1.discard_cards(hand_1, 2, self.state)
        self._validate_discard(discarded_1, hand_1, 2)
        
        for card in discarded_1:
            self.state.player_1_hand.remove(card)
            self.state.player_1_discarded.add(card)
            self.state.crib.add(card)
        
        self.state.phase = GamePhase.CUT

    def _cut_phase(self) -> None:
        """Handle cut phase where a card is cut from the deck."""
        cut_card = self.deck.cut()
        if cut_card:
            self.state.cut_card = cut_card
            self.state.phase = GamePhase.PEGGING
            self.state.current_player = 0  # Non-dealer goes first
        else:
            # Should not happen with standard cribbage, but handle gracefully
            self.state.phase = GamePhase.PEGGING

    def _pegging_phase(self) -> None:
        """Handle pegging phase where players alternate playing cards."""
        self.state.pegging_total = 0
        self.state.pegging_cards = []
        self.state.last_pegging_player = None
        self.state.player_0_pegs = 0
        self.state.player_1_pegs = 0
        
        # Track which players have passed (cannot play)
        passed_players = set()
        
        while len(passed_players) < 2:
            current_player = self.state.current_player
            hand = self.state.get_player_hand(current_player).to_list()
            
            # Get move from agent
            card = self._get_play_from_agent(current_player, hand)
            
            if card is None:
                # Agent cannot play (go)
                passed_players.add(current_player)
                self.ui.display_pegging_result(None, 0, "Go", self.state.pegging_total)
            else:
                # Validate and play card
                self._validate_play(card, hand, current_player)
                self.state.get_player_hand(current_player).remove(card)
                self.state.pegging_cards.append(card)
                self.state.pegging_total += card.value
                passed_players.clear()  # Reset passes when someone plays
                
                # Score pegging
                points, description = score_pegging(self.state.pegging_cards, self.state.pegging_total)
                if points > 0:
                    if current_player == 0:
                        self.state.player_0_score += points
                        self.state.player_0_pegs += points
                    else:
                        self.state.player_1_score += points
                        self.state.player_1_pegs += points

                self.ui.display_pegging_result(card, points, description, self.state.pegging_total)
                
                # Check for 31
                if self.state.pegging_total == 31:
                    # Last player gets bonus
                    if current_player == 0:
                        self.state.player_0_score += 1
                        self.state.player_0_pegs += 1
                    else:
                        self.state.player_1_score += 1
                        self.state.player_1_pegs += 1
                    
                    # Reset pegging
                    self.state.pegging_total = 0
                    self.state.pegging_cards = []
                    passed_players.clear()

                self.state.last_pegging_player = current_player
            
            # Switch player
            self.state.current_player = 1 - self.state.current_player
        
        # If both passed, last player to play gets 1 point
        if self.state.last_pegging_player is not None:
            if self.state.last_pegging_player == 0:
                self.ui.display_message("Go: one point for player 0")
                self.state.player_0_score += 1
                self.state.player_0_pegs += 1
            else:
                self.ui.display_message("Go: one point for player 1")
                self.state.player_1_score += 1
                self.state.player_1_pegs += 1
        
        self.state.phase = GamePhase.SHOW

    def _get_play_from_agent(self, player: int, hand: List[Card]) -> Optional[Card]:
        """Get a play from the appropriate agent."""
        if player == 0:
            return self.player_0.play_card(hand, self.state)
        else:
            return self.player_1.play_card(hand, self.state)

    def _show_phase(self) -> None:
        """Handle show phase where players count their hands."""
        # Player 1 (non-dealer) shows first
        if self.state.cut_card:
            # Score player 1 hand
            hand_1 = self.state.player_1_hand
            points_1, _ = score_hand(hand_1, self.state.cut_card, is_crib=False)
            self.state.player_1_score += points_1
            self.state.player_1_show_score = points_1
            
            # Score player 0 hand
            hand_0 = self.state.player_0_hand
            points_0, _ = score_hand(hand_0, self.state.cut_card, is_crib=False)
            self.state.player_0_score += points_0
            self.state.player_0_show_score = points_0
            
            # Score crib (belongs to player 0)
            self.crib_points, _ = score_hand(self.state.crib, self.state.cut_card, is_crib=True)
            self.state.player_0_score += self.crib_points
        
        # Check for game over
        if self.state.player_0_score >= self.WINNING_SCORE or self.state.player_1_score >= self.WINNING_SCORE:
            self.state.phase = GamePhase.GAME_OVER
        else:
            # Start new round
            self.state.phase = GamePhase.DEAL
            self._deal()
            # Switch dealer
            # (In this implementation, we'll alternate, but full cribbage is more complex)

    def _validate_discard(self, discarded: List[Card], hand: List[Card], num_required: int) -> None:
        """Validate that discard is legal."""
        if len(discarded) != num_required:
            raise ValueError(f"Must discard exactly {num_required} cards, got {len(discarded)}")
        
        hand_set = set(hand)
        for card in discarded:
            if card not in hand_set:
                raise ValueError(f"Card {card} not in hand")
            hand_set.remove(card)

    def _validate_play(self, card: Card, hand: List[Card], player: int) -> None:
        """Validate that play is legal."""
        if card not in hand:
            raise ValueError(f"Card {card} not in player {player}'s hand")
        
        if self.state.pegging_total + card.value > 31:
            raise ValueError(f"Playing {card} would exceed 31 (current total: {self.state.pegging_total})")

    def get_state(self) -> GameState:
        """Get current game state."""
        return self.state

"""AI agent implementation with heuristic-based strategy."""

from typing import List, Optional, Dict, Any, Tuple
from itertools import combinations
from game_engine.card import Card
from game_engine.game_state import GameState
from game_engine.hand import Hand
from game_engine.scoring import score_hand, score_pegging
from agents.agent import Agent


class AIAgent(Agent):
    """AI player agent with heuristic-based strategy (extensible)."""
    
    def __init__(self, name: str = "AI", difficulty: str = "medium"):
        """Initialize AI agent."""
        super().__init__(name)
        self.difficulty = difficulty
        self._current_state: Optional[GameState] = None
    
    def discard_cards(self, hand: List[Card], num_to_discard: int, game_state: GameState) -> List[Card]:
        """
        AI discards cards using heuristic strategy.
        
        Strategy: Keep cards that score well together, discard cards that
        don't contribute much to potential scores.
        """
        hand_set = Hand(hand)
        
        # Try all combinations of keeping (hand_size - num_to_discard) cards
        best_keep = None
        best_score = -1
        
        keep_size = len(hand) - num_to_discard
        
        # If we have a cut card (rare in discard phase), use it for scoring
        cut_card = game_state.cut_card
        if cut_card is None:
            # Use a dummy cut card for evaluation (average card value)
            cut_card = Card.from_string("7H")  # Middle value card
        
        for keep_combo in combinations(hand, keep_size):
            keep_hand = Hand(keep_combo)
            # Estimate potential score
            score, _ = score_hand(keep_hand, cut_card, is_crib=False)
            
            # Bonus for pairs and runs in keeping hand
            if score > best_score:
                best_score = score
                best_keep = keep_hand
        
        if best_keep is None:
            # Fallback: discard highest cards
            sorted_hand = sorted(hand, key=lambda c: c.value, reverse=True)
            return sorted_hand[:num_to_discard]
        
        # Return the cards we're not keeping
        discard = hand_set - best_keep
        return list(discard)
    
    def _do_play_card(self, hand: List[Card], game_state: GameState) -> Optional[Card]:
        """
        AI selects which card to play during pegging phase.
        
        Strategy: Maximize immediate points, block opponent from scoring.
        This is only called when at least one card can be played.
        """
        # Get playable cards (guaranteed to have at least one)
        playable_cards = self._get_playable_cards(hand, game_state)
        
        # Evaluate each possible play
        best_card = None
        best_score = -1
        
        for card in playable_cards:
            # Simulate this play
            new_total = game_state.pegging_total + card.value
            new_played = game_state.pegging_cards + [card]
            
            # Score this play
            points, _ = score_pegging(new_played, new_total)
            
            # Bonus for reaching 15 or 31
            if new_total == 15 or new_total == 31:
                points += 2
            
            # Penalty for leaving easy scoring opportunities (like 14, 20, 29)
            if new_total in [14, 20, 29]:
                points -= 1
            
            if points > best_score:
                best_score = points
                best_card = card
        
        return best_card
    
    def simulate_move(self, state: GameState, move: Dict[str, Any]) -> GameState:
        """
        Create state copy, apply move, and return new state.
        
        Args:
            state: Current game state
            move: Move to apply
        
        Returns:
            New game state with move applied
        """
        new_state = state.copy()
        return new_state.apply_move(move)
    
    def evaluate_state(self, state: GameState, player: int) -> float:
        """
        Evaluate a game state from player's perspective.
        
        Args:
            state: Game state to evaluate
            player: Player number (0 or 1)
        
        Returns:
            Evaluation score (higher is better for player)
        """
        player_score = state.get_player_score(player)
        opponent = 1 - player
        opponent_score = state.get_player_score(opponent)
        
        # Score difference
        score_diff = player_score - opponent_score
        
        # Hand evaluation (potential points)
        hand = state.get_player_hand(player)
        cut_card = state.cut_card
        if cut_card and len(hand) > 0:
            potential_points, _ = score_hand(hand, cut_card, is_crib=False)
            score_diff += potential_points * 0.1  # Weight potential points less
        
        # Crib evaluation (if player owns crib)
        if player == 0 and state.crib and cut_card:  # Player 0 owns crib
            crib_potential, _ = score_hand(state.crib, cut_card, is_crib=True)
            score_diff += crib_potential * 0.1
        
        return score_diff
    
    def restore_state(self, state_data: Dict[str, Any]) -> GameState:
        """
        Restore to a previous game state.
        
        Args:
            state_data: Serialized game state data
        
        Returns:
            Restored GameState
        """
        return GameState.restore(state_data)
    
    def explore_moves(self, state: GameState, player: int, move_type: str) -> List[Tuple[Any, float]]:
        """
        Generate and evaluate all possible moves.
        
        Args:
            state: Current game state
            player: Player number
            move_type: Type of move ('discard' or 'play')
        
        Returns:
            List of (move, evaluation_score) tuples
        """
        moves_with_scores = []
        hand = state.get_player_hand(player).to_list()
        
        if move_type == 'discard':
            # Generate all discard combinations
            for combo in combinations(hand, 2):  # Always discard 2 in cribbage
                move = {
                    'type': 'discard',
                    'player': player,
                    'cards': list(combo)
                }
                new_state = self.simulate_move(state, move)
                score = self.evaluate_state(new_state, player)
                moves_with_scores.append((move, score))
        
        elif move_type == 'play':
            # Generate all possible plays
            for card in hand:
                if state.pegging_total + card.value <= 31:
                    move = {
                        'type': 'play',
                        'player': player,
                        'card': card
                    }
                    new_state = self.simulate_move(state, move)
                    score = self.evaluate_state(new_state, player)
                    moves_with_scores.append((move, score))
            
            # Include "go" option
            move = {
                'type': 'go',
                'player': player
            }
            new_state = self.simulate_move(state, move)
            score = self.evaluate_state(new_state, player)
            moves_with_scores.append((move, score))
        
        return moves_with_scores
    
    def get_game_state(self) -> Optional[GameState]:
        """Get current game state."""
        return self._game_state
    
    def set_game_state(self, game_state: GameState) -> None:
        """Set current game state."""
        self._game_state = game_state

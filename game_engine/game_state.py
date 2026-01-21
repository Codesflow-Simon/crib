"""Game state representation for cribbage game."""

import copy
import json
from enum import Enum
from typing import Optional, List, Dict, Any
from game_engine.card import Card
from game_engine.hand import Hand


class GamePhase(Enum):
    """Game phases in cribbage."""
    DEAL = "deal"
    DISCARD = "discard"
    CUT = "cut"
    PEGGING = "pegging"
    SHOW = "show"
    GAME_OVER = "game_over"


class GameState:
    """Complete game state representation with simulation support."""

    def __init__(
        self,
        phase: GamePhase = GamePhase.DEAL,
        player_0_hand: Optional[Hand] = None,
        player_1_hand: Optional[Hand] = None,
        player_0_discarded: Optional[Hand] = None,
        player_1_discarded: Optional[Hand] = None,
        crib: Optional[Hand] = None,
        cut_card: Optional[Card] = None,
        pegging_cards: Optional[List[Card]] = None,
        pegging_total: int = 0,
        current_player: int = 0,
        last_pegging_player: Optional[int] = None,
        player_0_score: int = 0,
        player_1_score: int = 0,
        player_0_pegs: int = 0,
        player_1_pegs: int = 0,
        player_0_show_score: Optional[int] = None,
        player_1_show_score: Optional[int] = None,
    ):
        """Initialize game state."""
        self.phase = phase
        self.player_0_hand = player_0_hand or Hand()
        self.player_1_hand = player_1_hand or Hand()
        self.player_0_discarded = player_0_discarded or Hand()
        self.player_1_discarded = player_1_discarded or Hand()
        self.crib = crib or Hand()
        self.cut_card = cut_card
        self.pegging_cards = pegging_cards or []
        self.pegging_total = pegging_total
        self.current_player = current_player
        self.last_pegging_player = last_pegging_player
        self.player_0_score = player_0_score
        self.player_1_score = player_1_score
        self.player_0_pegs = player_0_pegs
        self.player_1_pegs = player_1_pegs
        self.player_0_show_score = player_0_show_score
        self.player_1_show_score = player_1_show_score

    def get_player_hand(self, player: int) -> Hand:
        """Get hand for specified player (0 or 1)."""
        if player == 0:
            return self.player_0_hand
        elif player == 1:
            return self.player_1_hand
        else:
            raise ValueError(f"Invalid player: {player}")

    def set_player_hand(self, player: int, hand: Hand) -> None:
        """Set hand for specified player."""
        if player == 0:
            self.player_0_hand = hand
        elif player == 1:
            self.player_1_hand = hand
        else:
            raise ValueError(f"Invalid player: {player}")

    def get_player_score(self, player: int) -> int:
        """Get total score for specified player."""
        if player == 0:
            return self.player_0_score
        elif player == 1:
            return self.player_1_score
        else:
            raise ValueError(f"Invalid player: {player}")

    def get_player_pegs(self, player: int) -> int:
        """Get pegging score for specified player."""
        if player == 0:
            return self.player_0_pegs
        elif player == 1:
            return self.player_1_pegs
        else:
            raise ValueError(f"Invalid player: {player}")

    def copy(self) -> 'GameState':
        """Create a deep copy of the game state for simulation."""
        new_state = GameState(
            phase=self.phase,
            player_0_hand=self.player_0_hand.copy(),
            player_1_hand=self.player_1_hand.copy(),
            player_0_discarded=self.player_0_discarded.copy(),
            player_1_discarded=self.player_1_discarded.copy(),
            crib=self.crib.copy(),
            cut_card=self.cut_card,
            pegging_cards=self.pegging_cards.copy() if self.pegging_cards else [],
            pegging_total=self.pegging_total,
            current_player=self.current_player,
            last_pegging_player=self.last_pegging_player,
            player_0_score=self.player_0_score,
            player_1_score=self.player_1_score,
            player_0_pegs=self.player_0_pegs,
            player_1_pegs=self.player_1_pegs,
            player_0_show_score=self.player_0_show_score,
            player_1_show_score=self.player_1_show_score,
        )
        return new_state

    def clone(self) -> 'GameState':
        """Alias for copy() for clarity."""
        return self.copy()

    def apply_move(self, move: Dict[str, Any]) -> 'GameState':
        """
        Apply a move and return new state (immutable-style).
        
        Args:
            move: Dictionary describing the move. Keys:
                - 'type': 'discard', 'play', 'cut', 'go', etc.
                - 'player': player number (0 or 1)
                - 'cards': list of cards (for discard)
                - 'card': single card (for play)
                - Other move-specific data
        
        Returns:
            New GameState with move applied
        """
        new_state = self.copy()
        move_type = move.get('type')
        
        if move_type == 'discard':
            player = move['player']
            cards = move['cards']
            hand = new_state.get_player_hand(player)
            for card in cards:
                hand.remove(card)
            if player == 0:
                new_state.player_0_discarded = new_state.player_0_discarded | Hand(cards)
            else:
                new_state.player_1_discarded = new_state.player_1_discarded | Hand(cards)
            new_state.set_player_hand(player, hand)
        
        elif move_type == 'play':
            player = move['player']
            card = move['card']
            hand = new_state.get_player_hand(player)
            hand.remove(card)
            new_state.set_player_hand(player, hand)
            new_state.pegging_cards.append(card)
            new_state.pegging_total += card.value
            new_state.last_pegging_player = player
        
        elif move_type == 'go':
            # Player passes (cannot play without exceeding 31)
            new_state.last_pegging_player = move['player']
        
        elif move_type == 'cut':
            new_state.cut_card = move['card']
            new_state.phase = GamePhase.PEGGING
        
        elif move_type == 'phase_transition':
            new_state.phase = GamePhase(move['phase'])
            if 'current_player' in move:
                new_state.current_player = move['current_player']
        
        elif move_type == 'score_update':
            player = move['player']
            points = move['points']
            if player == 0:
                new_state.player_0_score += points
                if 'pegs' in move:
                    new_state.player_0_pegs += move['pegs']
            else:
                new_state.player_1_score += points
                if 'pegs' in move:
                    new_state.player_1_pegs += move['pegs']
        
        elif move_type == 'reset_pegging':
            new_state.pegging_cards = []
            new_state.pegging_total = 0
            new_state.last_pegging_player = None
        
        return new_state

    def serialize(self) -> Dict[str, Any]:
        """Serialize game state to dictionary (JSON-compatible)."""
        return {
            'phase': self.phase.value,
            'player_0_hand': [self._card_to_dict(c) for c in self.player_0_hand.to_list()],
            'player_1_hand': [self._card_to_dict(c) for c in self.player_1_hand.to_list()],
            'player_0_discarded': [self._card_to_dict(c) for c in self.player_0_discarded.to_list()],
            'player_1_discarded': [self._card_to_dict(c) for c in self.player_1_discarded.to_list()],
            'crib': [self._card_to_dict(c) for c in self.crib.to_list()],
            'cut_card': self._card_to_dict(self.cut_card) if self.cut_card else None,
            'pegging_cards': [self._card_to_dict(c) for c in self.pegging_cards],
            'pegging_total': self.pegging_total,
            'current_player': self.current_player,
            'last_pegging_player': self.last_pegging_player,
            'player_0_score': self.player_0_score,
            'player_1_score': self.player_1_score,
            'player_0_pegs': self.player_0_pegs,
            'player_1_pegs': self.player_1_pegs,
            'player_0_show_score': self.player_0_show_score,
            'player_1_show_score': self.player_1_show_score,
        }

    def _card_to_dict(self, card: Card) -> Dict[str, str]:
        """Convert card to dictionary."""
        return {
            'suit': card.suit.value,
            'rank': card.rank.name
        }

    @staticmethod
    def deserialize(data: Dict[str, Any]) -> 'GameState':
        """Deserialize game state from dictionary."""
        from game_engine.card import Suit, Rank
        
        def dict_to_card(card_dict: Dict[str, str]) -> Card:
            suit = Suit(card_dict['suit'])
            rank = Rank[card_dict['rank']]
            return Card(suit, rank)
        
        def dict_list_to_hand(card_dicts: List[Dict[str, str]]) -> Hand:
            return Hand([dict_to_card(cd) for cd in card_dicts])
        
        state = GameState(
            phase=GamePhase(data['phase']),
            player_0_hand=dict_list_to_hand(data['player_0_hand']),
            player_1_hand=dict_list_to_hand(data['player_1_hand']),
            player_0_discarded=dict_list_to_hand(data.get('player_0_discarded', [])),
            player_1_discarded=dict_list_to_hand(data.get('player_1_discarded', [])),
            crib=dict_list_to_hand(data.get('crib', [])),
            cut_card=dict_to_card(data['cut_card']) if data.get('cut_card') else None,
            pegging_cards=[dict_to_card(cd) for cd in data.get('pegging_cards', [])],
            pegging_total=data.get('pegging_total', 0),
            current_player=data.get('current_player', 0),
            last_pegging_player=data.get('last_pegging_player'),
            player_0_score=data.get('player_0_score', 0),
            player_1_score=data.get('player_1_score', 0),
            player_0_pegs=data.get('player_0_pegs', 0),
            player_1_pegs=data.get('player_1_pegs', 0),
            player_0_show_score=data.get('player_0_show_score'),
            player_1_show_score=data.get('player_1_show_score'),
        )
        return state

    @staticmethod
    def restore(data: Dict[str, Any]) -> 'GameState':
        """Restore game state from serialized data (alias for deserialize)."""
        return GameState.deserialize(data)

    def to_json(self) -> str:
        """Convert state to JSON string."""
        return json.dumps(self.serialize(), indent=2)

    @staticmethod
    def from_json(json_str: str) -> 'GameState':
        """Create state from JSON string."""
        data = json.loads(json_str)
        return GameState.deserialize(data)

    def __eq__(self, other: object) -> bool:
        """Check equality of game states."""
        if not isinstance(other, GameState):
            return NotImplemented
        return (
            self.phase == other.phase and
            self.player_0_hand == other.player_0_hand and
            self.player_1_hand == other.player_1_hand and
            self.player_0_discarded == other.player_0_discarded and
            self.player_1_discarded == other.player_1_discarded and
            self.crib == other.crib and
            self.cut_card == other.cut_card and
            self.pegging_cards == other.pegging_cards and
            self.pegging_total == other.pegging_total and
            self.current_player == other.current_player and
            self.last_pegging_player == other.last_pegging_player and
            self.player_0_score == other.player_0_score and
            self.player_1_score == other.player_1_score
        )

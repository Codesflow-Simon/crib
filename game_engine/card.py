"""Card representation for cribbage game."""

from enum import Enum
from typing import Tuple


class Suit(Enum):
    """Card suits."""
    HEARTS = "Hearts"
    DIAMONDS = "Diamonds"
    CLUBS = "Clubs"
    SPADES = "Spades"

    def __str__(self) -> str:
        return self.value[0].upper()

    @classmethod
    def from_string(cls, s: str) -> 'Suit':
        """Parse suit from string (e.g., 'H', 'h', 'Hearts')."""
        s = s.upper().strip()
        if s in ['H', 'HEARTS']:
            return cls.HEARTS
        elif s in ['D', 'DIAMONDS']:
            return cls.DIAMONDS
        elif s in ['C', 'CLUBS']:
            return cls.CLUBS
        elif s in ['S', 'SPADES']:
            return cls.SPADES
        else:
            raise ValueError(f"Invalid suit: {s}")


class Rank(Enum):
    """Card ranks with their pegging values."""
    ACE = (1, 1)
    TWO = (2, 2)
    THREE = (3, 3)
    FOUR = (4, 4)
    FIVE = (5, 5)
    SIX = (6, 6)
    SEVEN = (7, 7)
    EIGHT = (8, 8)
    NINE = (9, 9)
    TEN = (10, 10)
    JACK = (11, 10)
    QUEEN = (12, 10)
    KING = (13, 10)

    def __init__(self, rank: int, pegging_value: int):
        self.rank = rank
        self._pegging_value = pegging_value
    
    @property
    def value(self) -> int:
        """Return the pegging value of the rank (10 for face cards)."""
        return self._pegging_value

    def __str__(self) -> str:
        """Return string representation (A, 2-10, J, Q, K)."""
        if self == Rank.ACE:
            return "A"
        elif self == Rank.JACK:
            return "J"
        elif self == Rank.QUEEN:
            return "Q"
        elif self == Rank.KING:
            return "K"
        else:
            return str(self._pegging_value)

    @classmethod
    def from_string(cls, s: str) -> 'Rank':
        """Parse rank from string (e.g., 'A', '10', 'J')."""
        s = s.upper().strip()
        if s == 'A' or s == 'ACE':
            return cls.ACE
        elif s == 'J' or s == 'JACK':
            return cls.JACK
        elif s == 'Q' or s == 'QUEEN':
            return cls.QUEEN
        elif s == 'K' or s == 'KING':
            return cls.KING
        else:
            try:
                num = int(s)
                if 2 <= num <= 10:
                    # Find the enum member with matching rank value
                    for rank in cls:
                        if rank.rank == num:
                            return rank
                    raise ValueError(f"Invalid rank: {s}")
                else:
                    raise ValueError(f"Invalid rank: {s}")
            except (ValueError, TypeError):
                raise ValueError(f"Invalid rank: {s}")


class Card:
    """Represents a playing card in cribbage."""

    def __init__(self, suit: Suit, rank: Rank):
        """Initialize a card with suit and rank."""
        self.suit = suit
        self.rank = rank

    @property
    def value(self) -> int:
        """Return the pegging value of the card (10 for face cards)."""
        return self.rank.value

    def __str__(self) -> str:
        """Return string representation (e.g., 'AH', '10C', 'JS')."""
        return f"{self.rank}{self.suit}"

    def __repr__(self) -> str:
        """Return detailed string representation."""
        return f"Card({self.suit.name}, {self.rank.name})"

    def __hash__(self) -> int:
        """Make card hashable for use in sets."""
        return hash((self.suit, self.rank))

    def __eq__(self, other: object) -> bool:
        """Check equality based on suit and rank."""
        if not isinstance(other, Card):
            return NotImplemented
        return self.suit == other.suit and self.rank == other.rank

    def __lt__(self, other: 'Card') -> bool:
        """Compare cards for sorting (by suit then rank)."""
        if not isinstance(other, Card):
            return NotImplemented
        if self.suit.value != other.suit.value:
            return self.suit.value < other.suit.value
        return self.rank.rank < other.rank.rank

    def __le__(self, other: 'Card') -> bool:
        """Less than or equal comparison."""
        return self < other or self == other

    def __gt__(self, other: 'Card') -> bool:
        """Greater than comparison."""
        if not isinstance(other, Card):
            return NotImplemented
        return not (self <= other)

    def __ge__(self, other: 'Card') -> bool:
        """Greater than or equal comparison."""
        return self > other or self == other

    @classmethod
    def from_string(cls, s: str) -> 'Card':
        """Parse card from string (e.g., 'AH', '10C', 'js')."""
        s = s.strip().upper()
        if len(s) < 2:
            raise ValueError(f"Invalid card format: {s}")
        
        # Handle two-digit ranks (10)
        if s.startswith('10'):
            rank_str = '10'
            suit_str = s[2:]
        else:
            rank_str = s[0]
            suit_str = s[1:]
        
        suit = Suit.from_string(suit_str)
        rank = Rank.from_string(rank_str)
        return cls(suit, rank)

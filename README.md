# Cribbage Game

A modular implementation of the card game Cribbage with AI opponent support.

## Features

- Complete cribbage game engine with all rules
- Human and AI player agents
- Command-line interface (CLI)
- Extensible architecture for GUI and advanced AI strategies
- Game state simulation and restoration for AI development

## Installation

No external dependencies required! This game uses only Python's standard library.

Python 3.8+ is recommended.

## Usage

### Basic Game

Play against the AI:

```bash
python main.py
```

### Command Line Options

```bash
python main.py --help
```

Options:
- `--player0`: Type of player 0 (`human` or `ai`, default: `human`)
- `--player1`: Type of player 1 (`human` or `ai`, default: `ai`)
- `--ui`: UI type (`cli` or `gui`, default: `cli`)
- `--name0`: Name for player 0
- `--name1`: Name for player 1

### Examples

Human vs AI (default):
```bash
python main.py
```

Two human players:
```bash
python main.py --player0 human --player1 human
```

Two AI players:
```bash
python main.py --player0 ai --player1 ai
```

Custom names:
```bash
python main.py --name0 Alice --name1 Bob
```

## Playing the Game

### Card Input Format

Cards are entered as:
- **Rank** + **Suit** (e.g., `7C` for 7 of Clubs, `AH` for Ace of Hearts)
- Suits: `H` (Hearts), `D` (Diamonds), `C` (Clubs), `S` (Spades)
- Ranks: `A` (Ace), `2-10`, `J` (Jack), `Q` (Queen), `K` (King)

Examples:
- `3H` - 3 of Hearts
- `10S` - 10 of Spades
- `JS` - Jack of Spades
- `KH` - King of Hearts

### Gameplay

1. **Discard Phase**: When prompted, discard 2 cards from your hand (e.g., `3H 5S`)
2. **Pegging Phase**: Play cards one at a time (e.g., `7C`) or type `go` to pass
3. **Show Phase**: Scores are automatically calculated and displayed

### Scoring

The game follows standard cribbage rules:
- **Pairs**: 2 points for a pair, 6 for three of a kind, 12 for four of a kind
- **Runs**: Points equal to the length of consecutive ranks
- **15s**: 2 points for any combination totaling 15
- **Flush**: 4 or 5 points for all cards of the same suit
- **Nobs**: 1 point for Jack of the same suit as cut card
- **Pegging**: Points for pairs, runs, 15s, and 31 during play

First player to reach 121 points wins!

## Architecture

The project is organized into three main modules:

### Game Engine (`game_engine/`)

- `card.py`: Card representation with suit and rank
- `hand.py`: Hand class with set operations (union, intersection, complement, difference)
- `deck.py`: Standard 52-card deck
- `game_state.py`: Complete game state with simulation support
- `scoring.py`: All cribbage scoring logic
- `game_engine.py`: Main game orchestrator
- `agent_interface.py`: Abstract interface for agents

### Agents (`agents/`)

- `agent.py`: Abstract base class for agents
- `agent_factory.py`: Factory for creating agents
- `human_agent.py`: Human player implementation
- `ai_agent.py`: AI player with heuristic strategy
- `async_agent.py`: Placeholder for async agents

### UI (`ui/`)

- `ui.py`: Abstract UI base class
- `ui_factory.py`: Factory for creating UIs
- `cli_ui.py`: Command-line interface
- `gui_ui.py`: Placeholder for future GUI

## Design Patterns

- **Factory Pattern**: `AgentFactory` and `UIFactory` for creating instances
- **Strategy Pattern**: `AIStrategy` interface for different AI algorithms
- **Abstract Base Classes**: Clear interfaces for agents and UIs
- **Dependency Injection**: Game engine receives agents and UI

## Extensibility

### Adding AI Strategies

Create a new strategy class implementing the AI evaluation methods:

```python
class AdvancedAIStrategy:
    def evaluate_state(self, state, player):
        # Your evaluation logic
        pass
```

### Adding UI Types

Implement the `UI` interface:

```python
class MyUI(UI):
    def display_game_state(self, game_state):
        # Your display logic
        pass
```

### Async Agents

Use the `AsyncAgent` base class for asynchronous agent implementations.

## Development

### Testing

Run linting:

```bash
# Add your preferred linter
pylint game_engine/ agents/ ui/
```

### Game State Simulation

The `GameState` class supports simulation for AI development:

```python
from game_engine.game_state import GameState

state = GameState(...)
# Simulate a move
new_state = state.apply_move({'type': 'play', 'player': 0, 'card': card})
# Or create a copy
copied_state = state.copy()
# Serialize for persistence
data = state.serialize()
restored = GameState.restore(data)
```

### Set Operations on Hands

The `Hand` class supports set operations:

```python
from game_engine.hand import Hand

hand1 = Hand([card1, card2, card3])
hand2 = Hand([card3, card4])

# Union
combined = hand1 | hand2

# Intersection
common = hand1 & hand2

# Difference
unique = hand1 - hand2

# Complement (with full deck)
full_deck = deck.get_full_deck_as_hand()
not_in_hand = full_deck - hand1
```

## License

This is a personal project. Feel free to use and modify as needed.

## Contributing

This is a learning project. Suggestions and improvements are welcome!

"""Main entry point for cribbage game."""

import argparse
import sys
from game_engine.game_engine import GameEngine
from game_engine.game_state import GamePhase
from ui.ui import UI
from agents.agent_factory import AgentFactory
from ui.ui_factory import UIFactory


def main():
    """Main game loop."""
    parser = argparse.ArgumentParser(description='Play cribbage against an AI')
    parser.add_argument('--player0', type=str, default='human', choices=['human', 'ai'],
                        help='Type of player 0 (default: human)')
    parser.add_argument('--player1', type=str, default='ai', choices=['human', 'ai'],
                        help='Type of player 1 (default: ai)')
    parser.add_argument('--ui', type=str, default='cli', choices=['cli', 'gui'],
                        help='UI type (default: cli)')
    parser.add_argument('--name0', type=str, default=None,
                        help='Name for player 0')
    parser.add_argument('--name1', type=str, default=None,
                        help='Name for player 1')
    
    args = parser.parse_args()
    
    # Create UI
    try:
        ui = UIFactory.create_ui(args.ui)
    except Exception as e:
        print(f"Error creating UI: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Create agents
    try:
        player_0 = AgentFactory.create_agent(args.player0, name=args.name0 or f"Player 0 ({args.player0})")
        player_1 = AgentFactory.create_agent(args.player1, name=args.name1 or f"Player 1 ({args.player1})")
    except Exception as e:
        print(f"Error creating agents: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Set UI for human agents
    if hasattr(player_0, 'set_ui'):
        player_0.set_ui(ui)
    if hasattr(player_1, 'set_ui'):
        player_1.set_ui(ui)
    
    # Create game engine
    engine = GameEngine(player_0, player_1, ui)
    
    # Display welcome
    ui.display_message("Welcome to Cribbage!")
    ui.display_message(f"{player_0.get_name()} vs {player_1.get_name()}")
    ui.display_message("")
    
    try:
        # Play game
        engine.initialize()
        
        # Interactive game loop
        while engine.get_state().phase != GamePhase.GAME_OVER:
            state = engine.get_state()
            ui.display_game_state(state)
            
            # Handle different phases
            if state.phase.value == 'deal':
                engine._deal()
                ui.display_message("Cards dealt. Starting discard phase...")
            
            elif state.phase.value == 'discard':
                engine._discard_phase()
                ui.display_message("Discard phase complete. Cutting card...")
            
            elif state.phase.value == 'cut':
                engine._cut_phase()
                if state.cut_card:
                    ui.display_message(f"Cut card: {state.cut_card}")
            
            elif state.phase.value == 'pegging':
                engine._pegging_phase()
                ui.display_message("Pegging phase complete.")
            
            elif state.phase.value == 'show':
                engine._show_phase()
                final_state = engine.get_state()
                ui.display_score(
                    final_state.player_0_score,
                    final_state.player_1_score,
                    player_0.get_name(),
                    player_1.get_name()
                )
                
                if final_state.player_0_show_score is not None:
                    ui.display_message(f"{player_0.get_name()} hand score: {final_state.player_0_show_score}")
                if final_state.player_1_show_score is not None:
                    ui.display_message(f"{player_1.get_name()} hand score: {final_state.player_1_show_score}")
                
                if final_state.phase == GamePhase.GAME_OVER:
                    break
        
        # Game over
        final_state = engine.get_state()
        ui.display_message("\n" + "="*60)
        ui.display_message("GAME OVER!")
        ui.display_score(
            final_state.player_0_score,
            final_state.player_1_score,
            player_0.get_name(),
            player_1.get_name()
        )
        
        if final_state.player_0_score >= GameEngine.WINNING_SCORE:
            ui.display_message(f"{player_0.get_name()} wins!")
        elif final_state.player_1_score >= GameEngine.WINNING_SCORE:
            ui.display_message(f"{player_1.get_name()} wins!")
        else:
            ui.display_message("Game ended in a tie.")
        
    except KeyboardInterrupt:
        ui.display_message("\n\nGame interrupted by user.")
        sys.exit(0)
    except Exception as e:
        ui.display_message(f"\n\nError during game: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

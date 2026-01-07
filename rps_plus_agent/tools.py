"""
ADK Tools for Rock-Paper-Scissors-Plus

These are the explicit ADK tools called by the LLM agent.
They handle all game logic: validation, state mutation, and outcome resolution.

Tools receive ToolContext from ADK which provides access to session state.
"""

import random
from typing import Dict, Any
from google.adk.tools import ToolContext

from .game_state import GameState, RoundResult
from .parser import parse_move, is_valid_move


# Win matrix: key beats values
WIN_MAP = {
    'rock': ['scissors'],
    'paper': ['rock'],
    'scissors': ['paper'],
    'bomb': ['rock', 'paper', 'scissors']  # bomb beats all except bomb
}

# Move emojis for display
MOVE_EMOJI = {
    'rock': '🪨',
    'paper': '📄',
    'scissors': '✂️',
    'bomb': '💣'
}

# Bomb probability by round (increases tension)
BOMB_PROBABILITY = {1: 0.15, 2: 0.30, 3: 0.50}

# State key in session
GAME_STATE_KEY = "game_state"


def _get_game_state(tool_context: ToolContext) -> GameState:
    """Extract GameState from ADK session state, or create new one."""
    state_dict = tool_context.state.get(GAME_STATE_KEY)
    if state_dict:
        return GameState.from_dict(state_dict)
    return GameState()


def _save_game_state(tool_context: ToolContext, game_state: GameState) -> None:
    """Save GameState back to ADK session state."""
    tool_context.state[GAME_STATE_KEY] = game_state.to_dict()


def _generate_bot_move(game_state: GameState) -> str:
    """
    Generate bot move using probabilistic strategy.
    
    NOT machine learning - simple weighted random:
    - Base moves have equal probability
    - Bomb probability increases each round for tension
    """
    # Check if bot can use bomb
    if not game_state.bot_bomb_used:
        bomb_chance = BOMB_PROBABILITY.get(game_state.current_round, 0.3)
        if random.random() < bomb_chance:
            return 'bomb'
    
    # Random base move
    return random.choice(['rock', 'paper', 'scissors'])


def _resolve_outcome(user_move: str, bot_move: str) -> tuple[str, str]:
    """
    Determine round winner and explanation.
    
    Returns:
        (winner, explanation) where winner is 'user', 'bot', or 'draw'
    """
    if user_move == bot_move:
        return ('draw', f"Both chose {user_move}! It's a draw.")
    
    # Check if user wins
    if bot_move in WIN_MAP.get(user_move, []):
        explanations = {
            ('rock', 'scissors'): 'Rock crushes Scissors!',
            ('paper', 'rock'): 'Paper covers Rock!',
            ('scissors', 'paper'): 'Scissors cuts Paper!',
            ('bomb', 'rock'): 'Bomb explodes Rock!',
            ('bomb', 'paper'): 'Bomb destroys Paper!',
            ('bomb', 'scissors'): 'Bomb blasts Scissors!',
        }
        explanation = explanations.get((user_move, bot_move), f'{user_move} beats {bot_move}!')
        return ('user', f"{explanation} You win this round!")
    
    # Bot wins
    explanations = {
        ('rock', 'scissors'): 'Rock crushes Scissors!',
        ('paper', 'rock'): 'Paper covers Rock!',
        ('scissors', 'paper'): 'Scissors cuts Paper!',
        ('bomb', 'rock'): 'Bomb explodes Rock!',
        ('bomb', 'paper'): 'Bomb destroys Paper!',
        ('bomb', 'scissors'): 'Bomb blasts Scissors!',
    }
    explanation = explanations.get((bot_move, user_move), f'{bot_move} beats {user_move}!')
    return ('bot', f"{explanation} Bot wins this round!")


# ============================================================================
# ADK TOOL FUNCTIONS - These are called by the LLM Agent
# ============================================================================

def process_round(user_input: str, tool_context: ToolContext) -> Dict[str, Any]:
    """
    Process a single round of the Rock-Paper-Scissors-Plus game.
    
    This tool handles:
    1. Parsing user's intended move from their input
    2. Validating the move (checking bomb constraint)
    3. Generating bot's move
    4. Resolving the round outcome
    5. Updating game state in session
    
    Args:
        user_input: The user's move or message (e.g., "rock", "I choose scissors", "bomb")
        tool_context: ADK ToolContext providing access to session state
        
    Returns:
        Dict containing round result with moves, winner, explanation, and updated scores
    """
    game_state = _get_game_state(tool_context)
    
    # Check if game already over
    if game_state.game_over:
        return {
            "status": "game_over",
            "message": "The game is already over!",
            "final_result": game_state.final_result,
            "final_score": f"You {game_state.user_score} - {game_state.bot_score} Bot"
        }
    
    # Parse user move from input
    user_move = parse_move(user_input)
    
    # Handle invalid input - wastes the round, bot wins
    if not is_valid_move(user_move):
        bot_move = _generate_bot_move(game_state)
        if bot_move == 'bomb':
            game_state.bot_bomb_used = True
        
        game_state.bot_score += 1
        result = RoundResult(
            round_number=game_state.current_round,
            user_move=user_input[:20],
            bot_move=bot_move,
            winner='bot',
            explanation=f"'{user_input}' is not a valid move! Round wasted - bot wins."
        )
        game_state.add_round_result(result)
        game_state.current_round += 1
        
        if game_state.current_round > 3:
            game_state.determine_final_result()
        
        _save_game_state(tool_context, game_state)
        return {
            "status": "invalid_move",
            "round": result.round_number,
            "your_input": user_input,
            "bot_move": bot_move,
            "winner": "bot",
            "explanation": result.explanation,
            "score": f"You {game_state.user_score} - {game_state.bot_score} Bot",
            "game_over": game_state.game_over,
            "final_result": game_state.final_result
        }
    
    # Check bomb constraint
    if user_move == 'bomb' and game_state.user_bomb_used:
        return {
            "status": "bomb_already_used",
            "message": "You already used your bomb this game! Please choose rock, paper, or scissors.",
            "current_round": game_state.current_round,
            "score": f"You {game_state.user_score} - {game_state.bot_score} Bot"
        }
    
    # Generate bot move
    bot_move = _generate_bot_move(game_state)
    
    # Track bomb usage
    if user_move == 'bomb':
        game_state.user_bomb_used = True
    if bot_move == 'bomb':
        game_state.bot_bomb_used = True
    
    # Resolve outcome
    winner, explanation = _resolve_outcome(user_move, bot_move)
    
    # Update scores
    if winner == 'user':
        game_state.user_score += 1
    elif winner == 'bot':
        game_state.bot_score += 1
    
    # Record round
    result = RoundResult(
        round_number=game_state.current_round,
        user_move=user_move,
        bot_move=bot_move,
        winner=winner,
        explanation=explanation
    )
    game_state.add_round_result(result)
    game_state.current_round += 1
    
    # Check if game over (after 3 rounds)
    if game_state.current_round > 3:
        game_state.determine_final_result()
    
    _save_game_state(tool_context, game_state)
    
    return {
        "status": "success",
        "round": result.round_number,
        "your_move": user_move,
        "bot_move": bot_move,
        "winner": winner,
        "explanation": explanation,
        "score": f"You {game_state.user_score} - {game_state.bot_score} Bot",
        "your_bomb_available": not game_state.user_bomb_used,
        "game_over": game_state.game_over,
        "final_result": game_state.final_result
    }


def get_game_status(tool_context: ToolContext) -> Dict[str, Any]:
    """
    Get current game status and scores.
    
    Call this to check the current state of the game including
    round number, scores, and bomb availability.
    
    Args:
        tool_context: ADK ToolContext providing access to session state
        
    Returns:
        Dict with current round, scores, bomb availability, and game status
    """
    game_state = _get_game_state(tool_context)
    return {
        "current_round": game_state.current_round,
        "total_rounds": 3,
        "your_score": game_state.user_score,
        "bot_score": game_state.bot_score,
        "your_bomb_available": not game_state.user_bomb_used,
        "bot_bomb_available": not game_state.bot_bomb_used,
        "game_over": game_state.game_over,
        "final_result": game_state.final_result,
        "rounds_played": len(game_state.rounds_history)
    }

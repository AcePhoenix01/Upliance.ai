# Rock-Paper-Scissors-Plus AI Game Referee

A CLI game built with **Google ADK** using an LLM Agent (Gemini) as the game referee.

## Quick Start

```bash
pip install google-adk python-dotenv
cp .env.template .env  # Add your Gemini API key
python main.py
```

## State Model

Game state is stored in ADK's session (`tool_context.state`), **NOT in prompts**:

```python
@dataclass
class GameState:
    current_round: int = 1       # Round 1-3
    user_score: int = 0
    bot_score: int = 0
    user_bomb_used: bool = False # Once per game
    bot_bomb_used: bool = False
    game_over: bool = False
    final_result: str = None     # 'user_wins'/'bot_wins'/'draw'
    rounds_history: list = []    # Full round records
```

State persists via `_save_game_state(tool_context, game_state)` after each round.

## Agent/Tool Design

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│ User Input  │────▶│ LLM Agent   │────▶│ ADK Tools    │
│ (CLI)       │     │ (Gemini)    │     │ (Game Logic) │
└─────────────┘     └─────────────┘     └──────┬───────┘
                                               │
                    ┌─────────────┐            │
                    │ Session     │◀───────────┘
                    │ State       │
                    └─────────────┘
```

| Layer | Component | Responsibility |
|-------|-----------|----------------|
| Intent | LLM Agent + `parser.py` | Interpret user moves |
| Logic | `tools.py` | Validate, resolve, mutate state |
| Response | LLM Agent | Natural language output |

### Explicit Tools

1. **`process_round(user_input, tool_context)`** - Validates move, generates bot move, resolves winner, updates state
2. **`get_game_status(tool_context)`** - Returns current scores, round, bomb availability

## Tradeoffs

| Decision | Rationale |
|----------|-----------|
| LLM for intent | Natural language flexibility |
| Tools for logic | Deterministic rules, no hallucination |
| Regex parsing | Fast, handles typos/emojis |
| Probabilistic bot | 15%→30%→50% bomb chance creates tension |

## Future Improvements

- Persistent sessions via `DatabaseSessionService`
- Unit tests with pytest
- Web UI using `adk web`
- Player statistics tracking
- Difficulty levels

## Game Rules

- **Best of 3** rounds
- **Moves**: rock, paper, scissors, bomb
- **Bomb**: Beats all (once per player)
- **Invalid input**: Wastes round, bot wins

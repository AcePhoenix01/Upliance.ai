"""
Game State Model for Rock-Paper-Scissors-Plus

State is stored in ADK session, NOT in prompts.
This ensures persistence across turns without relying on conversation history.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional


@dataclass
class RoundResult:
    """Result of a single round."""
    round_number: int
    user_move: str
    bot_move: str
    winner: str  # 'user', 'bot', or 'draw'
    explanation: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GameState:
    """
    Complete game state - stored in session.state["game_state"]
    
    This is the authoritative source of truth for:
    - Round progression (1-3)
    - Scores
    - Bomb usage tracking
    - Game completion status
    """
    current_round: int = 1
    user_score: int = 0
    bot_score: int = 0
    user_bomb_used: bool = False
    bot_bomb_used: bool = False
    game_over: bool = False
    final_result: Optional[str] = None  # 'user_wins', 'bot_wins', 'draw'
    rounds_history: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GameState":
        """Create GameState from dictionary."""
        return cls(**data)

    def add_round_result(self, result: RoundResult) -> None:
        """Record a completed round."""
        self.rounds_history.append(result.to_dict())

    def determine_final_result(self) -> str:
        """Determine game winner after 3 rounds."""
        if self.user_score > self.bot_score:
            self.final_result = "user_wins"
        elif self.bot_score > self.user_score:
            self.final_result = "bot_wins"
        else:
            self.final_result = "draw"
        self.game_over = True
        return self.final_result

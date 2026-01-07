"""
Move Parser - Regex-based Intent Understanding

Uses regex patterns to interpret user input without requiring an LLM.
Handles variations like "I choose rock", "ROCK", "i'll go with paper", etc.
"""

import re
from typing import Optional


# Move patterns with word boundaries to avoid false positives
# Priority order: bomb > scissors > paper > rock (special moves first)
MOVE_PATTERNS = {
    'bomb': re.compile(r'\b(bombs?|b[o0]+m+|expl[o0]s[i1]ve?|nukes?|bl[a4]st)\b|💣', re.IGNORECASE),
    'scissors': re.compile(r'\b(scissors?|sc[i1]ss?[o0]rs?|cuts?|sn[i1]ps?)\b|✂️', re.IGNORECASE),
    'paper': re.compile(r'\b(papers?|p[a4]p[e3]r?|sheets?)\b|📄', re.IGNORECASE),
    'rock': re.compile(r'\b(rocks?|r[o0]ck?|st[o0]ne?s?)\b|🪨', re.IGNORECASE),
}

# Valid moves set
VALID_MOVES = {'rock', 'paper', 'scissors', 'bomb'}


def parse_move(user_input: str) -> Optional[str]:
    """
    Parse user input to extract intended move.
    
    Args:
        user_input: Raw user input string
        
    Returns:
        Normalized move name ('rock', 'paper', 'scissors', 'bomb') or None if invalid
        
    Examples:
        >>> parse_move("I choose rock")
        'rock'
        >>> parse_move("SCISSORS!")
        'scissors'
        >>> parse_move("💣")
        'bomb'
        >>> parse_move("banana")
        None
    """
    if not user_input or not isinstance(user_input, str):
        return None
    
    normalized = user_input.strip().lower()
    
    # Fast path: exact match
    if normalized in VALID_MOVES:
        return normalized
    
    # Regex matching with priority order
    for move, pattern in MOVE_PATTERNS.items():
        if pattern.search(user_input):
            return move
    
    return None


def is_valid_move(move: Optional[str]) -> bool:
    """Check if a parsed move is valid."""
    return move in VALID_MOVES

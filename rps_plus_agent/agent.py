"""
RPS Plus Agent - Google ADK LLM Agent Implementation

This module defines the ADK Agent that uses Gemini to:
1. Understand user intent
2. Call game logic tools
3. Generate natural responses
"""

from google.adk.agents import Agent
from .tools import process_round, get_game_status


# Agent instructions - rules in ≤5 lines as required
AGENT_INSTRUCTION = """You are the referee for Rock-Paper-Scissors-Plus. Rules:
1. Valid moves: rock, paper, scissors, bomb
2. Rock beats scissors, scissors beats paper, paper beats rock
3. Bomb beats everything EXCEPT bomb vs bomb = draw
4. Each player can use bomb ONLY ONCE per game
5. Best of 3 rounds - INVALID INPUT WASTES THE ROUND (bot wins)

IMPORTANT: When user provides ANY input during gameplay, ALWAYS call process_round with their exact input.
Do NOT ask for clarification - the tool will handle invalid moves by awarding the round to bot.
After each round, state: round number, both moves, winner, current score.
If game is over, announce the final winner."""


# Create the ADK Agent with tools
root_agent = Agent(
    name="rps_plus_referee",
    model="gemini-2.5-flash-lite",
    description="AI referee for Rock-Paper-Scissors-Plus game",
    instruction=AGENT_INSTRUCTION,
    tools=[process_round, get_game_status],
)

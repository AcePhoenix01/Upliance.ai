#!/usr/bin/env python3
"""
Rock-Paper-Scissors-Plus AI Game Referee
=========================================

A CLI game using Google ADK with LLM Agent (Gemini).
Best of 3 rounds with bomb special move.

Usage:
    python main.py

Requirements:
    pip install google-adk python-dotenv
    
Environment:
    Set GOOGLE_API_KEY in .env or environment
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from rps_plus_agent.agent import root_agent


# Load environment variables
load_dotenv()


async def run_game():
    """
    Main game loop using ADK Runner with LLM Agent.
    
    Architecture:
    1. InMemorySessionService manages session state
    2. Runner orchestrates agent execution
    3. LLM Agent (Gemini) interprets user input and calls tools
    4. Tools handle game logic and update session state
    """
    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        print("=" * 60)
        print("ERROR: GOOGLE_API_KEY not found!")
        print("=" * 60)
        print("\nTo run this game, you need a Gemini API key:")
        print("1. Go to https://aistudio.google.com/apikey")
        print("2. Create an API key")
        print("3. Create a .env file with: GOOGLE_API_KEY=your_key_here")
        print("   Or set it as an environment variable")
        print("\n")
        return
    
    # Initialize ADK session service
    session_service = InMemorySessionService()
    
    # Create a new session for this game
    session = await session_service.create_session(
        app_name="rps_plus",
        user_id="player1"
    )
    
    # Initialize ADK Runner with the agent
    runner = Runner(
        agent=root_agent,
        app_name="rps_plus",
        session_service=session_service
    )
    
    print("=" * 60)
    print("     ROCK-PAPER-SCISSORS-PLUS - AI Referee")
    print("=" * 60)
    print("\nWelcome! I'm your AI referee powered by Gemini.")
    print("Type your move (rock/paper/scissors/bomb) or ask me anything!")
    print("Type 'quit' to exit.\n")
    
    # Start the game by asking the agent to explain rules
    initial_response = runner.run(
        user_id="player1",
        session_id=session.id,
        new_message=types.Content(
            role="user",
            parts=[types.Part(text="Let's play! Please explain the rules briefly and start the game.")]
        )
    )
    
    # Print initial response
    for event in initial_response:
        if event.is_final_response():
            if event.content and event.content.parts:
                print(f"\nReferee: {event.content.parts[0].text}\n")
    
    # Game loop
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nGame interrupted. Thanks for playing!")
            break
        
        if not user_input:
            continue
            
        if user_input.lower() in ('quit', 'exit', 'q'):
            print("\nThanks for playing! Goodbye!")
            break
        
        # Send user input to agent via Runner
        response = runner.run(
            user_id="player1",
            session_id=session.id,
            new_message=types.Content(
                role="user",
                parts=[types.Part(text=user_input)]
            )
        )
        
        # Print agent response
        for event in response:
            if event.is_final_response():
                if event.content and event.content.parts:
                    print(f"\nReferee: {event.content.parts[0].text}\n")


def main():
    """Entry point - runs the async game loop."""
    asyncio.run(run_game())


if __name__ == "__main__":
    main()

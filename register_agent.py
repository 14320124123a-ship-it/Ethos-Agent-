#!/usr/bin/env python3
"""
Script to register the Ethos Agent with Agentverse.
This script provides information about how to manually register your agent.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def show_registration_info():
    """Display information needed to manually register the agent with Agentverse."""
    
    # Get required environment variables
    agentverse_key = os.getenv("AGENTVERSE_KEY")
    agent_seed_phrase = os.getenv("AGENT_SEED_PHRASE")
    agent_name = os.getenv("AGENTVERSE_AGENT_NAME", "Ethos Agent")
    public_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
    chat_endpoint = os.getenv("CHAT_PROTOCOL_PUBLIC_URL", f"{public_url}/chat")
    
    print("=" * 60)
    print("ETHOS AGENT REGISTRATION INFORMATION")
    print("=" * 60)
    print(f"Agent Name: {agent_name}")
    print(f"Chat Endpoint: {chat_endpoint}")
    
    # Handle potentially None values
    if agentverse_key:
        print(f"Agentverse Key: {agentverse_key[:20]}... (hidden for security)")
    else:
        print("Agentverse Key: NOT SET")
        
    if agent_seed_phrase:
        print(f"Agent Seed Phrase: {agent_seed_phrase[:20]}... (hidden for security)")
    else:
        print("Agent Seed Phrase: NOT SET")
        
    print("=" * 60)
    print("\nTo register your agent manually:")
    print("1. Go to https://agentverse.ai/")
    print("2. Navigate to your agent's settings or create a new agent")
    print("3. Enter the following information:")
    print(f"   - Agent Name: {agent_name}")
    print(f"   - Chat Endpoint: {chat_endpoint}")
    print("   - Enable Chat Protocol: Yes")
    print("4. Use the full AGENTVERSE_KEY and AGENT_SEED_PHRASE from your .env file")
    print("\nNote: The AGENTVERSE_KEY and AGENT_SEED_PHRASE have already been")
    print("updated in your .env file and Fly.io secrets.")

if __name__ == "__main__":
    show_registration_info()
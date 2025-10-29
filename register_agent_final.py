#!/usr/bin/env python3
"""
Script to register the Ethos Agent with Agentverse using the provided credentials.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def register_agent():
    """Register the Ethos Agent with Agentverse."""
    
    # Check if required environment variables are set
    agentverse_key = os.getenv("AGENTVERSE_KEY")
    agent_seed_phrase = os.getenv("AGENT_SEED_PHRASE")
    
    if not agentverse_key:
        print("ERROR: AGENTVERSE_KEY environment variable is not set")
        return False
        
    if not agent_seed_phrase:
        print("ERROR: AGENT_SEED_PHRASE environment variable is not set")
        return False
    
    print("Environment variables found:")
    print(f"AGENTVERSE_KEY: {agentverse_key[:20]}... (hidden for security)")
    print(f"AGENT_SEED_PHRASE: {agent_seed_phrase[:20]}... (hidden for security)")
    
    # Try to import the registration module
    try:
        from uagents_core.utils.registration import (
            register_chat_agent,
            RegistrationRequestCredentials,
        )
        print("Successfully imported registration module")
    except ImportError as e:
        print(f"Failed to import registration module: {e}")
        print("Please ensure uagents_core is installed: pip install uagents-core")
        return False
    except Exception as e:
        print(f"Unexpected error importing registration module: {e}")
        return False
    
    try:
        print("Registering agent with Agentverse...")
        print("Agent name: Ethosagent")
        print("Chat endpoint: https://ethos-agent.fly.dev/chat")
        
        # Register the agent with Agentverse
        response = register_chat_agent(
            "Ethosagent",
            "https://ethos-agent.fly.dev/chat",
            active=True,
            credentials=RegistrationRequestCredentials(
                agentverse_api_key=os.environ["AGENTVERSE_KEY"],
                agent_seed_phrase=os.environ["AGENT_SEED_PHRASE"],
            ),
        )
        
        print("Agent registered successfully!")
        print(f"Response: {response}")
        return True
        
    except Exception as e:
        print(f"Failed to register agent: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Ethos Agent Registration Script")
    print("=" * 40)
    
    success = register_agent()
    
    if success:
        print("\nRegistration completed successfully!")
    else:
        print("\nRegistration failed. Please check the error messages above.")
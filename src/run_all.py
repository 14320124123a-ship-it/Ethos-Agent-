#!/usr/bin/env python3
import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv()

from src.agents.consensus import consensus_agent
from src.agents.ethics import ethics_agent
from src.agents.researcher import researcher
from src.agents.summarizer import summarizer_agent
from src.agents.verifier import verifier_agent


async def run_agent(agent_module: str, agent_name: str):
    try:
        module: object = __import__(f"src.agents.{agent_module}", fromlist=[agent_name])
        agent: object = getattr(module, agent_name)

        address: str = str(getattr(agent, 'address', 'unknown'))
        print(f"Starting {agent_name} at {address}")

        run_method = getattr(agent, 'run_async', None)
        if run_method:
            await run_method()
    except BaseException as e:
        print(f"Error running {agent_name}: {e}")


async def main():
    print("Ethos Agent Addresses:")
    print(f"Researcher: {researcher.address}")
    print(f"Ethics: {ethics_agent.address}")
    print(f"Verifier: {verifier_agent.address}")
    print(f"Consensus: {consensus_agent.address}")
    print(f"Summarizer: {summarizer_agent.address}")
    
    base_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8080")
    chat_url = os.getenv("CHAT_PROTOCOL_PUBLIC_URL", f"{base_url}/chat")
    print(f"Public Bridge URL: {chat_url}")
    print("-" * 50)

    os.environ["ETHICS_AGENT_ADDRESS"] = ethics_agent.address
    os.environ["VERIFIER_AGENT_ADDRESS"] = verifier_agent.address
    os.environ["CONSENSUS_AGENT_ADDRESS"] = consensus_agent.address
    os.environ["SUMMARIZER_AGENT_ADDRESS"] = summarizer_agent.address

    _ = await asyncio.gather(
        researcher.run_async(),
        ethics_agent.run_async(),
        verifier_agent.run_async(),
        consensus_agent.run_async(),
        summarizer_agent.run_async(),
        return_exceptions=True,
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down agents...")
        sys.exit(0)
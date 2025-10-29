#!/usr/bin/env python3
import argparse
import asyncio
import os
import sys
import subprocess
import time
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv()

from src.common.public_bridge import run_public_bridge


def run_standalone():
    public_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8080")
    chat_url = os.getenv("CHAT_PROTOCOL_PUBLIC_URL", f"{public_url}/chat")
    port = os.getenv("PUBLIC_PORT", "8080")
    
    print(f"Starting Ethos Agent Public Bridge (standalone mode)...")
    print(f"Public Base URL: {public_url}")
    print(f"Chat Endpoint: {chat_url}")
    print(f"Port: {port}")
    print(f"Health check: {public_url}/healthz")
    run_public_bridge()


def run_embedded():
    print("Starting Ethos Agent with Public Bridge (embedded mode)...")
    
    try:
        from src.agents.researcher import researcher
        from src.agents.ethics import ethics_agent
        from src.agents.verifier import verifier_agent
        from src.agents.consensus import consensus_agent
        from src.agents.summarizer import summarizer_agent
        
        print("Ethos Agent Addresses:")
        print(f"Researcher: {researcher.address}")
        print(f"Ethics: {ethics_agent.address}")
        print(f"Verifier: {verifier_agent.address}")
        print(f"Consensus: {consensus_agent.address}")
        print(f"Summarizer: {summarizer_agent.address}")
    except ImportError:
        print("Warning: Could not import agent addresses")

    from src.run_all import main as run_all_main

    def run_both():
        print("Starting public bridge in separate process...")
        
        current_file = os.path.abspath(__file__)
        
        bridge_process = subprocess.Popen([
            sys.executable, current_file, "--mode", "standalone"
        ])
        
        time.sleep(3)
        
        if bridge_process.poll() is None:
            print("Public bridge started successfully")
        else:
            print("Warning: Public bridge may not have started properly")
            print(f"Bridge process exit code: {bridge_process.poll()}")

        try:
            print("Starting agents...")
            asyncio.run(run_all_main())
        finally:
            print("Stopping public bridge...")
            bridge_process.terminate()
            try:
                bridge_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                bridge_process.kill()

    run_both()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Ethos Agent Public Bridge")
    parser.add_argument(
        "--mode",
        choices=["standalone", "embedded"],
        default="standalone",
        help="Run mode: standalone (only bridge) or embedded (bridge + agents)",
    )

    args = parser.parse_args()

    mode: str = str(args.mode)
    if mode == "standalone":
        run_standalone()
    else:
        run_embedded()
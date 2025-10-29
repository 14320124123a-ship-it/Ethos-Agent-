#!/usr/bin/env python3

import argparse
import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import aiohttp
from dotenv import load_dotenv

_ = load_dotenv()


async def ping():
    base_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8080")
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{base_url}/healthz") as response:
                if response.status == 200:
                    data: dict[str, str] = await response.json()
                    print(f"OK: {data}")
                else:
                    print(f"Error: {response.status}")
        except Exception as e:
            print(f"Error connecting to {base_url}/healthz: {e}")


async def send_message(message: str):
    base_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8080")
    async with aiohttp.ClientSession() as session:
        try:
            payload = {"text": message, "sender": "cli_user"}
            async with session.post(f"{base_url}/chat", json=payload) as response:
                if response.status == 200:
                    data: dict[str, str] = await response.json()
                    ack_value: str = str(data.get('ack', ''))
                    print(f"Ack ID: {ack_value}")
                else:
                    print(f"Error: {response.status}")
        except Exception as e:
            print(f"Error sending message to {base_url}/chat: {e}")


async def echo_callback():
    print("Echo mode: Listening for callback messages...")
    print("This is a placeholder. In a real implementation, this would listen for callbacks.")


def main():
    parser = argparse.ArgumentParser(description="Ethos Agent Public Bridge CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    _ = subparsers.add_parser("ping", help="Ping the healthz endpoint")

    send_parser = subparsers.add_parser("send", help="Send a message to the chat endpoint")
    _ = send_parser.add_argument("message", help="Message to send")

    _ = subparsers.add_parser("echo", help="Echo callback messages")

    args = parser.parse_args()
    command: str = str(args.command) if args.command else ""

    if command == "ping":
        asyncio.run(ping())
    elif command == "send":
        message: str = str(args.message) if args.message else ""
        asyncio.run(send_message(message))
    elif command == "echo":
        asyncio.run(echo_callback())
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
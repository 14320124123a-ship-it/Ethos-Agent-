#!/usr/bin/env python3
import asyncio
import os
import sys
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

from src.common.chat_utils import encode_json_payload
from src.common.models import EthicsEvalRequest

_ = load_dotenv()

test_agent = Agent(
    name="Ethos Test Client",
    seed="ethos_test_client_seed",
    port=8006,
    endpoint=["http://localhost:8006/submit"],
    log_level="INFO",
)

chat_protocol = Protocol(
    name=chat_protocol_spec.name,
    version=chat_protocol_spec.version,
    spec=chat_protocol_spec
)

try:
    test_agent.include(chat_protocol)
except AttributeError:
    print("Warning: Protocol verification not available in this uAgents version")

responses: list[dict[str, str | list[object]]] = []


@test_agent.on_message(model=ChatMessage)
async def handle_response(ctx: Context, sender: str, msg: ChatMessage):
    responses.append({"sender": str(sender), "content": list(msg.content)})
    ctx.logger.info(f"Received response from {sender}: {msg.content}")


async def run_smoke_test():
    print("Smoke test started - testing basic functionality")
    
    test_text = "This document contains sensitive personal information and requires user consent before processing."
    request = EthicsEvalRequest(
        id=str(uuid.uuid4()),
        input_text=test_text,
        requested_checks=["privacy", "fairness", "safety"],
    )
    print(f"✓ Created EthicsEvalRequest: {request.id}")
    
    payload = encode_json_payload(request.model_dump())
    print(f"✓ Encoded payload: {payload[:50]}...")
    
    chat_msg = ChatMessage(content=[TextContent(text=payload)])
    print(f"✓ Created ChatMessage with content length: {len(chat_msg.content)}")
    
    print("\nSmoke test completed successfully!")
    print("Note: Full agent communication test requires running agents.")
    print("\nTo test full functionality:")
    print("1. Run 'python src/run_all.py' in one terminal")
    print("2. Run 'python src/run_public.py --mode standalone' in another terminal")
    print("3. Send a test message using curl:")
    print("   curl -X POST http://localhost:8080/chat \\")
    print('   -H "Content-Type: application/json" \\')
    print('   -d \'{"text": "This document contains sensitive personal information and requires user consent before processing."}\'')
    print("\nExpected response: A JSON object with an 'ack' field confirming receipt")


if __name__ == "__main__":
    try:
        asyncio.run(run_smoke_test())
    except KeyboardInterrupt:
        print("\nSmoke test interrupted")
        sys.exit(0)
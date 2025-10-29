from datetime import datetime
from uuid import uuid4
import json
import os
import requests
import hmac
import hashlib

from uagents import Context, Protocol, Agent
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    StartSessionContent,
    TextContent,
    chat_protocol_spec,
)

##
### Ethos Agent for Agentverse
##
## This agent connects Ethos Agent to Agentverse, enabling ethical AI analysis
## of messages through the Ethos Agent system.
##
## SETUP INSTRUCTIONS:
## 1. This file is pre-configured with your Ethos Agent settings
## 2. You may customize the AGENT_SEED for additional security
##

def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    if end_session:
        content = [TextContent(type="text", text=text), EndSessionContent(type="end-session")]
    else:
        content = [TextContent(type="text", text=text)]
    # Use dict to avoid type issues
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=list(content))

# Ethos Agent configuration - Pre-configured from your .env
ETHOS_AGENT_URL = os.getenv("ETHOS_AGENT_URL", "https://ethos-agent.fly.dev")
CHAT_PROTOCOL_SECRET = "4af086a16699d8b1d0d8f581102e5e0d0df48c60165ad4e757ad073010b5560b"  # From your .env

# Create HTTP client session
session = requests.Session()

# Agent configuration - You may customize the seed for additional security
AGENT_NAME = "Ethos Agent"
AGENT_SEED = "ethos_agent_unique_seed_2025"  # You can customize this

agent = Agent(
    name=AGENT_NAME,
    seed=AGENT_SEED,
    port=8000,
    endpoint=["http://localhost:8000/submit"],
)

# We create a new protocol which is compatible with the chat protocol spec
protocol = Protocol(spec=chat_protocol_spec)


def create_signature(payload: dict) -> str:
    """Create HMAC signature for the payload"""
    if not CHAT_PROTOCOL_SECRET:
        raise ValueError("CHAT_PROTOCOL_SECRET not configured")
    
    secret = CHAT_PROTOCOL_SECRET.encode()
    body = json.dumps(payload, separators=(',', ':'), sort_keys=True).encode()
    return hmac.new(secret, body, hashlib.sha256).hexdigest()


def extract_text_content(msg: ChatMessage) -> str:
    """Extract text content from various message formats"""
    # Try the built-in text() method first
    try:
        text = msg.text()
        if text:
            return text.strip()
    except:
        pass
    
    # If that doesn't work, try to extract from content manually
    if hasattr(msg, 'content') and msg.content:
        for item in msg.content:
            # Check if it's a TextContent object
            if hasattr(item, 'type') and getattr(item, 'type', None) == "text":
                if hasattr(item, 'text'):
                    text = getattr(item, 'text', '')
                    if text:
                        return text.strip()
            # Check if it's a dict-like object
            elif isinstance(item, dict) and item.get('type') == 'text':
                text = item.get('text', '')
                if text:
                    return text.strip()
    
    return ""


# Handle incoming chat messages
@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    # Send acknowledgement
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id),
    )

    # Handle session start
    if any(isinstance(item, StartSessionContent) for item in msg.content):
        await ctx.send(
            sender,
            create_text_chat("Hi! I'm the Ethos Agent, here to help evaluate the ethical implications of AI and research queries. How can I assist you?", end_session=False),
        )

    # Extract text content using our more robust method
    text = extract_text_content(msg)
    if not text:
        # Don't send a response for empty messages to avoid the automatic message
        return

    try:
        # Prepare payload for Ethos Agent
        payload = {
            "text": text,
            "sender": sender
        }
        
        # Create signature
        signature = create_signature(payload)
        
        # Send request to Ethos Agent
        headers = {
            "X-Chat-Sig": signature,
            "Content-Type": "application/json"
        }
        
        response = session.post(
            f"{ETHOS_AGENT_URL}/chat",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            response_data = response.json()
            ethos_response = response_data.get("response", "Ethos Agent analysis completed.")
            await ctx.send(sender, create_text_chat(ethos_response, end_session=True))
        else:
            error_msg = f"Error contacting Ethos Agent service. Status code: {response.status_code}"
            await ctx.send(sender, create_text_chat(error_msg, end_session=True))
            
    except Exception as e:
        ctx.logger.exception('Error querying Ethos Agent')
        response = f"An error occurred while processing your request with Ethos Agent. Please try again later. Error: {str(e)}"
        await ctx.send(sender, create_text_chat(response, end_session=True))


# Handle acknowledgements (optional)
@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


# Attach the protocol to the agent
agent.include(protocol, publish_manifest=True)
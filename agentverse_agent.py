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
## DOLDURULMASI GEREKEN ALANLAR:
## 1. CHAT_PROTOCOL_SECRET: Ethos Agent'ın .env dosyasındaki CHAT_PROTOCOL_SECRET değeri
## 2. AGENT_SEED: Agentverse'de kullanmak için benzersiz bir seed phrase
## 3. ETHOS_AGENT_URL: Ethos Agent'ın çalıştığı URL (varsayılan olarak https://ethos-agent.fly.dev)
##

def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    if end_session:
        content = [TextContent(type="text", text=text), EndSessionContent(type="end-session")]
    else:
        content = [TextContent(type="text", text=text)]
    # Use dict to avoid type issues
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=list(content))

# Ethos Agent configuration
# TODO: Burayı Ethos Agent'ın gerçek CHAT_PROTOCOL_SECRET değeriyle değiştirin
ETHOS_AGENT_URL = os.getenv("ETHOS_AGENT_URL", "https://ethos-agent.fly.dev")
CHAT_PROTOCOL_SECRET = os.getenv("CHAT_PROTOCOL_SECRET", "YOUR_ACTUAL_CHAT_PROTOCOL_SECRET_HERE")

# Create HTTP client session
session = requests.Session()

# Agent configuration - UPDATE THESE VALUES FOR YOUR AGENT
# TODO: Benzersiz bir agent adı belirleyin
AGENT_NAME = "Ethos Agent"
# TODO: Güvenli bir seed phrase oluşturun veya mevcut birini kullanın
AGENT_SEED = "YOUR_UNIQUE_AGENT_SEED_PHRASE_HERE"

agent = Agent(
    name=AGENT_NAME,
    seed=AGENT_SEED,
    port=8000,
    endpoint=["http://localhost:8000/submit"],
)

# We create a new protocol which is compatible with the chat protocol spec. This ensures
# compatibility between agents
protocol = Protocol(spec=chat_protocol_spec)


def create_signature(payload: dict) -> str:
    """Create HMAC signature for the payload"""
    if not CHAT_PROTOCOL_SECRET:
        raise ValueError("CHAT_PROTOCOL_SECRET not configured")
    
    secret = CHAT_PROTOCOL_SECRET.encode()
    body = json.dumps(payload, separators=(',', ':'), sort_keys=True).encode()
    return hmac.new(secret, body, hashlib.sha256).hexdigest()


# We define the handler for the chat messages that are sent to your agent
@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    # send the acknowledgement for receiving the message
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id),
    )

    # 2) greet if a session starts
    if any(isinstance(item, StartSessionContent) for item in msg.content):
        await ctx.send(
            sender,
            create_text_chat("Hi! I'm the Ethos Agent, here to help evaluate the ethical implications of AI and research queries. How can I assist you?", end_session=False),
        )

    text = msg.text()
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


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    # we are not interested in the acknowledgements for this example, but they can be useful to
    # implement read receipts, for example.
    pass


# attach the protocol to the agent
agent.include(protocol, publish_manifest=True)
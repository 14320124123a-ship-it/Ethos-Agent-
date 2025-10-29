import json
import os
import uuid

from uagents import Context
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
)


def get_asi1_api_key() -> str | None:
    return os.getenv("ASI1_API_KEY")


def create_chat_message(text: str) -> ChatMessage:
    return ChatMessage(
        content=[TextContent(text=text)]
    )


def acknowledge(ctx: Context, msg_id: str) -> ChatAcknowledgement:
    try:
        ack = ChatAcknowledgement(
            acknowledged_msg_id=uuid.UUID(msg_id),
        )
    except ValueError:
        ack = ChatAcknowledgement(
            acknowledged_msg_id=uuid.uuid4(),
        )
    ctx.logger.info(f"Sending acknowledgement for message {msg_id}")
    return ack


def encode_json_payload(payload: dict[str, str]) -> str:
    return json.dumps(payload, default=str)


def decode_json_payload(payload_str: str) -> dict[str, str]:
    result: dict[str, object] = json.loads(payload_str)
    string_result: dict[str, str] = {key: str(value) for key, value in result.items()}
    return string_result
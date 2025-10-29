import os

from dotenv import load_dotenv
load_dotenv()

import aiohttp
from uagents import Agent, Context, Protocol
from uagents.setup import fund_agent_if_low
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

from src.common.chat_utils import acknowledge, decode_json_payload
from src.common.models import ConsensusReport

AGENT_SEED = os.getenv("AGENT_SEED_SUMMARIZER", "ethos_summarizer_seed")

summarizer_agent = Agent(
    name="Ethos Summarizer",
    seed=AGENT_SEED,
    port=8005,
    endpoint=["http://localhost:8005/submit"],
    log_level=os.getenv("LOG_LEVEL", "INFO"),
)

chat_protocol = Protocol(
    name=chat_protocol_spec.name,
    version=chat_protocol_spec.version,
    spec=chat_protocol_spec
)

try:
    summarizer_agent.include(chat_protocol, publish_manifest=True)  # type: ignore
except (AttributeError, RuntimeError):
    print("Warning: Protocol verification not available in this uAgents version")


def create_summary(consensus_report: ConsensusReport) -> str:
    percentage = int(consensus_report.final_score * 100)

    if consensus_report.verdict == "pass":
        guidance = f"✅ PASS ({percentage}%): {consensus_report.guidance}"
    elif consensus_report.verdict == "fail":
        guidance = f"❌ FAIL ({percentage}%): {consensus_report.guidance}"
    else:
        guidance = f"⚠️  UNCERTAIN ({percentage}%): {consensus_report.guidance}"

    if consensus_report.highlights:
        highlights = ", ".join(consensus_report.highlights[:3])
        guidance += f"\nKey considerations: {highlights}"

    return guidance


async def post_to_callback(callback_url: str, message: str, verdict: str):
    if not callback_url:
        return

    try:
        async with aiohttp.ClientSession() as session:
            payload = {"message": message, "agent": "Ethos Summarizer", "verdict": verdict}
            async with session.post(callback_url, json=payload) as response:
                if response.status == 200:
                    print(f"Successfully posted to callback URL: {callback_url}")
                else:
                    print(f"Failed to post to callback URL: {response.status}")
    except Exception as e:
        print(f"Error posting to callback URL: {str(e)}")


@summarizer_agent.on_message(model=ChatMessage)
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    ctx.logger.info(f"Summarizer agent received message from {sender}")

    ack = acknowledge(ctx, str(msg.msg_id))  # type: ignore
    _ = await ctx.send(sender, ack)

    if isinstance(msg.content, TextContent):
        try:
            payload = decode_json_payload(msg.content.text)
            
            try:
                id_val: str = str(payload.get("id", ""))
                final_score_val: float = float(payload.get("final_score", 0.0))
                confidence_val: float = float(payload.get("confidence", 0.0))
                verdict_val: str = str(payload.get("verdict", ""))
                highlights_data = payload.get("highlights", [])
                if isinstance(highlights_data, list):
                    highlights_val: list[str] = [str(item) for item in highlights_data]
                elif highlights_data:
                    highlights_val = [str(highlights_data)]
                else:
                    highlights_val = []
                guidance_val: str = str(payload.get("guidance", ""))
                
                consensus_report = ConsensusReport(
                    id=id_val,
                    final_score=final_score_val,
                    confidence=confidence_val,
                    verdict=verdict_val,
                    highlights=highlights_val,
                    guidance=guidance_val
                )
            except (ValueError, TypeError) as e:
                ctx.logger.error(f"Error converting ConsensusReport payload: {e}")
                raise

            ctx.logger.info(f"Processing consensus report: {consensus_report.id}")

            summary = create_summary(consensus_report)

            callback_url = os.getenv("CALLBACK_DEFAULT_URL")

            if os.getenv("ASI_ONE_ENABLED", "false").lower() == "true" and callback_url:
                await post_to_callback(callback_url, summary, consensus_report.verdict)

            response_msg = ChatMessage(
                content=[TextContent(text=summary)],
            )

            ctx.logger.info(f"Sending summary for consensus report {consensus_report.id}")
            _ = await ctx.send(sender, response_msg)

        except Exception as e:
            ctx.logger.error(f"Error processing consensus report: {str(e)}")

fund_agent_if_low(str(summarizer_agent.wallet.address()))  # type: ignore

if __name__ == "__main__":
    summarizer_agent.run()
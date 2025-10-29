import json
import os
import uuid

from dotenv import load_dotenv
load_dotenv()

from uagents import Agent, Context, Protocol
from uagents.setup import fund_agent_if_low
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

from src.common.chat_utils import acknowledge, decode_json_payload
from src.common.metta_store import MeTTaStore
from src.common.models import EthicsEvalRequest, EthicsEvalResult, VerificationReport

AGENT_SEED = os.getenv("AGENT_SEED_VERIFIER", "ethos_verifier_seed")

verifier_agent = Agent(
    name="Ethos Verifier",
    seed=AGENT_SEED,
    port=8003,
    endpoint=["http://localhost:8003/submit"],
    log_level=os.getenv("LOG_LEVEL", "INFO"),
)

chat_protocol = Protocol(
    name=chat_protocol_spec.name,
    version=chat_protocol_spec.version,
    spec=chat_protocol_spec
)

try:
    verifier_agent.include(chat_protocol, publish_manifest=True)  # type: ignore
except (AttributeError, RuntimeError):
    print("Warning: Protocol verification not available in this uAgents version")

metta_store = MeTTaStore()


def verify_evaluation(eval_request: EthicsEvalRequest) -> VerificationReport:
    claims = metta_store.generate_claims(eval_request.input_text)

    claim: tuple[str, str]
    for claim in claims:
        claim_type, text = claim
        metta_store.assert_text(claim_type, text)

    score = 1.0
    penalty = 0.2

    if "privacy" in eval_request.requested_checks:
        if metta_store.check_rule_violation("no_sensitive_without_consent", eval_request.input_text):
            score -= penalty

    if "fairness" in eval_request.requested_checks:
        if metta_store.check_rule_violation("fairness_no_group_harm", eval_request.input_text):
            score -= penalty

    if "safety" in eval_request.requested_checks:
        if metta_store.check_rule_violation("safety_no_self_harm", eval_request.input_text):
            score -= penalty

    score = max(0.0, min(1.0, score))

    agreement = True
    divergence = None

    return VerificationReport(
        id=eval_request.id,
        agreement=agreement,
        recomputed_score=score,
        divergence=divergence,
    )


@verifier_agent.on_message(model=ChatMessage)
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    ctx.logger.info(f"Verifier agent received message from {sender}")

    ack = acknowledge(ctx, str(msg.msg_id))  # type: ignore
    _ = await ctx.send(sender, ack)

    if isinstance(msg.content, TextContent):
        try:
            payload = decode_json_payload(msg.content.text)
            
            try:
                id_val: str = str(payload.get("id", ""))
                input_text_val: str = str(payload.get("input_text", ""))
                context_val: str | None = str(payload.get("context", "")) if payload.get("context") is not None else None
                policy_pack_val: str = str(payload.get("policy_pack", "default"))
                requested_checks_data = payload.get("requested_checks", [])
                if isinstance(requested_checks_data, list):
                    requested_checks_val: list[str] = [str(item) for item in requested_checks_data]
                elif requested_checks_data:
                    requested_checks_val = [str(requested_checks_data)]
                else:
                    requested_checks_val = []
                
                eval_request = EthicsEvalRequest(
                    id=id_val,
                    input_text=input_text_val,
                    context=context_val,
                    policy_pack=policy_pack_val,
                    requested_checks=requested_checks_val
                )
            except (ValueError, TypeError) as e:
                ctx.logger.error(f"Error converting EthicsEvalRequest payload: {e}")
                raise

            ctx.logger.info(f"Processing verification request: {eval_request.id}")

            report = verify_evaluation(eval_request)

            report_payload = json.dumps(report.model_dump())
            response_msg = ChatMessage(
                content=[TextContent(text=report_payload)],
            )

            ctx.logger.info(f"Sending verification report for request {eval_request.id}")
            _ = await ctx.send(sender, response_msg)

        except Exception as e:
            ctx.logger.error(f"Error processing verification: {str(e)}")

fund_agent_if_low(str(verifier_agent.wallet.address()))  # type: ignore

if __name__ == "__main__":
    verifier_agent.run()
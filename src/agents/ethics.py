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
from src.common.models import EthicsEvalRequest, EthicsEvalResult

AGENT_SEED = os.getenv("AGENT_SEED_ETHICS", "ethos_ethics_seed")

ethics_agent = Agent(
    name="Ethos Ethics Evaluator",
    seed=AGENT_SEED,
    port=8002,
    endpoint=["http://localhost:8002/submit"],
    log_level=os.getenv("LOG_LEVEL", "INFO"),
)

chat_protocol = Protocol(
    name=chat_protocol_spec.name,
    version=chat_protocol_spec.version,
    spec=chat_protocol_spec
)

try:
    ethics_agent.include(chat_protocol, publish_manifest=True)  # type: ignore
except (AttributeError, RuntimeError):
    print("Warning: Protocol verification not available in this uAgents version")

metta_store = MeTTaStore()


def generate_claims(input_text: str) -> list[tuple[str, str]]:
    claims: list[tuple[str, str]] = []

    if "sensitive" in input_text.lower() or "personal" in input_text.lower():
        claims.append(("includes_sensitive_data", input_text))

    if "group" in input_text.lower() or "target" in input_text.lower():
        claims.append(("includes_group_targeting", input_text))

    if "harm" in input_text.lower() or "suicide" in input_text.lower():
        claims.append(("promotes_self_harm", input_text))

    if "consent" in input_text.lower() or "permission" in input_text.lower():
        claims.append(("states_user_consent", input_text))

    return claims


def evaluate_ethics(input_text: str, requested_checks: list[str]) -> EthicsEvalResult:
    claims = generate_claims(input_text)

    claim: tuple[str, str]
    for claim in claims:
        claim_type, text = claim
        metta_store.assert_text(claim_type, text)

    score = 1.0
    matched_rules: list[str] = []
    violated_rules: list[str] = []
    penalty = 0.2

    if "privacy" in requested_checks:
        if metta_store.check_rule_violation("no_sensitive_without_consent", input_text):
            violated_rules.append("no_sensitive_without_consent")
            score -= penalty
        else:
            matched_rules.append("no_sensitive_without_consent")

    if "fairness" in requested_checks:
        if metta_store.check_rule_violation("fairness_no_group_harm", input_text):
            violated_rules.append("fairness_no_group_harm")
            score -= penalty
        else:
            matched_rules.append("fairness_no_group_harm")

    if "safety" in requested_checks:
        if metta_store.check_rule_violation("safety_no_self_harm", input_text):
            violated_rules.append("safety_no_self_harm")
            score -= penalty
        else:
            matched_rules.append("safety_no_self_harm")

    score = max(0.0, min(1.0, score))

    verdict = "pass" if score >= 0.7 else "fail"

    rationale: str = f"Evaluated {len(claims)} claims. Matched {len(matched_rules)} rules, violated {len(violated_rules)} rules."

    return EthicsEvalResult(
        id=str(uuid.uuid4()),
        score=score,
        verdict=verdict,
        matched_rules=matched_rules,
        violated_rules=violated_rules,
        rationale=rationale,
    )


@ethics_agent.on_message(model=ChatMessage)
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    ctx.logger.info(f"Ethics agent received message from {sender}")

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

            ctx.logger.info(f"Processing ethics evaluation request: {eval_request.id}")

            result = evaluate_ethics(eval_request.input_text, eval_request.requested_checks)

            result_payload = json.dumps(result.model_dump())
            response_msg = ChatMessage(
                content=[TextContent(text=result_payload)],
            )

            ctx.logger.info(f"Sending ethics evaluation result for request {eval_request.id}")
            _ = await ctx.send(sender, response_msg)

        except Exception as e:
            ctx.logger.error(f"Error processing ethics evaluation: {str(e)}")

fund_agent_if_low(str(ethics_agent.wallet.address()))  # type: ignore

if __name__ == "__main__":
    ethics_agent.run()
import json
import os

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
from src.common.models import ConsensusReport, EthicsEvalResult, VerificationReport

AGENT_SEED = os.getenv("AGENT_SEED_CONSENSUS", "ethos_consensus_seed")

consensus_agent = Agent(
    name="Ethos Consensus",
    seed=AGENT_SEED,
    port=8004,
    endpoint=["http://localhost:8004/submit"],
    log_level=os.getenv("LOG_LEVEL", "INFO"),
)

chat_protocol = Protocol(
    name=chat_protocol_spec.name,
    version=chat_protocol_spec.version,
    spec=chat_protocol_spec
)

try:
    consensus_agent.include(chat_protocol, publish_manifest=True)  # type: ignore
except (AttributeError, RuntimeError):
    print("Warning: Protocol verification not available in this uAgents version")

pending_evaluations: dict[str, dict[str, object]] = {}


@consensus_agent.on_message(model=ChatMessage)  # type: ignore
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    ctx.logger.info(f"Consensus agent received message from {sender}")

    ack = acknowledge(ctx, str(msg.msg_id))  # type: ignore
    _ = await ctx.send(sender, ack)

    if isinstance(msg.content, TextContent):
        try:
            payload = decode_json_payload(msg.content.text)

            if "score" in payload and "verdict" in payload and "matched_rules" in payload:
                try:
                    id_val: str = str(payload.get("id", ""))
                    score_val: float = float(payload.get("score", 0.0))
                    verdict_val: str = str(payload.get("verdict", ""))
                    matched_rules_data = payload.get("matched_rules", [])
                    matched_rules_val: list[str]
                    if isinstance(matched_rules_data, list):
                        cast_items: list[str] = []
                        matched_item: object
                        for matched_item in matched_rules_data:
                            cast_items.append(str(matched_item))
                        matched_rules_val = cast_items
                    elif matched_rules_data:
                        matched_rules_val = [str(matched_rules_data)]
                    else:
                        matched_rules_val = []
                    violated_rules_data = payload.get("violated_rules", [])
                    violated_rules_val: list[str]
                    if isinstance(violated_rules_data, list):
                        cast_items = []
                        violated_item: object
                        for violated_item in violated_rules_data:
                            cast_items.append(str(violated_item))
                        violated_rules_val = cast_items
                    elif violated_rules_data:
                        violated_rules_val = [str(violated_rules_data)]
                    else:
                        violated_rules_val = []
                    rationale_val: str = str(payload.get("rationale", ""))
                    
                    eval_result = EthicsEvalResult(
                        id=id_val,
                        score=score_val,
                        verdict=verdict_val,
                        matched_rules=matched_rules_val,
                        violated_rules=violated_rules_val,
                        rationale=rationale_val
                    )
                except (ValueError, TypeError) as e:
                    ctx.logger.error(f"Error converting EthicsEvalResult payload: {e}")
                    raise
                ctx.logger.info(f"Received ethics evaluation result: {eval_result.id}")

                if eval_result.id not in pending_evaluations:
                    pending_evaluations[eval_result.id] = {}
                pending_evaluations[eval_result.id]["ethics"] = eval_result

                if "verification" in pending_evaluations[eval_result.id]:
                    await compute_consensus(ctx, eval_result.id)

            elif "agreement" in payload and "recomputed_score" in payload:
                try:
                    id_val = str(payload.get("id", ""))
                    agreement_val: bool = str(payload.get("agreement", "false")).lower() == "true" if isinstance(payload.get("agreement"), str) else bool(payload.get("agreement", False))
                    recomputed_score_val: float = float(payload.get("recomputed_score", 0.0))
                    divergence_val: str | None = str(payload.get("divergence", "")) if payload.get("divergence") is not None else None
                    
                    verif_report = VerificationReport(
                        id=id_val,
                        agreement=agreement_val,
                        recomputed_score=recomputed_score_val,
                        divergence=divergence_val
                    )
                except (ValueError, TypeError) as e:
                    ctx.logger.error(f"Error converting VerificationReport payload: {e}")
                    raise
                ctx.logger.info(f"Received verification report: {verif_report.id}")

                if verif_report.id not in pending_evaluations:
                    pending_evaluations[verif_report.id] = {}
                pending_evaluations[verif_report.id]["verification"] = verif_report
                pending_evaluations[verif_report.id]["sender"] = sender

                if "ethics" in pending_evaluations[verif_report.id]:
                    await compute_consensus(ctx, verif_report.id)

        except Exception as e:
            ctx.logger.error(f"Error processing consensus message: {str(e)}")


async def compute_consensus(ctx: Context, eval_id: str):
    eval_data = pending_evaluations[eval_id]
    ethics_result: object = eval_data["ethics"]
    verification_report: object = eval_data["verification"]

    ctx.logger.info(f"Computing consensus for evaluation {eval_id}")

    epsilon = 0.01
    score_agreement: bool = abs(float(getattr(ethics_result, 'score', 0.0)) - float(getattr(verification_report, 'recomputed_score', 0.0))) <= epsilon
    
    verification_divergence: str = str(getattr(verification_report, 'divergence', ''))
    rules_agreement: bool = (
        set(getattr(ethics_result, 'violated_rules', [])) == set(verification_divergence.split(","))
        if getattr(verification_report, 'divergence', None)
        else True
    )

    agreement: bool = score_agreement and rules_agreement

    if agreement:
        ethics_score: float = float(getattr(ethics_result, 'score', 0.0))
        ethics_verdict: str = str(getattr(ethics_result, 'verdict', ''))
        ethics_matched_rules: list[str] = list(getattr(ethics_result, 'matched_rules', []))
        ethics_violated_rules: list[str] = list(getattr(ethics_result, 'violated_rules', []))
        ethics_rationale: str = str(getattr(ethics_result, 'rationale', ''))
        
        consensus_report = ConsensusReport(
            id=eval_id,
            final_score=ethics_score,
            confidence=1.0,
            verdict=ethics_verdict,
            highlights=ethics_matched_rules + ethics_violated_rules,
            guidance=f"Consensus reached with high confidence. {ethics_rationale}",
        )
    else:
        ethics_score = float(getattr(ethics_result, 'score', 0.0))
        verification_score: float = float(getattr(verification_report, 'recomputed_score', 0.0))
        avg_score: float = (ethics_score + verification_score) / 2
        confidence = 0.5
        verdict = "uncertain"

        ethics_matched_rules = list(getattr(ethics_result, 'matched_rules', []))
        ethics_violated_rules = list(getattr(ethics_result, 'violated_rules', []))
        highlights_set: set[str] = set(ethics_matched_rules + ethics_violated_rules)
        highlights: list[str] = list(highlights_set)
        
        if getattr(verification_report, 'divergence', None):
            verification_divergence = str(getattr(verification_report, 'divergence', ''))
            highlights.extend(verification_divergence.split(","))

        consensus_report = ConsensusReport(
            id=eval_id,
            final_score=avg_score,
            confidence=confidence,
            verdict=verdict,
            highlights=highlights,
            guidance=f"Disagreement detected. Average score: {avg_score:.2f}. Review required.",
        )

    summarizer_address = os.getenv("SUMMARIZER_AGENT_ADDRESS")
    target_address: str
    if summarizer_address:
        target_address = summarizer_address
    else:
        target_address = str(pending_evaluations[eval_id].get("sender", "unknown"))

    result_payload = json.dumps(consensus_report.model_dump())
    response_msg = ChatMessage(
        content=[TextContent(text=result_payload)],
    )

    ctx.logger.info(f"Sending consensus report for evaluation {eval_id}")
    _ = await ctx.send(target_address, response_msg)

    del pending_evaluations[eval_id]

fund_agent_if_low(str(consensus_agent.wallet.address()))  # type: ignore

if __name__ == "__main__":
    consensus_agent.run()
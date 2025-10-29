from typing import List, Optional

from pydantic import BaseModel


class EthicsEvalRequest(BaseModel):
    id: str
    input_text: str
    context: Optional[str] = None
    policy_pack: str = "default"
    requested_checks: List[str]


class EthicsEvalResult(BaseModel):
    id: str
    score: float
    verdict: str
    matched_rules: List[str]
    violated_rules: List[str]
    rationale: str


class VerificationReport(BaseModel):
    id: str
    agreement: bool
    recomputed_score: float
    divergence: Optional[str] = None


class ConsensusReport(BaseModel):
    id: str
    final_score: float
    confidence: float
    verdict: str
    highlights: List[str]
    guidance: str
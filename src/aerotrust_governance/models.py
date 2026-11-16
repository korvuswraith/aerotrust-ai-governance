from datetime import datetime
from enum import IntEnum, StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EvidenceStatus(StrEnum):
    MISSING = "missing"
    FAIL = "fail"
    PASS = "pass"


class DecisionOutcome(StrEnum):
    ESCALATE = "escalate"
    CONDITIONAL_APPROVAL = "conditional_approval"
    APPROVE = "approve"


class RiskLevel(IntEnum):
    VERY_LOW = 1
    LOW = 2
    MODERATE = 3
    HIGH = 4
    VERY_HIGH = 5


class RiskTier(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskAssessment(BaseModel):
    model_config = ConfigDict(frozen=True)

    impact: RiskLevel = RiskLevel.MODERATE
    likelihood: RiskLevel = RiskLevel.MODERATE


class EvidenceItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: EvidenceStatus
    notes: str = ""


class GovernanceIntake(BaseModel):
    model_config = ConfigDict(frozen=True)

    use_case_name: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    system_description: str = Field(min_length=1)
    risk_owner: str = Field(min_length=1)
    risk: RiskAssessment = RiskAssessment()
    reservation_authorization: EvidenceItem
    privacy: EvidenceItem
    retention: EvidenceItem
    prompt_injection: EvidenceItem
    human_oversight: EvidenceItem
    monitoring: EvidenceItem
    documentation: EvidenceItem
    human_approved: bool = False
    human_approver: str | None = None

    @model_validator(mode="after")
    def require_approver_for_human_approval(self) -> "GovernanceIntake":
        if self.human_approved and not (self.human_approver or "").strip():
            raise ValueError("human_approver is required when human_approved is true")
        return self


class Decision(BaseModel):
    model_config = ConfigDict(frozen=True)

    outcome: DecisionOutcome
    production_authorized: bool
    risk_score: int
    risk_tier: RiskTier
    reasons: tuple[str, ...]
    required_actions: tuple[str, ...]


class StoredAssessment(BaseModel):
    model_config = ConfigDict(frozen=True)

    assessment_id: str
    created_at: datetime
    intake: GovernanceIntake
    decision: Decision


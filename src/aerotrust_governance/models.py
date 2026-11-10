from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EvidenceStatus(StrEnum):
    MISSING = "missing"
    FAIL = "fail"
    PASS = "pass"


class DecisionOutcome(StrEnum):
    ESCALATE = "escalate"
    CONDITIONAL_APPROVAL = "conditional_approval"
    APPROVE = "approve"


class EvidenceItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: EvidenceStatus
    notes: str = ""


class GovernanceIntake(BaseModel):
    model_config = ConfigDict(frozen=True)

    use_case_name: str = Field(min_length=1)
    owner: str = Field(min_length=1)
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
    reasons: tuple[str, ...]
    required_actions: tuple[str, ...]


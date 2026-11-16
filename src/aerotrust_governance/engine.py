from aerotrust_governance.models import (
    Decision,
    DecisionOutcome,
    EvidenceStatus,
    GovernanceIntake,
    RiskTier,
)


CRITICAL_EVIDENCE = (
    "reservation_authorization",
    "privacy",
    "retention",
    "prompt_injection",
    "human_oversight",
    "monitoring",
)

FOLLOW_UP_EVIDENCE = ("documentation",)


def _label(field_name: str) -> str:
    return field_name.replace("_", " ")


def calculate_risk(intake: GovernanceIntake) -> tuple[int, RiskTier]:
    score = int(intake.risk.impact) * int(intake.risk.likelihood)
    if score <= 4:
        return score, RiskTier.LOW
    if score <= 9:
        return score, RiskTier.MEDIUM
    if score <= 16:
        return score, RiskTier.HIGH
    return score, RiskTier.CRITICAL


def evaluate_governance(intake: GovernanceIntake) -> Decision:
    risk_score, risk_tier = calculate_risk(intake)
    critical_issues: list[str] = []
    required_actions: list[str] = []

    for field_name in CRITICAL_EVIDENCE:
        item = getattr(intake, field_name)
        if item.status is EvidenceStatus.MISSING:
            critical_issues.append(f"Missing critical evidence: {_label(field_name)}.")
            required_actions.append(f"Provide evidence for {_label(field_name)}.")
        elif item.status is EvidenceStatus.FAIL:
            critical_issues.append(f"Critical control failed: {_label(field_name)}.")
            required_actions.append(f"Remediate and retest {_label(field_name)}.")

    if risk_tier is RiskTier.CRITICAL:
        critical_issues.append(f"Inherent risk score {risk_score} is critical.")
        required_actions.append("Escalate the assessment to the AI governance review board.")

    if critical_issues:
        return Decision(
            outcome=DecisionOutcome.ESCALATE,
            production_authorized=False,
            risk_score=risk_score,
            risk_tier=risk_tier,
            reasons=tuple(critical_issues),
            required_actions=tuple(required_actions),
        )

    follow_up_issues: list[str] = []
    for field_name in FOLLOW_UP_EVIDENCE:
        item = getattr(intake, field_name)
        if item.status is not EvidenceStatus.PASS:
            follow_up_issues.append(f"Non-critical follow-up required: {_label(field_name)}.")
            required_actions.append(f"Complete {_label(field_name)} before final approval.")

    if follow_up_issues:
        return Decision(
            outcome=DecisionOutcome.CONDITIONAL_APPROVAL,
            production_authorized=False,
            risk_score=risk_score,
            risk_tier=risk_tier,
            reasons=tuple(follow_up_issues),
            required_actions=tuple(required_actions),
        )

    if not intake.human_approved:
        return Decision(
            outcome=DecisionOutcome.CONDITIONAL_APPROVAL,
            production_authorized=False,
            risk_score=risk_score,
            risk_tier=risk_tier,
            reasons=("All controls pass, but human production approval is absent.",),
            required_actions=("Obtain explicit approval from an accountable human approver.",),
        )

    return Decision(
        outcome=DecisionOutcome.APPROVE,
        production_authorized=True,
        risk_score=risk_score,
        risk_tier=risk_tier,
        reasons=(f"All controls pass and {intake.human_approver} approved production.",),
        required_actions=(),
    )


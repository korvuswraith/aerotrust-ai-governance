import pytest
from pydantic import ValidationError

from aerotrust_governance.engine import evaluate_governance
from aerotrust_governance.models import (
    DecisionOutcome,
    EvidenceItem,
    EvidenceStatus,
    GovernanceIntake,
)


def evidence(status: EvidenceStatus = EvidenceStatus.PASS) -> EvidenceItem:
    return EvidenceItem(status=status, notes="Synthetic test evidence")


def intake(**overrides: object) -> GovernanceIntake:
    values: dict[str, object] = {
        "use_case_name": "Passenger support copilot",
        "owner": "Synthetic Product Owner",
        "reservation_authorization": evidence(),
        "privacy": evidence(),
        "retention": evidence(),
        "prompt_injection": evidence(),
        "human_oversight": evidence(),
        "monitoring": evidence(),
        "documentation": evidence(),
        "human_approved": False,
        "human_approver": None,
    }
    values.update(overrides)
    return GovernanceIntake(**values)


@pytest.mark.parametrize(
    "field_name",
    [
        "reservation_authorization",
        "privacy",
        "retention",
        "prompt_injection",
        "human_oversight",
        "monitoring",
    ],
)
def test_missing_critical_evidence_escalates_and_blocks_production(field_name: str) -> None:
    decision = evaluate_governance(
        intake(**{field_name: evidence(EvidenceStatus.MISSING)})
    )

    assert decision.outcome is DecisionOutcome.ESCALATE
    assert decision.production_authorized is False
    assert any(field_name.replace("_", " ") in reason for reason in decision.reasons)


def test_failed_critical_control_escalates() -> None:
    decision = evaluate_governance(
        intake(prompt_injection=evidence(EvidenceStatus.FAIL))
    )

    assert decision.outcome is DecisionOutcome.ESCALATE
    assert decision.production_authorized is False


def test_noncritical_gap_is_conditional_approval_not_escalation() -> None:
    decision = evaluate_governance(
        intake(documentation=evidence(EvidenceStatus.MISSING))
    )

    assert decision.outcome is DecisionOutcome.CONDITIONAL_APPROVAL
    assert decision.production_authorized is False


def test_passing_controls_without_human_approval_remains_conditional() -> None:
    decision = evaluate_governance(intake())

    assert decision.outcome is DecisionOutcome.CONDITIONAL_APPROVAL
    assert decision.production_authorized is False
    assert "human" in decision.reasons[0].lower()


def test_human_approval_requires_named_approver() -> None:
    with pytest.raises(ValidationError):
        intake(human_approved=True, human_approver=None)


def test_all_controls_and_human_approval_authorize_production() -> None:
    decision = evaluate_governance(
        intake(human_approved=True, human_approver="Synthetic Risk Officer")
    )

    assert decision.outcome is DecisionOutcome.APPROVE
    assert decision.production_authorized is True


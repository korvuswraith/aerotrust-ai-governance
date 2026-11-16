from aerotrust_governance.models import EvidenceItem, EvidenceStatus, GovernanceIntake


def initial_aerotrust_assessment() -> GovernanceIntake:
    missing = EvidenceItem(status=EvidenceStatus.MISSING, notes="Evidence not yet supplied.")
    return GovernanceIntake(
        use_case_name="Passenger support copilot",
        owner="Synthetic Product Owner",
        system_description=(
            "A synthetic assistant that answers passenger questions and may request access "
            "to reservation context. It cannot change reservations in this prototype."
        ),
        risk_owner="Synthetic AI Risk Officer",
        reservation_authorization=missing,
        privacy=missing,
        retention=missing,
        prompt_injection=missing,
        human_oversight=missing,
        monitoring=missing,
        documentation=missing,
    )


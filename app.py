import streamlit as st

from aerotrust_governance.engine import CRITICAL_EVIDENCE, evaluate_governance
from aerotrust_governance.models import EvidenceItem, EvidenceStatus, GovernanceIntake


st.set_page_config(page_title="AeroTrust AI Governance", page_icon="✈️")
st.title("AeroTrust Airlines AI Governance")
st.caption("Day 1 deterministic intake prototype — synthetic data only")

st.info(
    "Missing critical evidence triggers escalation and blocks production. "
    "Production also requires explicit human approval."
)

with st.form("governance_intake"):
    use_case_name = st.text_input("Use case", "Passenger support copilot")
    owner = st.text_input("Business owner", "Synthetic Product Owner")

    statuses: dict[str, str] = {}
    notes: dict[str, str] = {}
    for field_name in (*CRITICAL_EVIDENCE, "documentation"):
        label = field_name.replace("_", " ").title()
        statuses[field_name] = st.selectbox(
            f"{label} evidence",
            [status.value for status in EvidenceStatus],
            key=f"status_{field_name}",
        )
        notes[field_name] = st.text_input(
            f"{label} notes",
            key=f"notes_{field_name}",
            placeholder="Synthetic evidence note or gap",
        )

    human_approved = st.checkbox("Accountable human approved production")
    human_approver = st.text_input("Human approver name")
    submitted = st.form_submit_button("Evaluate")

if submitted:
    evidence = {
        field_name: EvidenceItem(
            status=EvidenceStatus(statuses[field_name]),
            notes=notes[field_name],
        )
        for field_name in (*CRITICAL_EVIDENCE, "documentation")
    }
    try:
        intake = GovernanceIntake(
            use_case_name=use_case_name,
            owner=owner,
            **evidence,
            human_approved=human_approved,
            human_approver=human_approver or None,
        )
        decision = evaluate_governance(intake)
    except ValueError as error:
        st.error(str(error))
    else:
        st.subheader(f"Decision: {decision.outcome.value.replace('_', ' ').title()}")
        st.metric("Production authorized", "Yes" if decision.production_authorized else "No")
        st.write("Reasons")
        for reason in decision.reasons:
            st.write(f"- {reason}")
        if decision.required_actions:
            st.write("Required actions")
            for action in decision.required_actions:
                st.write(f"- {action}")


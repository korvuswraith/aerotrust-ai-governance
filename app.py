from pathlib import Path

import streamlit as st

from aerotrust_governance.engine import CRITICAL_EVIDENCE, evaluate_governance
from aerotrust_governance.models import EvidenceItem, EvidenceStatus, GovernanceIntake, RiskAssessment, RiskLevel
from aerotrust_governance.reporting import render_markdown_report
from aerotrust_governance.storage import AssessmentRepository


st.set_page_config(page_title="AeroTrust AI Governance", page_icon="✈️", layout="wide")
repository = AssessmentRepository(Path("data") / "aerotrust.db")

st.title("AeroTrust — AI use-case risk triage")
st.caption(
    "Deterministic intake for airline-style AI systems. "
    "Missing critical evidence blocks production. A risk score cannot override a missing control."
)

intake_tab, history_tab, guide_tab = st.tabs(["New assessment", "Decision history", "Evidence guide"])

with intake_tab:
    st.info(
        "Missing critical evidence or critical inherent risk triggers escalation. "
        "Only a named human approver can authorize production."
    )
    with st.form("governance_intake"):
        left, right = st.columns(2)
        with left:
            use_case_name = st.text_input("Use case", "Passenger support copilot")
            owner = st.text_input("Business owner", "Synthetic Product Owner")
            risk_owner = st.text_input("Risk owner", "Synthetic AI Risk Officer")
        with right:
            system_description = st.text_area(
                "System description",
                "Synthetic assistant that answers passenger questions using reservation context.",
            )
            impact = st.select_slider(
                "Impact",
                options=list(RiskLevel),
                value=RiskLevel.HIGH,
                format_func=lambda level: f"{level.value} — {level.name.replace('_', ' ').title()}",
            )
            likelihood = st.select_slider(
                "Likelihood",
                options=list(RiskLevel),
                value=RiskLevel.MODERATE,
                format_func=lambda level: f"{level.value} — {level.name.replace('_', ' ').title()}",
            )

        st.subheader("Control evidence")
        statuses: dict[str, str] = {}
        notes: dict[str, str] = {}
        for field_name in (*CRITICAL_EVIDENCE, "documentation"):
            status_column, note_column = st.columns([1, 2])
            label = field_name.replace("_", " ").title()
            with status_column:
                statuses[field_name] = st.selectbox(
                    label,
                    [status.value for status in EvidenceStatus],
                    key=f"status_{field_name}",
                )
            with note_column:
                notes[field_name] = st.text_input(
                    f"{label} notes",
                    key=f"notes_{field_name}",
                    placeholder="Synthetic evidence note, owner, or identified gap",
                    label_visibility="collapsed",
                )

        human_approved = st.checkbox("Accountable human approved production")
        human_approver = st.text_input("Human approver name")
        submitted = st.form_submit_button("Evaluate and save", type="primary")

    if submitted:
        evidence = {
            field_name: EvidenceItem(status=EvidenceStatus(statuses[field_name]), notes=notes[field_name])
            for field_name in (*CRITICAL_EVIDENCE, "documentation")
        }
        try:
            intake = GovernanceIntake(
                use_case_name=use_case_name,
                owner=owner,
                system_description=system_description,
                risk_owner=risk_owner,
                risk=RiskAssessment(impact=impact, likelihood=likelihood),
                **evidence,
                human_approved=human_approved,
                human_approver=human_approver or None,
            )
            decision = evaluate_governance(intake)
            assessment = repository.save(intake, decision)
        except ValueError as error:
            st.error(str(error))
        else:
            st.success(f"Assessment saved: {assessment.assessment_id}")
            metric_one, metric_two, metric_three = st.columns(3)
            metric_one.metric("Decision", decision.outcome.value.replace("_", " ").title())
            metric_two.metric("Inherent risk", f"{decision.risk_tier.value.title()} — {decision.risk_score}/25")
            metric_three.metric("Production authorized", "Yes" if decision.production_authorized else "No")
            st.write("**Reasons**")
            for reason in decision.reasons:
                st.write(f"- {reason}")
            if decision.required_actions:
                st.write("**Required actions**")
                for action in decision.required_actions:
                    st.write(f"- {action}")
            st.download_button(
                "Download decision report",
                render_markdown_report(assessment),
                file_name=f"aerotrust-{assessment.assessment_id}.md",
                mime="text/markdown",
            )

with history_tab:
    assessments = repository.list()
    if not assessments:
        st.info("No assessments saved yet. Complete one in the New assessment tab.")
    else:
        st.metric("Saved assessments", len(assessments))
        for assessment in assessments:
            decision = assessment.decision
            with st.expander(
                f"{assessment.intake.use_case_name} — {decision.outcome.value.replace('_', ' ').title()} "
                f"— {assessment.created_at:%Y-%m-%d %H:%M UTC}"
            ):
                st.write(f"**Assessment ID:** `{assessment.assessment_id}`")
                st.write(f"**Risk owner:** {assessment.intake.risk_owner}")
                st.write(f"**Risk:** {decision.risk_tier.value.title()} ({decision.risk_score}/25)")
                st.write(f"**Production authorized:** {'Yes' if decision.production_authorized else 'No'}")
                st.download_button(
                    "Download report",
                    render_markdown_report(assessment),
                    file_name=f"aerotrust-{assessment.assessment_id}.md",
                    mime="text/markdown",
                    key=f"download_{assessment.assessment_id}",
                )

with guide_tab:
    st.subheader("Critical evidence requirements")
    guidance = {
        "Reservation authorization": "Prove least-privilege access and prevent unauthorized reservation changes.",
        "Privacy": "Document passenger-data purpose, minimization, access, and handling controls.",
        "Retention": "Define retention periods and deletion behavior for prompts, logs, and outputs.",
        "Prompt injection": "Test direct and indirect injection defenses around tools and reservation context.",
        "Human oversight": "Define review, intervention, override, and escalation responsibilities.",
        "Monitoring": "Specify production metrics, alerts, incident ownership, and review cadence.",
    }
    for control, description in guidance.items():
        st.write(f"**{control}:** {description}")
    st.caption("Use synthetic evidence only in this portfolio prototype.")

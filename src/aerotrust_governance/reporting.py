from aerotrust_governance.models import StoredAssessment


def render_markdown_report(assessment: StoredAssessment) -> str:
    intake = assessment.intake
    decision = assessment.decision
    reasons = "\n".join(f"- {reason}" for reason in decision.reasons)
    actions = "\n".join(f"- {action}" for action in decision.required_actions) or "- None"
    return f"""# AeroTrust AI Governance Decision Report

**Assessment ID:** {assessment.assessment_id}  
**Created:** {assessment.created_at.isoformat()}  
**Use case:** {intake.use_case_name}  
**Business owner:** {intake.owner}  
**Risk owner:** {intake.risk_owner}

## System Description

{intake.system_description}

## Decision

- Outcome: **{decision.outcome.value}**
- Production authorized: **{"Yes" if decision.production_authorized else "No"}**
- Inherent risk: **{decision.risk_tier.value} ({decision.risk_score}/25)**

## Reasons

{reasons}

## Required Actions

{actions}

_Generated from synthetic portfolio data. This is not legal advice._
"""


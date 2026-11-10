# AeroTrust Airlines AI Governance — Day 1

A small, deterministic portfolio prototype for reviewing an airline AI use case before production. It uses synthetic data and no external or paid services.

## Governance position

The initial decision is **escalate**. Evidence is missing for passenger reservation authorization, privacy, retention, prompt-injection defenses, human oversight, and monitoring. Missing critical evidence blocks production.

The engine keeps three outcomes distinct:

- `escalate`: critical evidence is missing or a critical control fails. Production is blocked.
- `conditional_approval`: all critical evidence is present and controls pass, but non-critical follow-up remains. Production is still blocked.
- `approve`: all evidence and controls pass, and an accountable human has explicitly authorized production.

No automated result can authorize production without human approval.

## Project map

- `src/aerotrust_governance/models.py` — typed intake and decision records.
- `src/aerotrust_governance/engine.py` — deterministic governance rules.
- `app.py` — minimal Streamlit intake UI using synthetic inputs.
- `tests/test_engine.py` — tests for escalation, conditional approval, and approval safeguards.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
streamlit run app.py
```

## Day 1 walkthrough

1. Capture evidence status for each governance area.
2. Treat reservation authorization, privacy, retention, prompt injection, human oversight, and monitoring as critical.
3. Escalate when critical evidence is missing or a critical control fails.
4. Use conditional approval only for non-critical follow-up after every critical control passes.
5. Require a named human approver and explicit approval before production can be authorized.
6. Display reasons and required actions so the decision is auditable.

This is a portfolio demonstration, not a production compliance system or legal opinion.


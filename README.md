# AeroTrust Airlines AI Governance — Day 2

A deterministic portfolio prototype for reviewing an airline AI use case before production. Day 2 adds inherent-risk scoring, local audit history, evidence guidance, and downloadable decision reports. It uses synthetic data and no external or paid services.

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
- `src/aerotrust_governance/storage.py` — SQLite assessment repository.
- `src/aerotrust_governance/reporting.py` — auditable Markdown report generation.
- `src/aerotrust_governance/examples.py` — synthetic AeroTrust example data.
- `app.py` — Streamlit intake, history, evidence guide, and exports.
- `tests/` — decision, risk, persistence, reporting, and UI tests.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
streamlit run app.py
```

## Demo walkthrough

1. Open **New assessment** and describe the synthetic airline AI system and its owners.
2. Set impact and likelihood; the app calculates a reproducible score from 1–25.
3. Record evidence for reservation authorization, privacy, retention, prompt injection, human oversight, and monitoring.
4. Select **Evaluate and save** to create an immutable assessment ID and timestamp.
5. Review the transparent decision reasons and required actions.
6. Open **Decision history** to inspect prior assessments and download a Markdown report.
7. Use **Evidence guide** to explain what each critical control requires.

## Risk policy

Risk score equals impact × likelihood:

| Score | Tier | Governance effect |
| --- | --- | --- |
| 1–4 | Low | Evidence rules apply |
| 5–9 | Medium | Evidence rules apply |
| 10–16 | High | Evidence rules apply |
| 17–25 | Critical | Mandatory escalation; production blocked |

The risk score never overrides a missing control. Any missing or failed critical evidence still escalates, and every production authorization still requires a named human approver.

## Local data

Assessments are stored in `data/aerotrust.db`. The directory is ignored by Git so local synthetic demo records are never committed. Delete the database when you want a clean demo history.

## Architecture

```text
Streamlit UI
  ├─ Pydantic validation
  ├─ Deterministic decision engine
  ├─ SQLite assessment repository
  └─ Markdown report renderer
```

This is a portfolio demonstration, not a production compliance system or legal opinion.


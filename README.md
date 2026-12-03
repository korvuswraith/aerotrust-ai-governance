# AeroTrust — AI Use-Case Risk Triage

Deterministic AI governance intake for an airline-style use case. Production stays blocked until critical evidence passes and a named human approves.

## Hiring-manager summary

1. **Control problem:** AI features often reach production on a risk score and a slide deck, while privacy, prompt-injection defenses, human oversight, and monitoring evidence are still missing.
2. **Evidence a reviewer can replay:** Run the Streamlit app, submit the synthetic passenger-support copilot, and watch the engine escalate when critical evidence is missing. Download the Markdown decision report; inspect the SQLite assessment history.
3. **Outcome:** Missing critical evidence blocks release. A risk score cannot override a missing control. Nothing ships without a named human approver.

## Governance position

Default decision for the seeded use case is **escalate**. Evidence is missing for reservation authorization, privacy, retention, prompt-injection defenses, human oversight, and monitoring.

Three outcomes stay distinct:

| Outcome | Meaning |
| --- | --- |
| `escalate` | Critical evidence missing or failed, or inherent risk is critical. Production blocked. |
| `conditional_approval` | Critical evidence passes; non-critical follow-up remains. Production still blocked. |
| `approve` | Evidence and controls pass, and an accountable human explicitly authorized production. |

No automated result can authorize production without human approval.

## Project map

- `src/aerotrust_governance/models.py` — typed intake and decision records (Pydantic)
- `src/aerotrust_governance/engine.py` — deterministic governance rules
- `src/aerotrust_governance/storage.py` — SQLite assessment repository
- `src/aerotrust_governance/reporting.py` — auditable Markdown report generation
- `src/aerotrust_governance/examples.py` — synthetic AeroTrust example data
- `app.py` — Streamlit intake, history, evidence guide, and exports
- `tests/` — decision, risk, persistence, reporting, and UI tests

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
streamlit run app.py
```

## Demo walkthrough (2 minutes)

1. Open **New assessment** with the synthetic passenger-support copilot.
2. Leave critical evidence as `missing` → **Evaluate and save** → decision is `escalate`, production unauthorized.
3. Fill critical evidence to `pass`, leave documentation incomplete → `conditional_approval`, still blocked.
4. Pass all evidence, check human approval with a named approver → `approve` and production authorized.
5. Open **Decision history**, download a Markdown report, and skim **Evidence guide**.

## Risk policy

Risk score = impact × likelihood (1–25):

| Score | Tier | Governance effect |
| --- | --- | --- |
| 1–4 | Low | Evidence rules still apply |
| 5–9 | Medium | Evidence rules still apply |
| 10–16 | High | Evidence rules still apply |
| 17–25 | Critical | Mandatory escalation; production blocked |

The risk score never overrides a missing control.

## Local data

Assessments live in `data/aerotrust.db` (gitignored). Delete that file for a clean demo history.

## Architecture

```text
Streamlit UI
  ├─ Pydantic validation
  ├─ Deterministic decision engine
  ├─ SQLite assessment repository
  └─ Markdown report renderer
```

Aligned in spirit with ISO 42001 / NIST AI RMF intake discipline. This is a portfolio demonstration, not a production compliance system or legal opinion.

## Related

- Evidence-as-code labs: [grc-engineering](https://github.com/korvuswraith/grc-engineering)
- Portfolio: [yehoshua.dev](https://yehoshua.dev)

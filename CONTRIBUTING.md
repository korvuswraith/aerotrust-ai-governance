# Contributing

Keep changes deterministic, auditable, and based on synthetic data.

Before opening a pull request:

1. Install development dependencies with `python -m pip install -e ".[dev]"`.
2. Run `python -m pytest`.
3. Confirm missing or failed critical evidence cannot authorize production.
4. Confirm production approval always requires a named human approver.


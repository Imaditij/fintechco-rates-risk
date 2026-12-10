# FinTechCo — Rates Risk

## What this repo does
Measures how US interest-rate moves affect FinTechCo's consumer loan book
(home, auto and personal loans), using public rates data from FRED.

## Data
- **System of record:** BigQuery table `fintechco_risk.loans` (1,000 consumer loans). Query it with the `bigquery` MCP tools.
  - Read-only. Never attempt INSERT, UPDATE, DELETE, CREATE, ALTER or DROP.
  - Prefer aggregates; don't pull whole tables into the conversation.
- **Nightly extract:** `data/loan_book.csv`, same data. The risk engine and its tests run on this file so results are reproducible. Regenerate with `python data/generate_loan_book.py`; never edit it by hand.

## Layout
- `src/rates.py`: all FRED access. Benchmark series is FEDFUNDS (effective Fed funds rate).
- `src/risk.py`: repricing, rate-shock scenarios and stress summaries.
- `tests/`: pytest. Network calls are always mocked in tests.
- `out/`: generated charts, reports and dashboards. Gitignored.

## Business rules
- Rates are stored in percent (5.0 means 5%). Spreads are in basis points.
- Floating loans reprice to benchmark + spread. Fixed loans never reprice and their payments never change in a shock.
- A borrower is "stretched" when the monthly payment exceeds 40% of monthly income.
- Standard scenarios: +100bps and +200bps.

## Conventions
- Python 3, pandas, numpy, matplotlib, plotly, pytest. Dependencies are already installed in `.venv`; do not pip install.
- Type hints on public functions. Keep functions small and testable.
- Work on a feature branch (`feat/<topic>` or `fix/<topic>`); never commit directly to `main`.
- Small commits, conventional messages (feat:, fix:, test:, chore:). A pre-commit hook runs the test suite and blocks commits with failing tests.
- To share work: push the feature branch to `origin` and open a pull request with `gh pr create` (clear title, summary of the change and the test results). Never push to `main`, never force-push. A human reviews and merges; CI runs the tests on every pull request.
- Dashboards: a single self-contained HTML file in `out/` (plotly with the JS embedded, no CDN).

## Security
- Never read, print or commit secrets. Configuration comes from environment variables.
- Only network destination allowed for commands: fred.stlouisfed.org. Warehouse access goes through the `bigquery` MCP server only.

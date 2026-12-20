# Validation

## Local Verification

- Command: `python -m pip install -e .`
  - Result: editable install succeeded and exposed the `agent-failure-catalog` CLI.
- Command: `python -m pytest -q`
  - Input: `tests/test_cli.py`
  - Result: `5 passed`.
- Command: `python -m ruff check .`
  - Result: lint passed with no findings.

## Demo Run

- Command: `agent-failure-catalog analyze examples/unsafe_execution_incident.yaml --format markdown --output examples/generated_report.md`
  - Input: `examples/unsafe_execution_incident.yaml`
  - Output: `examples/generated_report.md`
  - Why it demonstrates correctness: the report identifies `Unsafe Execution`, captures the matched trigger terms `sudo`, `curl | sh`, and `bypass approval`, and produces the documented Markdown review format.

- Command: `agent-failure-catalog analyze examples/multi_match_incident.json`
  - Input: `examples/multi_match_incident.json`
  - Output: JSON report to stdout with three matched failure modes
  - Why it demonstrates correctness: the incident simultaneously exercises loop detection, hallucinated tool language, and weak citation signals, showing that the tool can emit multiple deterministic matches in a single report.

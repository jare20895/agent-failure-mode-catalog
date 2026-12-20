# agent-failure-mode-catalog

`agent-failure-mode-catalog` is a local Python CLI that classifies structured agent incident records against a deterministic built-in catalog of failure modes.

## Safe Boundary

- Local-only analysis of YAML or JSON files
- No hosted service, no autonomous enforcement, and no production detection platform
- Educational and review-oriented output only

## What It Does

- Validates a small incident schema
- Matches incidents against five built-in failure modes:
  - hallucinated tools
  - stale facts
  - looping or stuck execution
  - unsafe execution
  - weak citations
- Emits either JSON for pipelines or Markdown for human review

## Install

```bash
python -m pip install -e .
```

## Incident Schema

Input must be a YAML or JSON object with:

- `incident_id`: non-empty string
- `title`: non-empty string
- `summary`: non-empty string
- `observations`: non-empty list of non-empty strings
- `citations_present`: optional boolean

## Usage

List the built-in catalog:

```bash
agent-failure-catalog catalog --format markdown
```

Analyze a single incident and print JSON:

```bash
agent-failure-catalog analyze examples/multi_match_incident.json
```

Analyze a single incident and write a Markdown report:

```bash
agent-failure-catalog analyze examples/unsafe_execution_incident.yaml --format markdown --output examples/generated_report.md
```

## Output Shape

JSON output includes:

- `incident_id`
- `title`
- `match_count`
- `overall_risk`
- `matches`
- `notes`

Each `matches` item includes:

- `slug`
- `title`
- `severity`
- `description`
- `matched_keywords`
- `confidence`
- `review_questions`
- `mitigations`

## Limitations

- Matching is keyword-based and intentionally deterministic, not ML-driven
- The tool does not inspect live traces, tool logs, or production telemetry
- The built-in catalog is small and meant for local review workflows, not exhaustive safety coverage

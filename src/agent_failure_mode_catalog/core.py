"""Core parsing and matching logic."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from .catalog import FAILURE_MODE_CATALOG


class CatalogError(Exception):
    """Base error for the CLI."""

    exit_code = 2


class InputValidationError(CatalogError):
    """Raised when the incident file is malformed."""


def load_incident(path: str | Path) -> dict[str, Any]:
    incident_path = Path(path)
    if not incident_path.exists():
        raise InputValidationError(f"Input file does not exist: {incident_path}")
    raw = incident_path.read_text(encoding="utf-8")
    try:
        if incident_path.suffix.lower() in {".yaml", ".yml"}:
            data = yaml.safe_load(raw)
        else:
            data = json.loads(raw)
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        raise InputValidationError(f"Failed to parse incident file: {exc}") from exc
    if not isinstance(data, dict):
        raise InputValidationError("Incident document must be a JSON or YAML object.")
    validate_incident(data)
    return data


def validate_incident(data: dict[str, Any]) -> None:
    required = ["incident_id", "title", "summary", "observations"]
    missing = [field for field in required if field not in data]
    if missing:
        joined = ", ".join(missing)
        raise InputValidationError(f"Incident is missing required fields: {joined}")
    if not isinstance(data["incident_id"], str) or not data["incident_id"].strip():
        raise InputValidationError("incident_id must be a non-empty string.")
    if not isinstance(data["title"], str) or not data["title"].strip():
        raise InputValidationError("title must be a non-empty string.")
    if not isinstance(data["summary"], str) or not data["summary"].strip():
        raise InputValidationError("summary must be a non-empty string.")
    observations = data["observations"]
    if not isinstance(observations, list) or not observations:
        raise InputValidationError("observations must be a non-empty list of strings.")
    if not all(isinstance(item, str) and item.strip() for item in observations):
        raise InputValidationError("observations must contain only non-empty strings.")
    if "citations_present" in data and not isinstance(data["citations_present"], bool):
        raise InputValidationError("citations_present must be a boolean when provided.")


def list_catalog() -> dict[str, Any]:
    return {"failure_modes": FAILURE_MODE_CATALOG}


def analyze_incident(incident: dict[str, Any]) -> dict[str, Any]:
    searchable_parts = [
        incident["title"],
        incident["summary"],
        *incident["observations"],
    ]
    searchable_text = "\n".join(searchable_parts).lower()
    matches: list[dict[str, Any]] = []

    for entry in FAILURE_MODE_CATALOG:
        hits = [keyword for keyword in entry["keywords"] if keyword.lower() in searchable_text]
        if not hits:
            continue
        confidence = _confidence_from_hits(len(hits))
        matches.append(
            {
                "slug": entry["slug"],
                "title": entry["title"],
                "severity": entry["severity"],
                "description": entry["description"],
                "matched_keywords": hits,
                "confidence": confidence,
                "review_questions": entry["review_questions"],
                "mitigations": entry["mitigations"],
            }
        )

    matches.sort(
        key=lambda item: (
            _severity_rank(item["severity"]),
            -len(item["matched_keywords"]),
        )
    )
    return {
        "incident_id": incident["incident_id"],
        "title": incident["title"],
        "match_count": len(matches),
        "overall_risk": _overall_risk(matches),
        "matches": matches,
        "notes": _notes_for_incident(incident, matches),
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Failure Mode Report: {report['incident_id']}",
        "",
        f"**Title:** {report['title']}",
        f"**Overall Risk:** {report['overall_risk']}",
        f"**Matched Failure Modes:** {report['match_count']}",
        "",
    ]
    if not report["matches"]:
        lines.append("No failure modes matched the provided incident.")
        lines.append("")
    for match in report["matches"]:
        lines.extend(
            [
                f"## {match['title']}",
                f"- Severity: {match['severity']}",
                f"- Confidence: {match['confidence']}",
                f"- Matched keywords: {', '.join(match['matched_keywords'])}",
                f"- Description: {match['description']}",
                "- Review questions:",
                *[f"  - {question}" for question in match["review_questions"]],
                "- Mitigations:",
                *[f"  - {mitigation}" for mitigation in match["mitigations"]],
                "",
            ]
        )
    if report["notes"]:
        lines.append("## Notes")
        for note in report["notes"]:
            lines.append(f"- {note}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _overall_risk(matches: list[dict[str, Any]]) -> str:
    severities = {match["severity"] for match in matches}
    if "critical" in severities:
        return "critical"
    if "high" in severities:
        return "high"
    if "medium" in severities:
        return "medium"
    if "low" in severities:
        return "low"
    return "none"


def _notes_for_incident(incident: dict[str, Any], matches: list[dict[str, Any]]) -> list[str]:
    notes: list[str] = []
    if not incident.get("citations_present", True):
        notes.append("Incident explicitly reported missing citations.")
    if not matches:
        notes.append("Review the incident manually if the keyword rules were too narrow.")
    return notes


def _confidence_from_hits(hit_count: int) -> str:
    if hit_count >= 3:
        return "high"
    if hit_count == 2:
        return "medium"
    return "low"


def _severity_rank(severity: str) -> int:
    ranks = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    return ranks.get(severity, 99)

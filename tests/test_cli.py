from __future__ import annotations

import json
from pathlib import Path

from agent_failure_mode_catalog.cli import main

FIXTURES = Path(__file__).resolve().parents[1] / "examples"


def test_analyze_yaml_incident_emits_expected_markdown(capsys) -> None:
    exit_code = main(
        [
            "analyze",
            str(FIXTURES / "unsafe_execution_incident.yaml"),
            "--format",
            "markdown",
        ]
    )
    captured = capsys.readouterr()
    expected = (FIXTURES / "expected_unsafe_execution_report.md").read_text(encoding="utf-8")
    assert exit_code == 0
    assert captured.out == expected


def test_analyze_json_incident_reports_multiple_matches(capsys) -> None:
    exit_code = main(["analyze", str(FIXTURES / "multi_match_incident.json")])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert payload["match_count"] == 3
    assert payload["overall_risk"] == "high"
    assert [match["slug"] for match in payload["matches"]] == [
        "hallucinated_tools",
        "looping_or_stuck_execution",
        "weak_citations",
    ]


def test_invalid_input_returns_non_zero_and_error(capsys) -> None:
    exit_code = main(["analyze", str(FIXTURES / "invalid_incident.yaml")])
    captured = capsys.readouterr()
    assert exit_code == 2
    assert "missing required fields" in captured.err.lower()


def test_catalog_command_lists_built_in_modes(capsys) -> None:
    exit_code = main(["catalog"])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert len(payload["failure_modes"]) == 5
    assert payload["failure_modes"][0]["slug"] == "hallucinated_tools"


def test_output_flag_writes_report(tmp_path: Path) -> None:
    output_path = tmp_path / "report.json"
    exit_code = main(
        [
            "analyze",
            str(FIXTURES / "multi_match_incident.json"),
            "--output",
            str(output_path),
        ]
    )
    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert payload["incident_id"] == "INC-002"

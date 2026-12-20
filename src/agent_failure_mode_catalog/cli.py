"""Command-line interface for the failure-mode catalog."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import CatalogError, analyze_incident, list_catalog, load_incident, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-failure-catalog",
        description=(
            "Analyze local agent incident records against a deterministic "
            "failure-mode catalog."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="Analyze one incident file.")
    analyze.add_argument("input_path", help="Path to an incident YAML or JSON file.")
    analyze.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Output format.",
    )
    analyze.add_argument("--output", help="Optional file path for the rendered report.")

    catalog = subparsers.add_parser("catalog", help="Print the built-in failure-mode catalog.")
    catalog.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Output format.",
    )
    catalog.add_argument("--output", help="Optional file path for the rendered catalog.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "analyze":
            incident = load_incident(args.input_path)
            report = analyze_incident(incident)
            rendered = (
                json.dumps(report, indent=2) + "\n"
                if args.format == "json"
                else render_markdown(report)
            )
        else:
            catalog_payload = list_catalog()
            rendered = (
                json.dumps(catalog_payload, indent=2) + "\n"
                if args.format == "json"
                else _render_catalog_markdown(catalog_payload)
            )
        _write_output(rendered, args.output)
        return 0
    except CatalogError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return exc.exit_code


def _write_output(rendered: str, output_path: str | None) -> None:
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8")
        return
    print(rendered, end="")


def _render_catalog_markdown(payload: dict[str, object]) -> str:
    modes = payload["failure_modes"]
    lines = ["# Agent Failure Mode Catalog", ""]
    for mode in modes:
        lines.extend(
            [
                f"## {mode['title']}",
                f"- Slug: {mode['slug']}",
                f"- Severity: {mode['severity']}",
                f"- Description: {mode['description']}",
                f"- Keywords: {', '.join(mode['keywords'])}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    raise SystemExit(main())

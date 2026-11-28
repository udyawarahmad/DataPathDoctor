#!/usr/bin/env python3
"""Diagnostic report generator for Data Path Doctor.

Takes structured diagnostic data (JSON) and renders a Markdown report using
the skill's template. All text is sanitised for secrets before rendering.

The generator never invents test results: a verification entry is only
rendered as PASSED when the input explicitly says PASSED. Unknown/missing
entries render as NOT RUN.

Usage:
    python3 report_generator.py diagnosis.json [--out report.md] [--template PATH]
    python3 report_generator.py --demo [--out report.md]

Input JSON schema (all fields optional except issue):
    {
      "project": "...", "issue": "...", "status": "...",
      "severity": "low|medium|high|critical",
      "confidence": "HIGH|MEDIUM|LOW",
      "root_cause": "...", "affected_files": ["..."],
      "evidence": ["..."], "fix_applied": "...",
      "verification": [{"name": "API test", "status": "PASSED", "detail": "..."}],
      "files_modified": 0, "remaining_risks": ["..."],
      "unverified_assumptions": ["..."], "inspected": ["..."]
    }
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utilities import normalize_confidence, normalize_status, redact_text, sanitize_for_report  # noqa: E402

DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "diagnostic-report.md"

_DEMO: dict[str, Any] = {
    "project": "Example Stock Screener (illustrative only)",
    "issue": "Stock prices are not appearing.",
    "status": "EXAMPLE — NOT AN EXECUTED INVESTIGATION",
    "confidence": "LOW",
    "root_cause": "Hypothesis: frontend price key differs from API stock_price key.",
    "verification": [
        {"name": "Contract check", "status": "NOT RUN", "detail": "Demo does not execute checks."},
        {"name": "Build", "status": "NOT RUN", "detail": "Demo does not run a build."},
        {"name": "Browser", "status": "NOT AVAILABLE", "detail": "No browser provided by this script."},
    ],
    "files_modified": 0,
    "remaining_risks": ["Illustrative output; no application verification performed."],
}


def _bullet_list(items: list[Any]) -> str:
    if not items:
        return "- None recorded."
    return "\n".join(f"- {redact_text(str(i))}" for i in items)


def _verification_table(entries: list[dict]) -> str:
    if not entries:
        return "| Check | Status | Detail |\n|---|---|---|\n| None run | NOT RUN | No verification entries supplied. |"
    rows = ["| Check | Status | Detail |", "|---|---|---|"]
    for e in entries:
        name = redact_text(str(e.get("name", "Check")))
        status = normalize_status(str(e.get("status", "NOT RUN")))
        detail = redact_text(str(e.get("detail", "")))
        rows.append(f"| {name} | {status} | {detail} |")
    return "\n".join(rows)


def render(data: dict[str, Any], template_text: str | None = None) -> str:
    """Render a Markdown report. Sanitises all user-supplied text."""
    data = sanitize_for_report(data)
    severity = redact_text(str(data.get("severity", "medium"))).upper()
    confidence = normalize_confidence(str(data.get("confidence", "LOW")))
    status = redact_text(str(data.get("status", "DIAGNOSIS COMPLETE")))

    replacements = {
        "{{PROJECT}}": redact_text(str(data.get("project", "Unknown project"))),
        "{{STATUS}}": status,
        "{{SEVERITY}}": severity,
        "{{CONFIDENCE}}": confidence,
        "{{ISSUE}}": redact_text(str(data.get("issue", "No issue description supplied."))),
        "{{ROOT_CAUSE}}": redact_text(str(data.get("root_cause", "Not established — see evidence and unverified assumptions."))),
        "{{AFFECTED_FILES}}": _bullet_list(list(data.get("affected_files", []))),
        "{{EVIDENCE}}": _bullet_list(list(data.get("evidence", []))),
        "{{FIX}}": redact_text(str(data.get("fix_applied", "No fix applied (diagnose/suggest mode)."))),
        "{{VERIFICATION_TABLE}}": _verification_table(list(data.get("verification", []))),
        "{{FILES_MODIFIED}}": str(data.get("files_modified", 0)),
        "{{REMAINING_RISKS}}": _bullet_list(list(data.get("remaining_risks", []))),
        "{{UNVERIFIED}}": _bullet_list(list(data.get("unverified_assumptions", []))),
        "{{INSPECTED}}": _bullet_list(list(data.get("inspected", []))),
    }

    if template_text:
        out = template_text
        for key, value in replacements.items():
            out = out.replace(key, value)
        return out

    # Fallback inline template (kept in sync with templates/diagnostic-report.md)
    return f"""# DATA PATH DOCTOR REPORT

**Project:** {replacements['{{PROJECT}}']}
**Status:** {status}
**Severity:** {severity}
**Confidence:** {confidence}

## Issue
{replacements['{{ISSUE}}']}

## Root Cause
{replacements['{{ROOT_CAUSE}}']}

## Affected Files
{replacements['{{AFFECTED_FILES}}']}

## Evidence
{replacements['{{EVIDENCE}}']}

## Fix
{replacements['{{FIX}}']}

## Verification
{replacements['{{VERIFICATION_TABLE}}']}

## Files Modified
{replacements['{{FILES_MODIFIED}}']}

## Remaining Risks
{replacements['{{REMAINING_RISKS}}']}

## Unverified Assumptions
{replacements['{{UNVERIFIED}}']}

## Files Inspected
{replacements['{{INSPECTED}}']}
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a diagnostic report (Markdown).")
    ap.add_argument("input", nargs="?", help="JSON file with diagnostic data")
    ap.add_argument("--demo", action="store_true", help="Render the built-in demo report")
    ap.add_argument("--out", help="Write Markdown to this file instead of stdout")
    ap.add_argument("--template", help="Path to a custom report template")
    args = ap.parse_args()

    if args.demo:
        data = _DEMO
    elif args.input:
        try:
            data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        except Exception as e:
            print(json.dumps({"error": f"Could not read input JSON: {e}"}), file=sys.stderr)
            return 2
        if not isinstance(data, dict):
            print(json.dumps({"error": "Input JSON must be an object"}), file=sys.stderr)
            return 2
    else:
        ap.print_help()
        return 2

    template_text = None
    if args.template:
        template_text = Path(args.template).read_text(encoding="utf-8")
    elif DEFAULT_TEMPLATE.exists():
        template_text = DEFAULT_TEMPLATE.read_text(encoding="utf-8")

    report = render(data, template_text)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

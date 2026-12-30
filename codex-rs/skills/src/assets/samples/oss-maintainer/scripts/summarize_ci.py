#!/usr/bin/env python3
"""Summarize failed jobs and steps from `gh run view --json ...` output."""

import argparse
import json
import sys
from typing import Any


FAILED_CONCLUSIONS = {
    "action_required",
    "cancelled",
    "failure",
    "startup_failure",
    "stale",
    "timed_out",
}


def summarize_run(run: dict[str, Any]) -> str:
    jobs = run.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError("input must include a jobs array from `gh run view --json jobs`")

    lines = [
        f"CI run: {run.get('name') or 'unnamed run'}",
        f"Status: {run.get('status') or 'unknown'}",
        f"Conclusion: {run.get('conclusion') or 'not available'}",
    ]
    if run.get("url"):
        lines.append(f"URL: {run['url']}")

    failures = []
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError("each entry in jobs must be an object")
        conclusion = str(job.get("conclusion") or "").casefold()
        failed_steps = []
        steps = job.get("steps") or []
        if not isinstance(steps, list):
            raise ValueError("job steps must be an array")
        for step in steps:
            if not isinstance(step, dict):
                raise ValueError("each entry in steps must be an object")
            step_conclusion = str(step.get("conclusion") or "").casefold()
            if step_conclusion in FAILED_CONCLUSIONS:
                failed_steps.append((step.get("name") or "unnamed step", step_conclusion))
        if conclusion in FAILED_CONCLUSIONS or failed_steps:
            failures.append(
                (
                    job.get("name") or "unnamed job",
                    conclusion or "step failure",
                    failed_steps,
                )
            )

    if not failures:
        lines.extend(
            [
                "",
                "No failed jobs or steps were reported in the supplied data.",
                "Confirm the run is complete and inspect its logs before treating this as a pass.",
            ]
        )
        return "\n".join(lines)

    lines.extend(["", "Failed jobs:"])
    for name, conclusion, steps in failures:
        lines.append(f"- {name} ({conclusion})")
        for step_name, step_conclusion in steps:
            lines.append(f"  - {step_name} ({step_conclusion})")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if sys.stdin.isatty():
        parser.error("pipe JSON from `gh run view --json name,status,conclusion,url,jobs` to stdin")
    try:
        run = json.load(sys.stdin)
    except json.JSONDecodeError as error:
        parser.error(f"invalid JSON input: {error}")
    if not isinstance(run, dict):
        parser.error("input must be a JSON object")
    try:
        print(summarize_run(run))
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

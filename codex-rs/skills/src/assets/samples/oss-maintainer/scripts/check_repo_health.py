#!/usr/bin/env python3
"""Detect common open-source maintainer resources without assigning a quality score."""

import argparse
import json
from pathlib import Path


def _find_files(root: Path, locations: tuple[Path, ...], names: set[str]) -> list[str]:
    found = []
    for location in locations:
        directory = root / location
        if not directory.is_dir():
            continue
        for entry in directory.iterdir():
            if entry.name.casefold() in names and entry.is_file():
                found.append(entry.relative_to(root).as_posix())
    return sorted(found)


def inspect_repository(root: Path) -> dict[str, object]:
    checks = {
        "readme": _find_files(root, (Path("."),), {"readme", "readme.md", "readme.rst"}),
        "license": _find_files(
            root,
            (Path("."),),
            {"license", "license.md", "license.txt", "copying"},
        ),
        "contributing_guide": _find_files(
            root,
            (Path("."), Path(".github")),
            {"contributing", "contributing.md", "contributing.rst"},
        ),
        "security_policy": _find_files(
            root,
            (Path("."), Path(".github")),
            {"security", "security.md", "security.rst"},
        ),
        "code_of_conduct": _find_files(
            root,
            (Path("."), Path(".github")),
            {"code_of_conduct", "code_of_conduct.md", "code_of_conduct.rst"},
        ),
        "changelog": _find_files(
            root,
            (Path("."),),
            {"changelog", "changelog.md", "changes.md", "history.md"},
        ),
    }

    workflows = root / ".github" / "workflows"
    checks["github_actions"] = (
        sorted(
            path.relative_to(root).as_posix()
            for path in workflows.rglob("*")
            if path.is_file() and path.suffix.casefold() in {".yml", ".yaml"}
        )
        if workflows.is_dir()
        else []
    )

    issue_templates = root / ".github" / "ISSUE_TEMPLATE"
    issue_config = root / ".github" / "ISSUE_TEMPLATE" / "config.yml"
    checks["issue_templates"] = (
        sorted(
            path.relative_to(root).as_posix()
            for path in issue_templates.iterdir()
            if path.is_file()
        )
        if issue_templates.is_dir()
        else []
    )
    if issue_config.is_file() and issue_config.relative_to(root).as_posix() not in checks["issue_templates"]:
        checks["issue_templates"].append(issue_config.relative_to(root).as_posix())

    return {
        "repository": str(root),
        "checks": [
            {
                "name": name,
                "status": "detected" if paths else "not_detected",
                "paths": paths,
            }
            for name, paths in checks.items()
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, help="Path to a checked-out repository")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()

    root = args.repository.expanduser().resolve()
    if not root.is_dir():
        parser.error(f"repository path is not a directory: {root}")

    report = inspect_repository(root)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Maintainer resource scan: {report['repository']}")
        for check in report["checks"]:
            paths = ", ".join(check["paths"]) if check["paths"] else "none detected"
            print(f"- {check['name']}: {check['status']} ({paths})")
        print("This is a file-presence checklist, not a project quality or compliance score.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_DIR = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "assets"
    / "samples"
    / "oss-maintainer"
)
SCRIPTS_DIR = SKILL_DIR / "scripts"


class OssMaintainerToolsTests(unittest.TestCase):
    def test_repo_health_reports_detected_and_missing_resources(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "README.md").write_text("Project")
            (root / "LICENSE").write_text("License")
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "ci.yaml").write_text("name: CI")

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "check_repo_health.py"),
                    "--json",
                    str(root),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

        report = json.loads(result.stdout)
        checks = {check["name"]: check for check in report["checks"]}
        self.assertEqual(checks["readme"]["status"], "detected")
        self.assertEqual(checks["github_actions"]["paths"], [".github/workflows/ci.yaml"])
        self.assertEqual(checks["code_of_conduct"]["status"], "not_detected")

    def test_ci_summary_lists_failed_jobs_and_steps(self):
        run = {
            "name": "CI",
            "status": "completed",
            "conclusion": "failure",
            "url": "https://github.com/example/project/actions/runs/123",
            "jobs": [
                {
                    "name": "linux",
                    "conclusion": "failure",
                    "steps": [
                        {"name": "Install", "conclusion": "success"},
                        {"name": "Unit tests", "conclusion": "failure"},
                    ],
                }
            ],
        }
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "summarize_ci.py")],
            input=json.dumps(run),
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("- linux (failure)", result.stdout)
        self.assertIn("  - Unit tests (failure)", result.stdout)

    def test_ci_summary_does_not_claim_an_incomplete_run_passed(self):
        run = {"name": "CI", "status": "in_progress", "conclusion": None, "jobs": []}
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "summarize_ci.py")],
            input=json.dumps(run),
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("Confirm the run is complete", result.stdout)

    def test_ci_summary_help_is_available_without_piped_input(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "summarize_ci.py"), "--help"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("Summarize failed jobs and steps", result.stdout)


if __name__ == "__main__":
    unittest.main()

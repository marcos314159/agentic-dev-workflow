import re
import unittest

from support import BASE


class WorkflowContractTests(unittest.TestCase):
    def test_stack_jobs_require_project_and_reusable_gate(self):
        folder = BASE / "templates/workflows"
        expected = {
            "python": ("--require-hashes", "ruff format", "ruff check", "tests/unit", "tests/integration",
                       "build --no-isolation", "pip-audit"),
            "javascript": ("npm ci --ignore-scripts", "format:check", "lint", "typecheck", "test:unit",
                           "test:integration", "npm run build", "npm audit"),
            "static": ("lint:html", "lint:css", "test:unit", "npm run build", "test:links", "test:integration", "npm audit"),
            "dotnet": ("--locked-mode", "NuGetAuditMode=all", "--verify-no-changes", "RunAnalyzersDuringBuild",
                       "dotnet build", "tests/Unit", "tests/Integration"),
        }
        for name, terms in expected.items():
            data = (folder / (name + ".yml")).read_text(encoding="utf-8")
            with self.subTest(name=name):
                for term in (*terms, "  pull_request:", "  workflow_call:", "needs: verificar", "if: always()",
                             "./.github/workflows/analysis.yml", "${{ needs.verificar.result }}"):
                    self.assertIn(term, data)
        analysis = (folder / "analysis.yml").read_text(encoding="utf-8")
        for term in ("workflow_call:", 'test "$VERIFIED" = success', "--require-hashes", "semgrep scan",
                     "--config .ci/semgrep.yml", "--strict --error"):
            self.assertIn(term, analysis)

    def test_inactive_ci_uses_pinned_actions_and_scoped_permissions(self):
        folder = BASE / "templates/workflows"
        for file in folder.glob("*.yml"):
            data = file.read_text(encoding="utf-8")
            with self.subTest(name=file.name):
                for term in ("pull_request_target", "secrets: inherit", "continue-on-error", "write-all"):
                    self.assertNotIn(term, data)
                if file.name != "entrega.yml":
                    self.assertNotRegex(data, r": write\b")
                self.assertIn("timeout-minutes:", data)
                self.assertIn("persist-credentials: false", data)
                for action in re.findall(r"uses: ([^\s]+)", data):
                    if not action.startswith("./"):
                        self.assertRegex(action, r"^[a-zA-Z0-9_/-]+@[0-9a-f]{40}$")

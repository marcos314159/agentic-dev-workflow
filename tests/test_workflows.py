import re
import unittest

from support import BASE


class WorkflowContractTests(unittest.TestCase):
    def test_stack_jobs_require_project_and_reusable_gate(self):
        folder = BASE / "templates/workflows"
        npm = ("npm ci --ignore-scripts", "npm run format:check", "npm run test:unit",
               "npm run test:integration", "npm run build", "npm audit --audit-level=high")
        expected = {
            "python": ("python -m pip install --require-hashes --only-binary=:all: -r .ci/python.lock",
                       "ruff format --check .", "ruff check .", "python -m pytest -q tests/unit",
                       "python -m pytest -q tests/integration", "python -m build --no-isolation",
                       "pip-audit --require-hashes --no-deps -r .ci/python.lock"),
            "javascript": (*npm, "npm run lint", "npm run typecheck"),
            "static": (*npm, "npm run lint:html", "npm run lint:css", "npm run test:links"),
            "dotnet": ("dotnet restore Project.sln --locked-mode -p:NuGetAudit=true -p:NuGetAuditMode=all -p:TreatWarningsAsErrors=true",
                       "dotnet format Project.sln --no-restore --verify-no-changes",
                       "dotnet build Project.sln -c Release --no-restore -warnaserror -p:RunAnalyzersDuringBuild=true",
                       "dotnet test tests/Unit/Unit.csproj -c Release --no-build -- RunConfiguration.TreatNoTestsAsError=true",
                       "dotnet test tests/Integration/Integration.csproj -c Release --no-build -- RunConfiguration.TreatNoTestsAsError=true"),
        }
        for name, required in expected.items():
            data = (folder / (name + ".yml")).read_text(encoding="utf-8")
            with self.subTest(name=name):
                header, jobs = data.split("\njobs:\n")
                verify, gate = jobs.split("\n  gate:\n")
                self.assertTrue(verify.startswith("  verificar:\n"))
                # Os quatro modelos usam passos run escalares em uma linha.
                commands = re.findall(r"^      - run: (.+)$", verify, re.M)
                commands = {cmd[1:-1] if cmd.startswith("'") and cmd.endswith("'") else cmd for cmd in commands}
                self.assertFalse(set(required) - commands, set(required) - commands)
                for term in ("  pull_request:", "  workflow_call:"):
                    self.assertIn(term, header.splitlines())
                for line in ("    needs: verificar", "    if: always()", "    uses: ./.github/workflows/analysis.yml",
                             "      verification: ${{ needs.verificar.result }}"):
                    self.assertIn(line, gate.splitlines())
        analysis = (folder / "analysis.yml").read_text(encoding="utf-8").splitlines()
        for line in ("  workflow_call:", "          VERIFIED: ${{ inputs.verification }}",
                     '        run: test "$VERIFIED" = success',
                     "      - run: 'python -m pip install --require-hashes --only-binary=:all: -r .ci/analysis.lock'",
                     "      - run: semgrep scan --config .ci/semgrep.yml --metrics=off --strict --error ."):
            self.assertIn(line, analysis)

    def test_release_requires_protected_tag_verification_and_environment(self):
        data = (BASE / "templates/workflows/entrega.yml").read_text(encoding="utf-8")
        header, jobs = data.split("\njobs:\n")
        self.assertEqual(header.split("on:\n")[1].split("\n\n")[0], "  workflow_dispatch:")
        verify, publish = jobs.split("\n  publicar:\n")
        for line in ("  verificar:", "    if: github.ref_type == 'tag' && github.ref_protected && startsWith(github.ref_name, 'v')",
                     "      contents: read", "      - run: python -I -B -m unittest discover -s tests -v",
                     "      - run: python -I -B scripts/foundation.py estrutura"):
            self.assertIn(line, verify.splitlines())
        for line in ("    needs: verificar", "    environment: release", "      contents: write"):
            self.assertIn(line, publish.splitlines())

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

"""Testes offline. Cada fixture vive em um diretório temporário nesta worktree."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import uuid4


BASE = Path(__file__).absolute().parent.parent
SCRIPT = BASE / "scripts" / "foundation.py"
spec = importlib.util.spec_from_file_location("foundation", SCRIPT)
foundation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(foundation)


def cli(*args, env=None):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(SCRIPT), *args],
        cwd=BASE, env=env, capture_output=True, timeout=15, check=False,
    )


class Fixture(unittest.TestCase):
    def setUp(self):
        self.root = BASE / f".foundation-test-{uuid4().hex}"
        self.root.mkdir()
        self.addCleanup(self.clean_fixture)

    def clean_fixture(self):
        actual = self.root.resolve(strict=True)
        if actual.parent != BASE.resolve(strict=True) or actual != self.root:
            raise ValueError("fixture fora do escopo")
        shutil.rmtree(actual)

    def populate(self):
        for relative in foundation.REQUIRED:
            file = self.root / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("fixture\n", encoding="ascii")

    def check(self, command, expected):
        result = cli(command, "--root", self.root.name)
        self.assertEqual(result.returncode, expected)
        self.assertEqual(result.stderr, b"")
        payload = json.loads(result.stdout)
        self.assertEqual(payload["schema"], 1)
        self.assertIs(payload["ok"], expected == 0)
        return payload["checks"]

    def test_complete_fixture_and_repeat(self):
        self.populate()
        checks = self.check("estrutura", 0)
        self.assertEqual(len(checks), len(foundation.REQUIRED))
        self.assertEqual(checks, self.check("estrutura", 0))
        self.assertTrue(all(self.check("seguranca", 0).values()))

    def test_empty_directory_lists_missing_components(self):
        checks = self.check("estrutura", 1)
        self.assertFalse(any(checks.values()))
        self.assertIn("estrutura.skills/revisao-seguranca/SKILL.md", checks)

    def test_zero_length_and_wrong_type(self):
        (self.root / "README.md").touch()
        (self.root / "AGENTS.md").mkdir()
        (self.root / "templates").touch()
        checks = self.check("estrutura", 1)
        for name in ("README.md", "AGENTS.md", "templates/issue.md"):
            self.assertFalse(checks[f"estrutura.{name}"])

    def test_both_yaml_extensions_and_benign_file(self):
        workflows = self.root / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (workflows / "ci.yml.example").touch()
        self.check("seguranca", 0)
        for suffix in ("YML", "yaml"):
            with self.subTest(suffix=suffix):
                active = workflows / f"example.{suffix}"
                active.touch()
                self.assertFalse(self.check("seguranca", 1)["seguranca.workflows_inativos"])
                active.unlink()

    def test_malformed_workflow_directory_fails_closed(self):
        (self.root / ".github").touch()
        self.assertFalse(self.check("seguranca", 1)["seguranca.workflows_inativos"])

    def test_sensitive_name_is_detected_without_reading_content(self):
        marker = "SYNTHETIC_PRIVATE_123"
        content = "SYNTHETIC_CONTENT_789"
        (self.root / f".env.{marker}").write_text(content, encoding="ascii")
        env = {"FOUNDATION_SYNTHETIC_TEST": "SYNTHETIC_ENV_456"}
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        result = cli("diagnostico", "--root", self.root.name, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)["checks"]["seguranca.nomes_na_raiz"])
        for value in (marker, content, self.root.name, env["FOUNDATION_SYNTHETIC_TEST"]):
            self.assertNotIn(value.encode(), result.stdout + result.stderr)
        with patch("builtins.open", side_effect=AssertionError("conteúdo acessado")), \
             patch("io.open", side_effect=AssertionError("conteúdo acessado")):
            self.assertFalse(foundation.security(self.root)["seguranca.nomes_na_raiz"])

    def test_unreadable_security_scope_is_a_failure(self):
        with patch.object(os, "scandir", side_effect=PermissionError("SYNTHETIC_PRIVATE")):
            self.assertFalse(foundation.security(self.root)["seguranca.nomes_na_raiz"])

    def test_isolation_check_uses_effective_interpreter_flags(self):
        for isolated in (0, 1):
            with self.subTest(isolated=isolated), patch.object(sys, "flags", SimpleNamespace(isolated=isolated)):
                self.assertIs(foundation.security(self.root)["seguranca.python_isolado"], bool(isolated))

    def test_reparse_point_rejected_as_parent_and_leaf(self):
        self.populate()
        original_lstat = Path.lstat
        for relative in ("templates", "templates/issue.md"):
            flagged = self.root / relative

            def fake_lstat(path):
                info = original_lstat(path)
                if path == flagged:
                    return SimpleNamespace(st_mode=info.st_mode, st_size=info.st_size,
                                           st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                return info

            with self.subTest(relative=relative), patch.object(Path, "lstat", fake_lstat):
                self.assertFalse(foundation.structure(self.root)["estrutura.templates/issue.md"])
                with self.assertRaises(ValueError):
                    foundation.target(f"{self.root.name}/{relative}")

    def test_symlink_flag_without_windows_attributes(self):
        info = SimpleNamespace(st_mode=stat.S_IFLNK)
        with patch.object(Path, "lstat", return_value=info), self.assertRaises(ValueError):
            foundation.metadata(self.root)

    def test_invalid_targets_and_arguments_have_stable_errors(self):
        cases = [
            (), ("SYNTHETIC_PRIVATE",), ("estrutura", "--SYNTHETIC_PRIVATE"),
            ("seguranca", "--root"), ("diagnostico", "--root", str(self.root)),
            ("seguranca", "--root=ausente", "--root", "."),
        ]
        for raw in ("", "..", "../SYNTHETIC_PRIVATE", ".git", ".AWS", ".env.local",
                    r"C:relative", r"\\server\share", "a:b", "dir.", "NUL.txt",
                    "dir/../out", self.root.name + "/absent"):
            cases.append(("seguranca", "--root", raw))
        for arguments in cases:
            with self.subTest(arguments=arguments):
                result = cli(*arguments)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stderr, b"")
                self.assertEqual(json.loads(result.stdout), {
                    "schema": 1, "ok": False, "erro": "uso_ou_alvo_invalido",
                })

    def test_subdirectory_target_and_both_separators(self):
        path = self.root / "interno"
        path.mkdir()
        for slash in ("/", "\\"):
            self.assertEqual(foundation.target(self.root.name + slash + "interno"), path)


class EnvironmentTests(unittest.TestCase):
    def test_inventory_covers_distribution_directories(self):
        patterns = ("docs/*.md", "templates/*.md", "templates/workflows/*.yml", "templates/gates/*.json",
                    "skills/*/SKILL.md", "pilot/*.md", "pilot/*.py", "pilot/fixtures/*.json",
                    "scripts/*.py", "scripts/workflowlib/*.py", "tests/*.py", "tests/fixtures/gates/*")
        expected = {"AGENTS.md", "README.md", "PROGRESS.md", ".gitignore", ".gitattributes"}
        for pattern in patterns:
            expected.update(path.relative_to(BASE).as_posix() for path in BASE.glob(pattern) if path.is_file())
        self.assertEqual(set(foundation.REQUIRED), expected)
        self.assertEqual(len(foundation.REQUIRED), len(expected))

    def test_required_executable_absent_and_old_python(self):
        with patch.object(sys, "version_info", (3, 8)), patch.object(foundation.shutil, "which", return_value=None):
            self.assertFalse(any(foundation.environment().values()))

    def test_both_powershell_names_supported(self):
        for shell in ("pwsh", "powershell"):
            with self.subTest(shell=shell), patch.object(
                foundation.shutil, "which", side_effect=lambda name: name if name in {"git", shell} else None
            ):
                self.assertTrue(all(foundation.environment().values()))

    def test_diagnostic_aggregates_all_groups(self):
        result = cli("diagnostico")
        checks = json.loads(result.stdout)["checks"]
        self.assertEqual(result.returncode, 0 if all(checks.values()) else 1)
        self.assertEqual(set(key.split(".")[0] for key in checks), {"estrutura", "ambiente", "seguranca"})
        self.assertEqual([key for key in checks if key.startswith("estrutura.") and not checks[key]], [])


if __name__ == "__main__":
    unittest.main()

"""Auditoria dirigida offline. Cada variante atua em uma cópia privada do inventário."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foundation import BASE, REQUIRED
from workflowlib.policy import asset


LIB = "scripts/workflowlib/"
GATES = "test_gates.GateTests."
BOARD = "test_tasks.BoardTests."
TRUST = "test_security.TrustBoundaryTests."
# Cada mudança depende de uma âncora única. A variante de escopo usa um arquivo sintético.
CASES = (
    ("gate", "gates", 'approved = all(', 'approved = not all(',
     GATES + "test_synthetic_sources_severity_optional_and_gate_markdown"),
    ("ttl", "gates", "not 0 <= age <= TTL", "age < 0",
     GATES + "test_missing_optional_invalid_required_and_freshness"),
    ("obrigatorio", "policy", "not CORE <= required or required & optional", "required & optional",
     TRUST + "test_profile_cannot_grant_privileges_or_select_commands"),
    ("transicao", "tasks", 'if row["state"] != state:', 'if False:',
     "test_robustness.RobustnessTests.test_invalid_transitions_leave_state_and_history_intact"),
    ("dependencia", "tasks", "WHERE d.task=t.id AND p.state!='completed'", "WHERE 0",
     BOARD + "test_priority_assignment_dependency_and_review"),
    ("tentativa", "tasks", 'bounded_int(attempt, 1, 10) != row["attempt"]', "False",
     BOARD + "test_attempt_fence_and_exhausted_queue"),
    ("vagas", "tasks", "len(running) >= capacity or worker in running", "worker in running",
     BOARD + "test_priority_assignment_dependency_and_review"),
    ("escopo", "policy", "or name not in allowed:", 'or (name not in allowed and name != "docs/governanca.md"):',
     TRUST + "test_paths_rejected_before_open_and_reparse_on_parent_or_leaf"),
    ("politica", "policy", "!= expected:", "!= expected and False:",
     TRUST + "test_policy_change_requires_new_reviewed_reference"),
    ("json", "policy", "if len(obj) != len(pairs):", "if False:",
     TRUST + "test_profile_cannot_grant_privileges_or_select_commands"),
)

# Erro de carga, exceção inesperada e skip têm resultado distinto de falha de asserção.
PROBE = """
import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / 'tests'))
suite = unittest.defaultTestLoader.loadTestsFromName(sys.argv[1])
result = unittest.TestResult()
suite.run(result)
print(json.dumps([result.testsRun, len(result.failures), len(result.errors), len(result.skipped)]))
"""


def probe(folder, test):
    run = subprocess.run([sys.executable, "-I", "-B", "-c", PROBE, test], cwd=folder,
                         capture_output=True, timeout=30)
    if run.returncode or run.stderr:
        return None
    total, failures, errors, skips = json.loads(run.stdout)
    if total == 1 and not errors and not skips:
        return "falhou" if failures else "passou"
    return None


def evaluate(case):
    name, module, before, after, test = case
    folder = BASE / (".foundation-test-" + uuid4().hex[:16])
    folder.mkdir()
    try:
        for relative in REQUIRED:
            file = folder / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(asset(BASE, relative, REQUIRED))
        path = folder / (LIB + module + ".py")
        original = path.read_text(encoding="utf-8")
        if original.count(before) != 1 or probe(folder, test) != "passou":
            return "inconclusiva"
        path.write_text(original.replace(before, after), encoding="utf-8")
        result = probe(folder, test)
        return {"falhou": "detectada", "passou": "sobrevivente"}.get(result, "inconclusiva")
    except (ValueError, OSError, subprocess.TimeoutExpired):
        return "inconclusiva"
    finally:
        if folder.resolve(strict=True) != folder or folder.parent != BASE:
            raise RuntimeError("invalid_fixture")
        shutil.rmtree(folder)


if __name__ == "__main__":
    results = {case[0]: evaluate(case) for case in CASES}
    print(json.dumps(results, sort_keys=True))
    sys.exit(0 if all(state == "detectada" for state in results.values()) else 1)

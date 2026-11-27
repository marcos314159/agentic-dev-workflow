import json
import sqlite3
import subprocess
from unittest.mock import patch

from support import BASE, LocalCase
from workflowlib import gates, tasks
from workflowlib.adapters import analyze
from workflowlib.local import Invalid, space_dir
from workflowlib.storage import SCHEMA, session


class GateTests(LocalCase):
    def source(self):
        for name in gates.ALLOWED:
            path = self.base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((BASE / name).read_bytes())
        return self.base

    def test_two_real_processes_and_manual_gate_binding(self):
        self.init()
        self.move(tasks.add, "verify", "Synthetic", 5, ["AC=Required"], [], None, "pilot")
        self.move(tasks.claim, "one")
        self.move(tasks.review, "verify", "one", 1, ["AC"])
        with self.assertRaisesRegex(Invalid, "gate_not_approved"):
            self.move(tasks.complete, "verify", 1)
        with self.assertRaisesRegex(Invalid, "invalid_gate_binding"):
            gates.execute(self.space, "pilot", "verify", 2, base=self.base)
        result = gates.execute(self.space, "pilot", "verify", 1, base=self.base)
        self.assertTrue(result["approved"])
        self.assertEqual({c["id"]: c["count"] for c in result["checks"]}, {"policy": 2, "pilot": 3, "unit": 4})
        self.assertEqual([c["exit_code"] for c in result["checks"]], [None, 0, 0])
        self.assertEqual(self.move(tasks.complete, "verify", 1)["state"], "completed")

    def test_synthetic_sources_severity_optional_and_gate_markdown(self):
        self.init()
        result = gates.execute(self.space, "fixtures", base=self.base)
        checks = {c["id"]: c for c in result["checks"]}
        self.assertFalse(result["approved"])
        self.assertEqual((checks["semgrep"]["required"], checks["semgrep"]["severity"]), (True, "medium"))
        self.assertEqual((checks["eslint"]["required"], checks["eslint"]["severity"]), (False, "high"))
        self.assertEqual(checks["junit"]["count"], 2)
        self.assertEqual(checks["sonarqube"]["status"], "passed")
        self.assertTrue(all(checks[name]["source"] == "synthetic" for name in gates.SAMPLES))
        self.assertIn("| semgrep | sim | synthetic | failed | medium |", gates.markdown(result))

    def test_missing_optional_invalid_required_and_freshness(self):
        self.init()
        source = self.source()
        (source / gates.SAMPLES["semgrep"]).write_text('{"results":[],"errors":[]}', encoding="utf-8")
        (source / gates.SAMPLES["junit"]).unlink()
        result = gates.execute(self.space, "fixtures", base=self.base, source=source)
        self.assertTrue(result["approved"])
        self.assertEqual(next(c["status"] for c in result["checks"] if c["id"] == "junit"), "missing")
        with session(self.space, base=self.base) as db:
            for offset in (0, gates.TTL):
                view = gates.report(db, result["id"], source=source, now=result["created"] + offset)
                self.assertTrue(view["approved"])
            for offset in (-1, gates.TTL + 1):
                view = gates.report(db, result["id"], source=source, now=result["created"] + offset)
                self.assertFalse(view["approved"])
                self.assertEqual({c["status"] for c in view["checks"]}, {"stale"})
            (source / gates.SAMPLES["semgrep"]).write_bytes(b"{}")
            view = gates.report(db, result["id"], source=source)
            self.assertFalse(view["approved"])
            self.assertEqual(next(c["status"] for c in view["checks"] if c["id"] == "semgrep"), "stale")
        rerun = gates.execute(self.space, "fixtures", base=self.base, source=source)
        self.assertEqual(next(c["status"] for c in rerun["checks"] if c["id"] == "semgrep"), "invalid")

    def test_evidence_expires_when_validation_dependency_changes(self):
        self.init()
        source = self.source()
        dependencies = (
            "scripts/foundation.py", "scripts/workflowlib/__init__.py",
            "scripts/workflowlib/local.py", "scripts/workflowlib/storage.py",
        )
        # Prepare também os arquivos ausentes de um catálogo incompleto, para
        # que a regressão detecte a falta de hash e não um FileNotFoundError.
        for name in dependencies:
            path = source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((BASE / name).read_bytes())
        result = gates.execute(self.space, "pilot", base=self.base, source=source)
        self.assertTrue(result["approved"])
        with session(self.space, base=self.base) as db:
            for name in dependencies:
                with self.subTest(name=name):
                    path = source / name
                    original = path.read_bytes()
                    try:
                        path.write_bytes(original + b"\n# synthetic revision\n")
                        view = gates.report(db, result["id"], source=source, now=result["created"])
                        self.assertFalse(view["approved"])
                        self.assertEqual({c["status"] for c in view["checks"]}, {"stale"})
                    finally:
                        path.write_bytes(original)
            self.assertTrue(gates.report(db, result["id"], source=source,
                                         now=result["created"])["approved"])

    def test_report_tampering_and_missing_run(self):
        self.init()
        with self.assertRaisesRegex(Invalid, "missing_evidence"):
            self.move(gates.report, "absent")
        result = gates.execute(self.space, base=self.base)
        with session(self.space, base=self.base) as db:
            raw = json.loads(db.execute("SELECT evidence FROM gate_runs").fetchone()[0])
            raw["checks"]["pilot"]["exit_code"] = 1
            edited = gates.pack(raw)
            db.execute("UPDATE gate_runs SET evidence=?,checksum=?", (edited, gates.digest(edited.encode())))
        invalid = self.move(gates.report, result["id"])
        self.assertFalse(invalid["approved"])
        self.assertEqual(next(c["status"] for c in invalid["checks"] if c["id"] == "pilot"), "invalid")
        with session(self.space, base=self.base) as db:
            db.execute("UPDATE gate_runs SET evidence=?", ('{"approved":true}',))
        with self.assertRaisesRegex(Invalid, "invalid_evidence"):
            self.move(gates.report, result["id"])

        with session(self.space, base=self.base) as db:
            db.execute("UPDATE gate_runs SET evidence=?", (b"SYNTHETIC",))
        with self.assertRaisesRegex(Invalid, "invalid_evidence"):
            self.move(gates.report, result["id"])

    def test_report_requires_explicit_binding_fields(self):
        self.init()
        result = gates.execute(self.space, base=self.base)
        with session(self.space, base=self.base) as db:
            raw = json.loads(db.execute("SELECT evidence FROM gate_runs").fetchone()[0])
            del raw["attempt"]
            edited = gates.pack(raw)
            db.execute("UPDATE gate_runs SET evidence=?,checksum=?", (edited, gates.digest(edited.encode())))
        with self.assertRaisesRegex(Invalid, "invalid_evidence"):
            self.move(gates.report, result["id"])

    def test_report_failure_rolls_back_new_run(self):
        self.init()
        with patch.object(gates, "report", side_effect=OSError("synthetic")), self.assertRaises(OSError):
            gates.execute(self.space, base=self.base)
        with session(self.space, base=self.base) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM gate_runs").fetchone()[0], 0)
        retry = gates.execute(self.space, base=self.base)
        self.assertTrue(retry["approved"])

    def test_unreviewed_program_and_changed_policy_prevent_execution(self):
        self.init()
        source = self.source()
        with (source / "pilot/stock.py").open("ab") as file:
            file.write(b"\n# synthetic change")
        with patch.object(gates, "native", side_effect=AssertionError("unexpected process")):
            result = gates.execute(self.space, base=self.base, source=source)
            self.assertEqual([r["status"] for r in result["checks"]], ["passed", "blocked", "blocked"])
            (source / "AGENTS.md").write_bytes(b"synthetic policy")
            result = gates.execute(self.space, base=self.base, source=source)
            self.assertEqual(result["checks"][0]["severity"], "critical")
            self.assertFalse(result["approved"])

    def test_expired_runner_and_false_success(self):
        source = self.source()
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("synthetic", 15)):
            self.assertEqual(gates.measure(source, "pilot", "pilot", True)["status"], "timeout")
        with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, b"{}", b"")):
            self.assertEqual(gates.measure(source, "pilot", "pilot", True)["status"], "invalid")
            self.assertEqual(gates.measure(source, "pilot", "unit", True)["status"], "failed")

    def test_inconsistent_tool_results(self):
        for name, data in (("semgrep", '{"results":[],"errors":[{}]}'),
                           ("eslint", '[{"messages":[],"errorCount":1,"warningCount":0}]'),
                           ("sonarqube", '{"projectStatus":{"status":"OK","conditions":[{"status":"ERROR"}]}}'),
                           ("junit", '<testsuite tests="1" failures="0" errors="0" skipped="0"/>')):
            with self.subTest(name=name), self.assertRaises(Invalid):
                analyze(name, data.encode())

    def test_existing_v1_task_and_history_survive_upgrade(self):
        path = space_dir(self.space, True, self.base) / "tasks.db"
        db = sqlite3.connect(path)
        try:
            for sql in SCHEMA:
                db.execute(sql)
            db.execute("PRAGMA user_version=1")
            db.execute("INSERT INTO settings VALUES(1,1,2)")
            db.execute("INSERT INTO tasks(id,title,priority) VALUES('legacy','Synthetic',3)")
            db.execute("INSERT INTO criteria(task,code,description) VALUES('legacy','AC','Old')")
            db.execute("""INSERT INTO events(task,action,state,attempt) VALUES('legacy','create','pending',0)""")
            db.commit()
        finally:
            db.close()
        self.assertEqual(self.move(tasks.claim, "worker")["id"], "legacy")
        self.assertEqual([e["action"] for e in self.move(tasks.events)], ["create", "claim"])

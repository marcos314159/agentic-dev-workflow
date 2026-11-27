from concurrent.futures import ThreadPoolExecutor
import json
import sqlite3
import subprocess
import sys
from threading import Barrier

from support import BASE, LocalCase
from workflowlib import tasks
from workflowlib.local import Invalid, space_dir
from workflow import parser


class RobustnessTests(LocalCase):
    def add(self, task):
        return self.move(tasks.add, task, "Synthetic", 5, ["AC=One", "BC=Two"])

    def test_simultaneous_claims_and_failures(self):
        self.init(capacity=2, attempts=1)
        for task in ("a", "b", "c", "d"):
            self.add(task)
        barrier = Barrier(4)
        def contender(worker):
            barrier.wait(timeout=8)
            try:
                return self.move(tasks.claim, worker)
            except Invalid as exc:
                self.assertEqual(str(exc), "no_work_available")
                return None
        with ThreadPoolExecutor(4) as pool:
            active = [r for r in pool.map(contender, ("w1", "w2", "w3", "w4")) if r]
            self.assertEqual(sorted(r["id"] for r in active), ["a", "b"])
            failures = Barrier(2)
            def fail(row):
                failures.wait(timeout=8)
                return self.move(tasks.unsuccessful, row["id"], 1, "fail", row["worker"], "worker_failed")
            self.assertEqual([r["state"] for r in pool.map(fail, active)], ["blocked", "blocked"])
        self.assertEqual(self.move(tasks.available), ["c", "d"])
        self.assertEqual(self.move(tasks.report)["states"]["running"], 0)

    def test_process_exit_before_commit(self):
        self.init()
        self.add("a")
        # Encerra somente o subprocesso finito criado pela própria fixture.
        script = """
import os, sys
from pathlib import Path
sys.path.append(sys.argv[1])
from workflowlib.storage import session
from workflowlib.tasks import claim
with session('synthetic', base=Path(sys.argv[2])) as db:
    claim(db, 'worker')
    os._exit(23)
"""
        run = subprocess.run([sys.executable, "-I", "-B", "-c", script, str(BASE / "scripts"), str(self.base)],
                             capture_output=True, timeout=10)
        self.assertEqual(run.returncode, 23)
        self.assertEqual(self.move(tasks.events)[-1]["action"], "create")
        self.assertEqual(self.move(tasks.claim, "worker")["attempt"], 1)

    def test_corrupt_store_is_preserved(self):
        path = space_dir(self.space, create=True, base=self.base) / "tasks.db"
        raw = b"SYNTHETIC_BAD_DATABASE" * 100
        path.write_bytes(raw)
        with self.assertRaises(sqlite3.DatabaseError):
            self.init()
        self.assertEqual(path.read_bytes(), raw)

    def test_configuration_limits_and_conflicts(self):
        for capacity, attempts in ((0, 1), (9, 1), (1, 0), (1, 11)):
            with self.subTest(capacity=capacity, attempts=attempts), self.assertRaises(Invalid):
                self.init(capacity, attempts)
        self.init(1, 1)
        self.init(1, 1)
        with self.assertRaisesRegex(Invalid, "settings_conflict"):
            self.init(2, 2)
        self.assertEqual(self.move(tasks.report)["max_attempts"], 1)
        with self.assertRaisesRegex(Invalid, "invalid_arguments"):
            parser().parse_args(["--space", "../out", "--space", "demo", "init"])

    def test_invalid_transitions_leave_state_and_history_intact(self):
        self.init()
        self.add("a")
        self.move(tasks.block, "a", "missing_input")
        self.assertEqual(self.move(tasks.available), [])
        self.move(tasks.unblock, "a")
        self.move(tasks.claim, "one")
        before = self.move(tasks.events)
        for op, args in ((tasks.complete, ("a", 1)), (tasks.review, ("a", "two", 1, ["AC", "BC"])),
                         (tasks.review, ("a", "one", 1, ["AC"])), (tasks.review, ("a", "one", 1, ["AC", "AC"])),
                         (tasks.assign, ("a", "two")), (tasks.block, ("a", "missing_input"))):
            with self.subTest(operation=op.__name__), self.assertRaises(Invalid):
                self.move(op, *args)
        self.assertEqual(before, self.move(tasks.events))
        self.move(tasks.review, "a", "one", 1, ["BC", "AC"])
        self.move(tasks.unsuccessful, "a", 1, "reject")
        self.move(tasks.claim, "two")
        with self.assertRaises(Invalid):
            self.move(tasks.complete, "a", 1)

    def test_private_text_absent_from_operational_outputs(self):
        self.init()
        marker = "SYNTHETIC_PRIVATE_MARKER"
        self.move(tasks.add, "a", marker, 0, ["AC=" + marker])
        for output in (self.move(tasks.listing), self.move(tasks.report), self.move(tasks.events)):
            self.assertNotIn(marker, json.dumps(output))
        for bad in ("../out", "C:elsewhere", ".aws", "nul", "a/b", "a.", " "):
            with self.subTest(bad=bad), self.assertRaises(Invalid):
                space_dir(bad, create=True, base=self.base)

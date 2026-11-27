import json
import subprocess
import sys

from support import BASE, LocalCase
from workflowlib import tasks
from workflowlib.local import Invalid
from workflowlib.simulation import simulate
from workflowlib.storage import session


class BoardTests(LocalCase):
    def add(self, task, priority=5, depends=()):
        self.move(tasks.add, task, "Synthetic", priority, ["AC=Verified"], depends)

    def test_priority_assignment_dependency_and_review(self):
        self.init(capacity=1)
        self.add("z")
        self.add("a", 7)
        self.add("end", 9, ["z"])
        self.move(tasks.assign, "a", "two")
        self.assertEqual(self.move(tasks.available, "one"), ["z"])
        self.assertEqual(self.move(tasks.available, "two"), ["a", "z"])
        self.assertEqual(self.move(tasks.claim, "one")["id"], "z")
        self.assertEqual(self.move(tasks.available, "two"), [])
        self.move(tasks.review, "z", "one", 1, ["AC"])
        self.assertEqual(self.move(tasks.available, "two"), ["a"])
        self.move(tasks.complete, "z", 1)
        self.assertEqual(self.move(tasks.available, "two"), ["end", "a"])

    def test_cycle_and_partial_creation_roll_back(self):
        self.init()
        self.add("a")
        self.add("b", depends=["a"])
        self.add("c", depends=["b"])
        for node in ("a", "c"):
            with self.assertRaisesRegex(Invalid, "dependency_cycle"):
                self.move(tasks.depend, "a", node)
        with self.assertRaises(Invalid):
            self.add("d", depends=["a", "absent"])
        self.assertEqual([t["id"] for t in self.move(tasks.listing)], ["a", "b", "c"])
        self.assertNotIn("d", [e["task"] for e in self.move(tasks.events)])

    def test_attempt_fence_and_exhausted_queue(self):
        self.init()
        self.add("a")
        self.move(tasks.claim, "one")
        self.move(tasks.unsuccessful, "a", 1, "recover")
        self.move(tasks.claim, "one")
        with self.assertRaisesRegex(Invalid, "stale_attempt"):
            self.move(tasks.review, "a", "one", 1, ["AC"])
        self.move(tasks.unsuccessful, "a", 2, "fail", "one", "tests_failed")
        with self.assertRaisesRegex(Invalid, "attempt_limit"):
            self.move(tasks.unblock, "a")
        self.assertEqual(self.move(tasks.available), [])
        self.assertEqual(self.move(tasks.listing)[0]["reason"], "attempt_limit")
        self.assertEqual(self.move(tasks.events)[-1]["reason"], "tests_failed")

    def test_rollback_on_interrupt(self):
        self.init()
        self.add("a")
        with self.assertRaises(KeyboardInterrupt), session(self.space, base=self.base) as db:
            tasks.claim(db, "one")
            raise KeyboardInterrupt()
        self.assertEqual(self.move(tasks.report)["attempts"], 0)
        self.assertEqual(self.move(tasks.available), ["a"])

    def test_simulation_and_refusal_to_replace_existing_space(self):
        result = simulate(self.space, self.base)
        self.assertEqual(result["report"]["states"], dict(pending=0, running=0, blocked=0, review=1, completed=4))
        self.assertEqual(result["report"]["attempts"], 7)
        self.assertEqual((result["negative_control_exit"], result["corrected_control"]), (1, "passed"))
        self.assertEqual((result["handoff"]["to"], result["handoff"]["state"]), ("human-review", "review"))
        self.assertTrue(result["handoff"]["current"])
        self.assertEqual(result["reopened"], "running")
        events = [(e["task"], e["action"]) for e in result["history"]]
        for task in ("calculo", "amostras"):
            self.assertLess(events.index((task, "approve")), events.index(("verificar", "claim")))
        for pair in (("amostras", "recover"), ("amostras", "block"), ("amostras", "unblock"), ("calculo", "fail")):
            self.assertIn(pair, events)
        self.assertNotIn(("entregar", "approve"), events)
        with self.assertRaisesRegex(Invalid, "new_space"):
            simulate(self.space, self.base)

    def test_public_cli_persists_between_processes(self):
        # CLI só escreve na raiz compilada. Nome exclusivo gerado por esta fixture.
        from workflowlib.local import space_dir
        space = "cli-" + self.base.name[-20:]
        def cli(*args):
            run = subprocess.run([sys.executable, "-I", "-B", str(BASE / "scripts/workflow.py"),
                                  "--space", space, *args], cwd=BASE, capture_output=True, timeout=10)
            self.assertEqual(run.stderr, b"")
            return run.returncode, json.loads(run.stdout)
        self.assertEqual(cli("init")[0], 0)
        root = space_dir(space)
        # A pasta foi criada por este teste. SQLite está fechado.
        self.addCleanup(root.rmdir)
        self.addCleanup(lambda: (root / "tasks.db").unlink())
        self.assertEqual(cli("add", "a", "--title", "Synthetic", "--criterion", "AC=OK")[0], 0)
        self.assertEqual(cli("claim", "one")[1]["result"]["attempt"], 1)
        self.assertEqual(cli("complete", "a", "1")[0], 1)
        self.assertEqual(cli("submit", "a", "one", "1", "--passed", "AC")[0], 0)
        self.assertEqual(cli("complete", "a", "1")[1]["result"]["state"], "completed")
        self.assertEqual(cli("report")[1]["result"]["states"]["completed"], 1)


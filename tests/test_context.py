from unittest.mock import patch

from support import LocalCase
from workflowlib import context, tasks
from workflowlib.local import Invalid
from workflowlib.storage import session


class ContextTests(LocalCase):
    def setUp(self):
        super().setUp()
        self.init()
        self.move(tasks.add, "work", "Synthetic", 5, ["AC=Count items"])
        (self.base / "pilot").mkdir()
        self.path = self.base / "pilot/spec.md"
        self.path.write_text("SYNTHETIC_FILE_CONTENT", encoding="ascii")

    def manifest(self, *names):
        with session(self.space, base=self.base) as db:
            return context.manifest(db, "work", names, source=self.base)

    def packet(self, cursor=0):
        with session(self.space, base=self.base) as db:
            return context.handoff(db, "work", "reviewer", cursor, source=self.base)

    def test_change_missing_and_explicit_refresh(self):
        with self.assertRaisesRegex(Invalid, "missing_manifest"):
            self.packet()
        revision = self.manifest("pilot/spec.md")["revision"]
        view = self.packet()
        self.assertTrue(view["current"])
        self.assertNotIn("SYNTHETIC_FILE_CONTENT", str(view))
        self.assertEqual(view["task_data"]["criteria"], {"AC": "Count items"})
        self.path.write_text("SYNTHETIC_CHANGE", encoding="ascii")
        self.assertEqual(self.packet()["files"][0]["status"], "changed")
        self.assertGreater(self.manifest("pilot/spec.md")["revision"], revision)
        self.path.unlink()
        self.assertEqual(self.packet()["files"][0]["status"], "missing")
        self.assertFalse(self.packet()["current"])

    def test_cursor_has_no_gaps_and_is_scoped_to_task(self):
        self.manifest("pilot/spec.md")
        for n in range(15):
            self.move(context.note, "work", "decision" if n == 0 else "progress", f"N{n}", "Synthetic", "Next")
        first = self.packet()
        second = self.packet(first["cursor"])
        self.assertTrue(first["more"])
        self.assertFalse(second["more"])
        updates = first["task_data"]["updates"] + second["task_data"]["updates"]
        self.assertEqual([u["seq"] for u in updates], [e["seq"] for e in self.move(tasks.events)])
        self.assertEqual(updates[2]["detail"], "Next")
        self.assertEqual(self.packet(second["cursor"])["task_data"]["updates"], [])
        self.move(tasks.add, "other", "Synthetic", 5, ["AC=OK"])
        foreign = self.move(tasks.events)[-1]["seq"]
        self.move(context.note, "work", "progress", "N16", "Synthetic", "Done")
        with self.assertRaisesRegex(Invalid, "invalid_cursor"):
            self.packet(foreign)

    def test_invalid_file_does_not_replace_valid_manifest(self):
        saved = self.manifest("pilot/spec.md")
        before = self.move(tasks.events)
        for paths in ((), ("pilot/spec.md", "pilot/spec.md"), ("../outside",), (".env",)):
            with self.subTest(paths=paths), self.assertRaises(Invalid):
                self.manifest(*paths)
        self.assertEqual(before, self.move(tasks.events))
        with patch.object(context, "asset", wraps=context.asset) as reads:
            self.assertEqual(self.packet()["revision"], saved["revision"])
            self.assertEqual([call.args[1] for call in reads.call_args_list], ["pilot/spec.md"])

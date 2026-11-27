"""Manifestos por tarefa, decisões e retomada incremental com cursor local."""

from . import tasks
from .local import BASE, Invalid, bounded_int, identifier, label
from .policy import asset, digest


FILES = frozenset({
    "pilot/spec.md", "pilot/stock.py", "pilot/verify.py", "pilot/delivery.md",
    "pilot/fixtures/valid.json", "pilot/fixtures/invalid.json", "tests/test_pilot.py",
    "docs/governanca.md", "docs/seguranca-local.md", "templates/prompt-compacto.md",
})
BATCH = 12


def event(db, task, kind):
    tasks.get(db, task)
    tasks.record(db, task, kind)
    return db.execute("SELECT last_insert_rowid()").fetchone()[0]


def manifest(db, task, files, *, source=BASE):
    if not 1 <= len(files) <= 8 or len(files) != len(set(files)):
        raise Invalid("invalid_selection")
    seq = event(db, task, "manifest")
    for path in sorted(files):
        value = digest(asset(source, path, FILES))
        db.execute("INSERT INTO context_files VALUES(?,?,?)", (seq, path, value))
    return {"task": task, "revision": seq, "files": len(files)}


def note(db, task, kind, code, summary, detail):
    if kind not in ("decision", "progress"):
        raise Invalid("invalid_note")
    seq = event(db, task, kind)
    db.execute("INSERT INTO context_notes VALUES(?,?,?,?)", (seq, identifier(code), label(summary), label(detail)))
    return {"task": task, "cursor": seq, "kind": kind}


def references(db, task, source):
    latest = db.execute("SELECT max(seq) FROM events WHERE task=? AND action='manifest'", (task,)).fetchone()[0]
    if latest is None:
        raise Invalid("missing_manifest")
    refs = []
    for row in db.execute("SELECT path,sha256 FROM context_files WHERE seq=? ORDER BY path", (latest,)):
        if row["path"] not in FILES:
            raise Invalid("file_not_allowed")
        try:
            current = digest(asset(source, row["path"], FILES))
            status = "current" if current == row["sha256"] else "changed"
        except FileNotFoundError:
            status = "missing"
        except (OSError, ValueError):
            status = "unavailable"
        refs.append({"path": row["path"], "sha256": row["sha256"], "status": status})
    if not 1 <= len(refs) <= 8:
        raise Invalid("invalid_manifest")
    return latest, refs


def handoff(db, task, to, since=0, *, source=BASE):
    identifier(to)
    row = tasks.get(db, task)
    last = db.execute("SELECT max(seq) FROM events WHERE task=?", (task,)).fetchone()[0]
    bounded_int(since, 0, last)
    if since and not db.execute("SELECT 1 FROM events WHERE seq=? AND task=?", (since, task)).fetchone():
        raise Invalid("invalid_cursor")
    revision, refs = references(db, task, source)
    history = [dict(item) for item in db.execute("""SELECT e.seq,e.action,e.state,e.attempt,e.reason,
        n.code,n.summary,n.detail FROM events e LEFT JOIN context_notes n ON n.seq=e.seq
        WHERE e.task=? AND e.seq>? ORDER BY e.seq LIMIT ?""", (task, since, BATCH + 1))]
    more = len(history) > BATCH
    history = [{k: v for k, v in entry.items() if v is not None} for entry in history[:BATCH]]
    dependencies = dict(db.execute("""SELECT p.id,p.state FROM deps d JOIN tasks p ON p.id=d.prerequisite
                                       WHERE d.task=? ORDER BY p.id""", (task,)))
    title = db.execute("SELECT title FROM tasks WHERE id=?", (task,)).fetchone()[0]
    criteria = dict(db.execute("SELECT code,description FROM criteria WHERE task=? ORDER BY code", (task,)))
    return {"schema": 1, "task": task, "to": to, "state": row["state"], "attempt": row["attempt"],
            "assigned": row["assigned"], "worker": row["worker"], "reason": row["reason"],
            "dependencies": dependencies, "revision": revision, "files": refs,
            "current": all(ref["status"] == "current" for ref in refs),
            "task_data": {"title": title, "criteria": criteria, "updates": history},
            "cursor": history[-1]["seq"] if history else since, "more": more}

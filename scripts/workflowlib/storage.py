"""Uma transação SQLite por operação, incluindo a escolha do próximo trabalho."""

from contextlib import contextmanager
import sqlite3
from time import monotonic

from .local import BASE, Invalid, bounded_int, regular, space_dir


SCHEMA = (
    """CREATE TABLE settings (
        id INTEGER PRIMARY KEY CHECK(id=1),
        capacity INTEGER NOT NULL CHECK(capacity BETWEEN 1 AND 8),
        retries INTEGER NOT NULL CHECK(retries BETWEEN 1 AND 10))""",
    """CREATE TABLE tasks (
        id TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL,
        priority INTEGER NOT NULL CHECK(priority BETWEEN 0 AND 9),
        assigned TEXT, worker TEXT, attempt INTEGER NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 10),
        state TEXT NOT NULL DEFAULT 'pending'
            CHECK(state IN ('pending','running','blocked','review','completed')),
        reason TEXT, CHECK(state!='running' OR worker IS NOT NULL))""",
    """CREATE UNIQUE INDEX busy_worker ON tasks(worker) WHERE state='running'""",
    """CREATE TABLE criteria (
        task TEXT NOT NULL REFERENCES tasks(id), code TEXT NOT NULL, description TEXT NOT NULL,
        passed_attempt INTEGER, PRIMARY KEY(task,code))""",
    """CREATE TABLE deps (
        task TEXT NOT NULL REFERENCES tasks(id), prerequisite TEXT NOT NULL REFERENCES tasks(id),
        PRIMARY KEY(task,prerequisite), CHECK(task!=prerequisite))""",
    """CREATE TABLE events (
        seq INTEGER PRIMARY KEY, at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        task TEXT NOT NULL REFERENCES tasks(id), action TEXT NOT NULL, state TEXT NOT NULL,
        attempt INTEGER NOT NULL, worker TEXT, reason TEXT)""",
)

GATE_SCHEMA = (
    """CREATE TABLE task_gates (
        task TEXT PRIMARY KEY NOT NULL REFERENCES tasks(id), profile TEXT NOT NULL CHECK(profile='pilot'))""",
    """CREATE TABLE gate_runs (
        id TEXT PRIMARY KEY NOT NULL, task TEXT REFERENCES tasks(id), attempt INTEGER, profile TEXT NOT NULL,
        evidence TEXT NOT NULL, checksum TEXT NOT NULL)""",
)

CONTEXT_SCHEMA = (
    """CREATE TABLE context_files (
        seq INTEGER NOT NULL REFERENCES events(seq), path TEXT NOT NULL, sha256 TEXT NOT NULL,
        PRIMARY KEY(seq,path))""",
    """CREATE TABLE context_notes (
        seq INTEGER PRIMARY KEY REFERENCES events(seq), code TEXT NOT NULL, summary TEXT NOT NULL, detail TEXT NOT NULL)""",
    "CREATE INDEX task_history ON events(task,seq)",
)

VERSIONS = (SCHEMA, GATE_SCHEMA, CONTEXT_SCHEMA)


@contextmanager
def session(space, *, create=False, write=True, base=BASE):
    location = space_dir(space, create=create, base=base)
    path = location / "tasks.db"
    regular(path, missing_ok=create)
    for suffix in ("-journal", "-wal", "-shm"):
        regular(location / ("tasks.db" + suffix), missing_ok=True)
    uri = path.as_uri() + ("?mode=rwc" if create else "?mode=rw")
    db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=4)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA temp_store=MEMORY")
        deadline = monotonic() + 5
        db.set_progress_handler(lambda: int(monotonic() > deadline), 10000)
        initial = db.execute("PRAGMA user_version").fetchone()[0]
        db.execute("BEGIN IMMEDIATE" if write or initial < len(VERSIONS) else "BEGIN")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            if not create or db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
                raise Invalid("invalid_store_version")
        elif not 1 <= version <= len(VERSIONS):
            raise Invalid("invalid_store_version")
        else:
            validate(db, version)
        for index in range(version, len(VERSIONS)):
            for statement in VERSIONS[index]:
                db.execute(statement)
            db.execute(f"PRAGMA user_version={index + 1}")
        yield db
        db.commit()
    finally:
        # close() descarta uma transação incompleta, inclusive em KeyboardInterrupt.
        db.close()


def settings(db):
    row = db.execute("SELECT capacity, retries FROM settings WHERE id=1").fetchone()
    if row is None:
        raise Invalid("invalid_settings")
    return bounded_int(row[0], 1, 8), bounded_int(row[1], 1, 10)


def validate(db, version):
    schema = {r[0] for r in db.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL")}
    if schema != {sql for group in VERSIONS[:version] for sql in group}:
        raise Invalid("invalid_store_schema")
    capacity, attempts = settings(db)
    if db.execute("PRAGMA foreign_key_check").fetchone() or db.execute("PRAGMA quick_check(1)").fetchone()[0] != "ok":
        raise Invalid("invalid_store")
    running = db.execute("SELECT count(*) FROM tasks WHERE state='running'").fetchone()[0]
    inconsistent = db.execute("""SELECT 1 FROM tasks t LEFT JOIN events e ON e.seq=(
            SELECT max(seq) FROM events WHERE task=t.id)
        WHERE e.seq IS NULL OR e.state!=t.state OR e.attempt!=t.attempt OR e.worker IS NOT t.worker
          OR t.attempt>? OR NOT EXISTS(SELECT 1 FROM criteria WHERE task=t.id)
          OR (t.state IN ('review','completed') AND EXISTS(
              SELECT 1 FROM criteria WHERE task=t.id AND passed_attempt IS NOT t.attempt))
          OR (t.state IN ('running','review','completed') AND EXISTS(
              SELECT 1 FROM deps JOIN tasks p ON p.id=deps.prerequisite WHERE deps.task=t.id AND p.state!='completed'))
        LIMIT 1""", (attempts,)).fetchone()
    if running > capacity or inconsistent:
        raise Invalid("inconsistent_state")


def initialize(db, capacity, attempts):
    requested = bounded_int(capacity, 1, 8), bounded_int(attempts, 1, 10)
    if db.execute("SELECT 1 FROM settings").fetchone():
        if settings(db) != requested:
            raise Invalid("settings_conflict")
    else:
        db.execute("INSERT INTO settings VALUES(1,?,?)", requested)
    return {"concurrency": capacity, "max_attempts": attempts}

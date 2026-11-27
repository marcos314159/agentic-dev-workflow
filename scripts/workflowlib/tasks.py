"""Transições do quadro local. O chamador mantém uma transação por comando."""

from .local import Invalid, bounded_int, identifier, label
from .gates import require_gate
from .storage import settings


STATES = ("pending", "running", "blocked", "review", "completed")
PUBLIC = "id, priority, assigned, worker, attempt, state, reason"


def get(db, task):
    row = db.execute(f"SELECT {PUBLIC} FROM tasks WHERE id=?", (identifier(task),)).fetchone()
    if row is None:
        raise Invalid("unknown_task")
    return dict(row)


def column(db, sql, args=()):
    return [row[0] for row in db.execute(sql, args)]


def criteria(db, task):
    return column(db, "SELECT code FROM criteria WHERE task=? ORDER BY code", (task,))


def record(db, task, action, reason=None):
    db.execute("""INSERT INTO events(task,action,state,attempt,worker,reason)
                  SELECT id,?,state,attempt,worker,? FROM tasks WHERE id=?""", (action, reason, task))
    return get(db, task)


def require(row, state, attempt=None, worker=None):
    if row["state"] != state:
        raise Invalid("invalid_transition")
    if attempt is not None and bounded_int(attempt, 1, 10) != row["attempt"]:
        raise Invalid("stale_attempt")
    if worker is not None and identifier(worker) != row["worker"]:
        raise Invalid("wrong_worker")


def depend(db, task, prerequisite):
    require(get(db, task), "pending")
    get(db, prerequisite)
    ancestors = db.execute("""WITH RECURSIVE ancestors(id) AS (
        SELECT ? UNION SELECT d.prerequisite FROM deps d JOIN ancestors a ON d.task=a.id
        ) SELECT 1 FROM ancestors WHERE id=?""", (prerequisite, task)).fetchone()
    if ancestors:
        raise Invalid("dependency_cycle")
    db.execute("INSERT INTO deps VALUES(?,?)", (task, prerequisite))
    return record(db, task, "depend")


def add(db, task, title, priority, criterion, depends=(), assigned=None, gate=None):
    identifier(task)
    if assigned is not None:
        identifier(assigned)
    if not 1 <= len(criterion) <= 32:
        raise Invalid("invalid_criteria")
    db.execute("INSERT INTO tasks(id,title,priority,assigned) VALUES(?,?,?,?)",
               (task, label(title), bounded_int(priority, 0, 9), assigned))
    record(db, task, "create")
    for definition in criterion:
        code, sep, description = definition.partition("=")
        if not sep:
            raise Invalid("invalid_criteria")
        db.execute("INSERT INTO criteria(task,code,description) VALUES(?,?,?)",
                   (task, identifier(code), label(description)))
    for parent in depends:
        depend(db, task, parent)
    if gate is not None:
        if gate != "pilot":
            raise Invalid("invalid_gate_profile")
        db.execute("INSERT INTO task_gates VALUES(?,?)", (task, gate))
    return get(db, task)


def assign(db, task, worker):
    require(get(db, task), "pending")
    db.execute("UPDATE tasks SET assigned=? WHERE id=?", (identifier(worker), task))
    return record(db, task, "assign")


def available(db, worker=None):
    capacity, limit = settings(db)
    running = column(db, "SELECT worker FROM tasks WHERE state='running'")
    if worker is not None:
        identifier(worker)
    if len(running) >= capacity or worker in running:
        return []
    return column(db, """SELECT t.id FROM tasks t
        WHERE state='pending' AND attempt < ?
          AND (? IS NULL OR assigned IS NULL OR assigned=?)
          AND NOT EXISTS (SELECT 1 FROM tasks b WHERE b.state='running' AND b.worker=t.assigned)
          AND NOT EXISTS (SELECT 1 FROM deps d JOIN tasks p ON p.id=d.prerequisite
                          WHERE d.task=t.id AND p.state!='completed')
        ORDER BY priority DESC, t.id""", (limit, worker, worker))


def claim(db, worker):
    identifier(worker)
    ready = available(db, worker)
    if not ready:
        raise Invalid("no_work_available")
    task = ready[0]
    db.execute("""UPDATE tasks SET state='running', worker=?, attempt=attempt+1, reason=NULL
                  WHERE id=?""", (worker, task))
    return record(db, task, "claim")


def review(db, task, worker, attempt, passed):
    require(get(db, task), "running", attempt, worker)
    expected = criteria(db, task)
    if not expected or sorted(passed) != expected:
        raise Invalid("criteria_missing_or_invalid")
    db.execute("UPDATE criteria SET passed_attempt=? WHERE task=?", (attempt, task))
    db.execute("UPDATE tasks SET state='review' WHERE id=?", (task,))
    return record(db, task, "submit")


def complete(db, task, attempt):
    require(get(db, task), "review", attempt)
    rows = column(db, "SELECT passed_attempt FROM criteria WHERE task=?", (task,))
    if not rows or any(value != attempt for value in rows):
        raise Invalid("criteria_missing_or_invalid")
    require_gate(db, task, attempt)
    db.execute("UPDATE tasks SET state='completed' WHERE id=?", (task,))
    return record(db, task, "approve")


def unsuccessful(db, task, attempt, action, worker=None, reason=None):
    if action == "fail" and reason not in ("tests_failed", "worker_failed", "invalid_output"):
        raise Invalid("invalid_reason")
    if action not in ("fail", "recover", "reject"):
        raise Invalid("invalid_transition")
    require(get(db, task), "review" if action == "reject" else "running", attempt, worker)
    reason = {"recover": "interrupted", "reject": "changes_requested"}.get(action, reason)
    exhausted = attempt >= settings(db)[1]
    state = "blocked" if exhausted else "pending"
    db.execute("UPDATE tasks SET state=?, reason=? WHERE id=?",
               (state, "attempt_limit" if exhausted else reason, task))
    return record(db, task, action, reason)


def block(db, task, reason):
    require(get(db, task), "pending")
    if reason not in ("missing_input", "human_required"):
        raise Invalid("invalid_reason")
    db.execute("UPDATE tasks SET state='blocked', reason=? WHERE id=?", (reason, task))
    return record(db, task, "block", reason)


def unblock(db, task):
    row = get(db, task)
    require(row, "blocked")
    if row["attempt"] >= settings(db)[1]:
        raise Invalid("attempt_limit")
    db.execute("UPDATE tasks SET state='pending',reason=NULL WHERE id=?", (task,))
    return record(db, task, "unblock")


def listing(db):
    result = []
    for row in db.execute(f"SELECT {PUBLIC} FROM tasks ORDER BY priority DESC, id"):
        task = dict(row)
        task["criteria"] = criteria(db, task["id"])
        gate = db.execute("SELECT profile FROM task_gates WHERE task=?", (task["id"],)).fetchone()
        task["gate"] = gate[0] if gate else None
        task["depends"] = column(db, "SELECT prerequisite FROM deps WHERE task=? ORDER BY prerequisite",
                                 (task["id"],))
        result.append(task)
    return result


def report(db):
    counts = dict.fromkeys(STATES, 0)
    counts.update(db.execute("SELECT state,count(*) FROM tasks GROUP BY state"))
    capacity, limit = settings(db)
    return {"states": counts, "ready": available(db), "concurrency": capacity, "max_attempts": limit,
            "attempts": db.execute("SELECT coalesce(sum(attempt),0) FROM tasks").fetchone()[0],
            "events": db.execute("SELECT count(*) FROM events").fetchone()[0]}


def events(db):
    return [dict(row) for row in db.execute("SELECT * FROM events ORDER BY seq")]

"""Verificações autorizadas, proveniência e decisão recalculada ao consultar."""

import json
import os
import re
import subprocess
import sys
import time
from uuid import uuid4

from .adapters import analyze
from .local import BASE, Invalid
from .policy import CORE, FIXTURES, POLICIES, asset, digest, json_data, policies, profile
from .storage import session


TTL = 3600
PROFILES = {key: f"templates/gates/{key}.json" for key in ("pilot", "fixtures")}
SAMPLES = {name: f"tests/fixtures/gates/{name}.{'xml' if name == 'junit' else 'json'}" for name in FIXTURES}
APPROVED_CODE = {
    "pilot/stock.py": "47cadf37d9fc1cd55f899638090e2507cdc6145383520de10deda399873e490a",
    "pilot/verify.py": "d66075787a3b7487edeed54b71c92aaba6696625bd608e2c636aa9b696c529b2",
    "tests/test_pilot.py": "d07bfc7f6f7fb13ac81994da10b841256b00edfb9793b2e1ed5d1ebae4a6727c",
}
PILOT_FILES = ("pilot/stock.py", "pilot/verify.py", "pilot/fixtures/valid.json", "pilot/fixtures/invalid.json")
INPUTS = {"policy": tuple(POLICIES), "pilot": PILOT_FILES, "unit": PILOT_FILES + ("tests/test_pilot.py",)}
INPUTS.update({name: (file,) for name, file in SAMPLES.items()})
# A evidência depende também das rotinas de leitura e armazenamento importadas.
GATE_CODE = (
    "scripts/foundation.py",
    "scripts/workflowlib/__init__.py",
    "scripts/workflowlib/adapters.py",
    "scripts/workflowlib/gates.py",
    "scripts/workflowlib/local.py",
    "scripts/workflowlib/policy.py",
    "scripts/workflowlib/storage.py",
)
ALLOWED = set(PROFILES.values()).union(GATE_CODE, *INPUTS.values())
STATUSES = {"passed", "failed", "blocked", "missing", "invalid", "timeout", "stale"}
LEVELS = {"none", "low", "medium", "high", "critical"}


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def config(base, name):
    if name not in PROFILES:
        raise Invalid("invalid_profile")
    obj = profile(asset(base, PROFILES[name], ALLOWED))
    if name == "pilot" and set(obj["required"] + obj["optional"]) != CORE:
        raise Invalid("synthetic_check_in_live_profile")
    return obj


def snapshot(base, name, check):
    hashes = {"runtime": [sys.implementation.name, *sys.version_info[:3], sys.platform]}
    for path in (*GATE_CODE, PROFILES[name], *INPUTS[check]):
        try:
            data = asset(base, path, ALLOWED)
            hashes[path] = digest(data)
            if path in APPROVED_CODE and digest(data.replace(b"\r\n", b"\n")) != APPROVED_CODE[path]:
                return "unreviewed", None
        except FileNotFoundError:
            return "missing", None
        except (OSError, ValueError):
            return "invalid", None
    return "ok", digest(pack(hashes).encode())


def invoke(base, check, payload=None):
    script, args = {"pilot": ("pilot/verify.py", ()), "unit": ("tests/test_pilot.py", ()),
                    "candidate": ("pilot/verify.py", ("--candidate",))}[check]
    env = {"SystemRoot": os.environ["SystemRoot"]} if os.name == "nt" else {}
    return subprocess.run([sys.executable, "-I", "-S", "-B", str(base / script), *args], cwd=base, env=env,
                          input=payload, capture_output=True, timeout=15, check=False)


def native(base, check):
    run = invoke(base, check)
    proof = digest(run.stdout + b"\0" + run.stderr)
    if check == "pilot":
        result = json_data(run.stdout)
        if (type(result) is not dict or set(result) != {"AC-01", "AC-02", "AC-03"}
                or any(type(v) is not bool for v in result.values())):
            raise Invalid("invalid_result")
        ok = run.returncode == 0 and not run.stderr and all(result.values())
        count = len(result)
    else:
        summary = re.search(rb"(?m)^Ran ([0-9]+) tests? in ", run.stderr)
        count = int(summary[1]) if summary else 0
        ok = run.returncode == 0 and count >= 4 and run.stderr.rstrip().endswith(b"\nOK")
    return ("passed" if ok else "failed", "none" if ok else "high", count, run.returncode, proof)


def measure(base, name, check, policy_ok):
    started = time.monotonic()
    signal, inputs = snapshot(base, name, check)
    state, level, count, code, proof = "blocked", "high", 0, None, None
    try:
        if signal in ("missing", "invalid"):
            state = signal
        elif signal == "ok" and (policy_ok or check == "policy"):
            if check == "policy":
                policies(base)
                state, level, count, proof = "passed", "none", len(POLICIES), inputs
            elif check in FIXTURES:
                data = asset(base, SAMPLES[check], ALLOWED)
                level, count = analyze(check, data)
                state, proof = ("passed" if level == "none" else "failed"), digest(data)
            else:
                state, level, count, code, proof = native(base, check)
    except subprocess.TimeoutExpired:
        state = "timeout"
    except (OSError, ValueError):
        state = "invalid"
    if check == "policy" and state != "passed":
        level = "critical"
    return {"status": state, "severity": level, "count": count, "exit_code": code,
            "input_sha256": inputs, "output_sha256": proof,
            "duration_ms": int((time.monotonic() - started) * 1000)}


def binding(db, task, attempt, name):
    if task is None and attempt is None:
        return
    row = db.execute("""SELECT t.state,t.attempt,g.profile FROM tasks t
                        JOIN task_gates g ON g.task=t.id WHERE t.id=?""", (task,)).fetchone()
    if row is None or tuple(row) != ("review", attempt, name):
        raise Invalid("invalid_gate_binding")


def execute(space, name="pilot", task=None, attempt=None, *, base=BASE, source=BASE):
    selected = config(source, name)
    with session(space, write=False, base=base) as db:
        binding(db, task, attempt, name)
    checks = {}
    for check in dict.fromkeys(["policy", *selected["required"], *selected["optional"]]):
        policy_ok = "policy" in checks and checks["policy"]["status"] == "passed"
        checks[check] = measure(source, name, check, policy_ok)
    run = "run-" + uuid4().hex
    evidence = pack({"schema": 1, "id": run, "task": task, "attempt": attempt, "profile": name,
                     "created": int(time.time()), "checks": checks})
    with session(space, base=base) as db:
        binding(db, task, attempt, name)
        db.execute("INSERT INTO gate_runs VALUES(?,?,?,?,?,?)",
                   (run, task, attempt, name, evidence, digest(evidence.encode())))
        return report(db, run, source=source)


def valid_row(check, row):
    if type(row) is not dict or set(row) != {
            "status", "severity", "count", "exit_code", "input_sha256", "output_sha256", "duration_ms"}:
        return False
    if type(row["status"]) is not str or row["status"] not in STATUSES:
        return False
    if type(row["severity"]) is not str or row["severity"] not in LEVELS:
        return False
    for field in ("input_sha256", "output_sha256"):
        value = row[field]
        if value is not None and (type(value) is not str or not re.fullmatch("[0-9a-f]{64}", value)):
            return False
    if row["exit_code"] is not None and type(row["exit_code"]) is not int:
        return False
    if not all(type(row[k]) is int and row[k] >= 0 for k in ("count", "duration_ms")):
        return False
    if row["status"] == "passed":
        if row["severity"] != "none" or not row["input_sha256"] or not row["output_sha256"]:
            return False
        count = row["count"]
        if check in ("pilot", "unit"):
            return row["exit_code"] == 0 and (count == 3 if check == "pilot" else count >= 4)
        if row["exit_code"] is not None:
            return False
        if check == "policy":
            return count == len(POLICIES)
        return count == 0 if check in ("semgrep", "eslint") else count > 0
    return row["severity"] != "none"


def report(db, run, *, source=BASE, now=None):
    stored = db.execute("SELECT * FROM gate_runs WHERE id=?", (run,)).fetchone()
    if stored is None:
        raise Invalid("missing_evidence")
    if type(stored["evidence"]) is not str or len(stored["evidence"]) > 32768:
        raise Invalid("invalid_evidence")
    raw = stored["evidence"].encode()
    if digest(raw) != stored["checksum"]:
        raise Invalid("invalid_evidence")
    obj = json_data(raw)
    if (type(obj) is not dict or set(obj) != {"schema", "id", "task", "attempt", "profile", "created", "checks"}
            or type(obj["checks"]) is not dict or type(obj["created"]) is not int
            or (obj["attempt"] is not None and type(obj["attempt"]) is not int)
            or type(obj.get("schema")) is not int or obj["schema"] != 1
            or any(obj.get(key) != stored[key] for key in ("id", "profile", "task", "attempt"))):
        raise Invalid("invalid_evidence")
    name = stored["profile"]
    selected = config(source, name)
    checks = []
    age = (int(time.time()) if now is None else now) - obj["created"]
    for check in selected["required"] + selected["optional"]:
        row = obj["checks"].get(check)
        if not valid_row(check, row):
            row = {"status": "missing" if row is None else "invalid", "severity": "high"}
        else:
            row = row.copy()
            _, current = snapshot(source, name, check)
            if not 0 <= age <= TTL or current != row["input_sha256"]:
                row.update(status="stale", severity="high")
        checks.append(dict(row, id=check, required=check in selected["required"],
                           source="synthetic" if check in FIXTURES else "local"))
    approved = all(c["status"] == "passed" for c in checks if c["required"])
    return {"schema": 1, "id": run, "task": stored["task"], "attempt": stored["attempt"], "profile": name,
            "created": obj["created"], "ttl_seconds": TTL, "approved": approved, "checks": checks}


def require_gate(db, task, attempt):
    policy = db.execute("SELECT profile FROM task_gates WHERE task=?", (task,)).fetchone()
    if policy is None:
        return
    row = db.execute("""SELECT id FROM gate_runs WHERE task=? AND attempt=? AND profile=?
                        ORDER BY rowid DESC LIMIT 1""", (task, attempt, policy[0])).fetchone()
    if row is None or not report(db, row[0])["approved"]:
        raise Invalid("gate_not_approved")


def markdown(result):
    lines = [f"# Gate {result['id']}", "", f"Perfil **{result['profile']}**. "
             + ("Aprovado." if result["approved"] else "Bloqueado."),
             f"Execução em tempo Unix {result['created']}. Validade de {result['ttl_seconds']} s.", "",
             "| Check | Obrigatório | Origem | Estado | Severidade | Observações |",
             "| --- | --- | --- | --- | --- | ---: |"]
    for item in result["checks"]:
        required = "sim" if item["required"] else "não"
        lines.append(f"| {item['id']} | {required} | {item['source']} | {item['status']} | "
                     f"{item['severity']} | {item.get('count', 0)} |")
    return "\n".join(lines)

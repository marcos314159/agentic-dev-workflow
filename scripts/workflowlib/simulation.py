"""Cenário finito. Cada movimento usa uma conexão nova, como uma retomada pela CLI."""

from . import context, gates, tasks
from .local import BASE, Invalid
from .policy import asset, json_data, policies
from .storage import initialize, session


def simulate(space, base=BASE):
    policies()
    if gates.snapshot(BASE, "pilot", "pilot")[0] != "ok":
        raise Invalid("pilot_not_reviewed")
    with session(space, create=True, base=base) as db:
        if db.execute("SELECT 1 FROM settings").fetchone():
            raise Invalid("simulation_requires_new_space")
        initialize(db, 2, 2)
        tasks.add(db, "contrato", "Registrar requisitos", 9, ["PLAN=Contrato revisado"])
        tasks.add(db, "calculo", "Calcular pedido", 8, ["AC-01=Quantidade correta", "AC-03=Limites"], ["contrato"])
        tasks.add(db, "amostras", "Preparar amostras", 7, ["AC-02=Lote invalido"], ["contrato"])
        tasks.add(db, "verificar", "Conferir resultado", 5, ["AC-01=Calculo", "AC-02=Erro", "AC-03=Limites"],
                  ["calculo", "amostras"], gate="pilot")
        tasks.add(db, "entregar", "Preparar o PR local", 5, ["PR=Handoff preparado"], ["verificar"])

    def move(operation, *args):
        with session(space, base=base) as db:
            return operation(db, *args)

    move(tasks.claim, "planner")
    move(context.manifest, "contrato", ["pilot/spec.md"])
    move(context.note, "contrato", "decision", "D1", "Usar lote sintetico", "Entrada limitada pelo contrato")
    move(tasks.review, "contrato", "planner", 1, ["PLAN"])
    move(tasks.complete, "contrato", 1)
    move(tasks.claim, "worker-a")
    move(tasks.claim, "worker-b")
    candidate = "pilot/fixtures/candidate.json"
    run = gates.invoke(BASE, "candidate", asset(BASE, candidate, {candidate}))
    if run.returncode != 1 or run.stderr or json_data(run.stdout) != {"AC-01": False}:
        raise Invalid("negative_control_not_detected")
    move(tasks.unsuccessful, "calculo", 1, "fail", "worker-a", "tests_failed")
    interrupted = move(tasks.get, "amostras")
    move(tasks.unsuccessful, "amostras", 1, "recover")
    move(tasks.block, "amostras", "missing_input")
    move(tasks.claim, "worker-a")
    corrected = gates.measure(BASE, "pilot", "pilot", True)
    if corrected["status"] != "passed":
        raise Invalid("corrected_candidate_failed")
    move(tasks.review, "calculo", "worker-a", 2, ["AC-01", "AC-03"])
    move(tasks.complete, "calculo", 2)
    move(tasks.unblock, "amostras")
    move(tasks.claim, "worker-b")
    move(tasks.review, "amostras", "worker-b", 2, ["AC-02"])
    move(tasks.complete, "amostras", 2)

    move(tasks.claim, "reviewer")
    move(tasks.review, "verificar", "reviewer", 1, ["AC-01", "AC-02", "AC-03"])
    gate = gates.execute(space, "pilot", "verificar", 1, base=base)
    move(tasks.complete, "verificar", 1)
    move(tasks.claim, "editor")
    move(context.manifest, "entregar", ["pilot/spec.md", "pilot/delivery.md"])
    move(context.note, "entregar", "progress", "P1", "Verificacao concluida", "Revisar o rascunho local")
    move(tasks.review, "entregar", "editor", 1, ["PR"])
    return {"report": move(tasks.report), "history": move(tasks.events), "gate": gate["id"],
            "negative_control_exit": run.returncode, "corrected_control": corrected["status"],
            "reopened": interrupted["state"], "handoff": move(context.handoff, "entregar", "human-review")}

"""Quadro local da Foundation. Cada comando emite JSON e termina."""

import argparse
import json
from pathlib import Path
import sqlite3
from subprocess import TimeoutExpired
import sys

# Python -I exclui a pasta do script. Importar apenas os módulos locais do kit.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from foundation import UniqueOption
from workflowlib import context, gates, tasks
from workflowlib.local import Invalid
from workflowlib.policy import policies
from workflowlib.simulation import simulate
from workflowlib.storage import initialize, session


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, allow_abbrev=False, **kwargs)

    def error(self, message):
        raise Invalid("invalid_arguments")


def parser():
    root = Parser(description=__doc__)
    root.add_argument("--space", action=UniqueOption, help="nome local em .foundation-local/ (padrão: default)")
    commands = root.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="criar quadro ou conferir limites existentes")
    init.add_argument("--concurrency", type=int, action=UniqueOption)
    init.add_argument("--attempts", type=int, action=UniqueOption)
    add = commands.add_parser("add", help="registrar tarefa e critérios ID=texto")
    add.add_argument("task")
    add.add_argument("--title", required=True, action=UniqueOption)
    add.add_argument("--criterion", action="append", required=True)
    add.add_argument("--priority", type=int, action=UniqueOption)
    add.add_argument("--depends", action="append", default=[])
    add.add_argument("--assigned", action=UniqueOption)
    add.add_argument("--gate", choices=("pilot",), action=UniqueOption, help="exigir evidência local na conclusão")
    gate = commands.add_parser("gate", help="executar o perfil fechado de verificações")
    gate.add_argument("--profile", choices=("pilot", "fixtures"), action=UniqueOption)
    gate.add_argument("--task", action=UniqueOption)
    gate.add_argument("--attempt", type=int, action=UniqueOption)
    view = commands.add_parser("gate-report", help="reavaliar uma execução armazenada")
    view.add_argument("run")
    for output in (gate, view):
        output.add_argument("--format", choices=("json", "markdown"), action=UniqueOption)
    manifest = commands.add_parser("manifest", help="registrar seleção explícita de arquivos")
    manifest.add_argument("task")
    manifest.add_argument("--file", dest="files", action="append", required=True)
    for kind in ("decision", "progress"):
        note = commands.add_parser(kind)
        note.add_argument("task")
        note.add_argument("code")
        note.add_argument("--summary", required=True, action=UniqueOption)
        note.add_argument("--detail", required=True, action=UniqueOption, help="motivo da decisão ou próximo passo")
    handoff = commands.add_parser("handoff", help="emitir JSON local para retomada")
    handoff.add_argument("task")
    handoff.add_argument("--to", required=True, action=UniqueOption)
    handoff.add_argument("--since", type=int, action=UniqueOption)
    for name in ("list", "report", "events", "simulate", "policy"):
        commands.add_parser(name)
    commands.add_parser("ready").add_argument("--worker", action=UniqueOption)
    commands.add_parser("claim").add_argument("worker")
    for name in ("assign", "depend", "block", "unblock", "submit", "complete", "fail", "recover", "reject"):
        command = commands.add_parser(name)
        command.add_argument("task")
        if name in ("assign", "submit", "fail"):
            command.add_argument("worker")
        if name in ("submit", "complete", "fail", "recover", "reject"):
            command.add_argument("attempt", type=int)
        if name == "depend":
            command.add_argument("prerequisite")
        if name == "submit":
            command.add_argument("--passed", action="append", required=True)
        if name in ("block", "fail"):
            command.add_argument("reason")
    return root


OPERATIONS = {
    "add": tasks.add, "list": tasks.listing, "report": tasks.report, "events": tasks.events,
    "assign": tasks.assign, "depend": tasks.depend, "block": tasks.block, "unblock": tasks.unblock,
    "submit": tasks.review, "complete": tasks.complete, "ready": tasks.available, "claim": tasks.claim,
    "manifest": context.manifest, "handoff": context.handoff,
}


def run(args):
    options = vars(args).copy()
    command, space = options.pop("command"), options.pop("space")
    space = "default" if space is None else space
    if command == "add" and options["priority"] is None:
        options["priority"] = 5
    if command == "handoff" and options["since"] is None:
        options["since"] = 0
    if command in ("policy", "complete"):
        checked = policies()
        if command == "policy":
            return checked
    if command == "simulate":
        return simulate(space)
    if command == "gate":
        return gates.execute(space, args.profile or "pilot", args.task, args.attempt)
    if command == "gate-report":
        with session(space, write=False) as db:
            return gates.report(db, args.run)
    with session(space, create=command == "init", write=command not in ("list", "report", "events", "ready", "handoff")) as db:
        if command == "init":
            return initialize(db, 1 if args.concurrency is None else args.concurrency,
                              3 if args.attempts is None else args.attempts)
        if command in ("fail", "recover", "reject"):
            return tasks.unsuccessful(db, action=command, **options)
        if command in ("decision", "progress"):
            return context.note(db, kind=command, **options)
        return OPERATIONS[command](db, **options)


def main(argv=None):
    try:
        args = parser().parse_args(argv)
        result = run(args)
    except Invalid as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2 if str(exc) == "invalid_arguments" else 1
    except (ValueError, OSError, sqlite3.Error, RecursionError, TimeoutExpired):
        print('{"ok":false,"error":"invalid_input_or_store"}')
        return 1
    ok = True
    if args.command in ("gate", "gate-report"):
        ok = result["approved"]
    if args.command == "handoff":
        ok = result["current"]
    if getattr(args, "format", "json") == "markdown":
        print(gates.markdown(result))
    else:
        print(json.dumps({"ok": ok, "result": result}, ensure_ascii=True))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

"""Verificações locais da distribuição Foundation. Requer Python 3.9+."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys


BASE = Path(__file__).absolute().parent.parent
SKILLS = (
    "planejamento", "implementacao", "verificacao",
    "revisao-codigo", "revisao-seguranca", "simplificacao", "seguranca-dependencias",
)
REQUIRED = (
    ".gitignore", ".gitattributes", "README.md", "AGENTS.md", "PROGRESS.md",
    "docs/decisoes.md", "docs/governanca.md", "docs/entrega.md",
    "templates/AGENTS.md", "templates/especificacao.md", "templates/issue.md",
    "templates/aceitacao.md", "templates/pull-request.md", "templates/revisao.md",
    "templates/verificacao.md", "templates/workflows/ci.yml",
    "templates/workflows/entrega.yml", "scripts/foundation.py", "tests/test_foundation.py",
    "pilot/spec.md", "pilot/delivery.md", "pilot/stock.py", "pilot/verify.py",
    "pilot/fixtures/valid.json", "pilot/fixtures/invalid.json", "tests/test_pilot.py",
    "scripts/workflow.py", "scripts/workflowlib/__init__.py", "scripts/workflowlib/local.py",
    "scripts/workflowlib/storage.py", "scripts/workflowlib/tasks.py", "scripts/workflowlib/simulation.py",
    "tests/support.py", "tests/test_tasks.py",
    "tests/test_robustness.py",
    "scripts/workflowlib/policy.py", "tests/test_security.py", "docs/seguranca-local.md",
    "docs/ci.md", "tests/test_workflows.py", "templates/workflows/analysis.yml",
    "templates/workflows/python.yml", "templates/workflows/javascript.yml",
    "templates/workflows/static.yml", "templates/workflows/dotnet.yml",
    "scripts/workflowlib/gates.py", "scripts/workflowlib/adapters.py", "templates/gates/pilot.json",
    "templates/gates/fixtures.json", "tests/fixtures/gates/semgrep.json", "tests/fixtures/gates/eslint.json",
    "tests/fixtures/gates/sonarqube.json", "tests/fixtures/gates/junit.xml", "tests/test_gates.py",
    "docs/gates.md",
    "scripts/workflowlib/context.py", "tests/test_context.py", "docs/contexto.md", "templates/prompt-compacto.md",
    "pilot/fixtures/candidate.json", "docs/quickstart.md", "docs/validacao-v04.md",
    "scripts/mutations.py", "scripts/adopt.py", "tests/test_adoption.py",
    "scripts/workflowlib/routing.py", "tests/test_routing.py", "docs/integracoes.md", "docs/auditoria-v04.md",
) + tuple(f"skills/{name}/SKILL.md" for name in SKILLS)


def metadata(path):
    """Inspeciona um único componente sem seguir links ou reparse points."""
    info = path.lstat()
    attributes = getattr(info, "st_file_attributes", 0)
    if stat.S_ISLNK(info.st_mode) or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("link")
    return info


def directory(path):
    if not stat.S_ISDIR(metadata(path).st_mode):
        raise ValueError("directory")
    return path


def target(raw, base=None):
    root = directory(BASE if base is None else base)
    if raw == ".":
        return root
    # Uma gramática portátil também exclui UNC, ADS e normalizações Win32.
    for part in re.split(r"[/\\]", raw):
        if (
            not re.fullmatch(r"[A-Za-z0-9_.-]+", part)
            or part.endswith(".")
            or re.fullmatch(r"(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(\..*)?", part, re.I)
            or part.lower() == ".git"
            or sensitive_name(part)
        ):
            raise ValueError("target")
        root = directory(root / part)
    return root


def environment():
    return {
        "ambiente.python_3_9": sys.version_info >= (3, 9),
        "ambiente.git": shutil.which("git") is not None,
        "ambiente.powershell": bool(shutil.which("pwsh") or shutil.which("powershell")),
    }


def structure(root):
    results = {}
    for relative in REQUIRED:
        path = root
        parts = Path(relative).parts
        try:
            for part in parts[:-1]:
                path = directory(path / part)
            info = metadata(path / parts[-1])
            ok = stat.S_ISREG(info.st_mode) and info.st_size > 0
        except (OSError, ValueError):
            ok = False
        results[f"estrutura.{relative}"] = ok
    return results


def sensitive_name(name):
    name = name.lower()
    return (
        name in {".env", ".aws", ".ssh"}
        or name.startswith(".env.")
        or name.endswith((".pem", ".key", ".pfx", ".p12"))
    )


def workflows_inactive(root):
    try:
        github = directory(root / ".github")
        folder = directory(github / "workflows")
    except FileNotFoundError:
        return True
    with os.scandir(folder) as entries:
        return not any(entry.name.lower().endswith((".yaml", ".yml")) for entry in entries)


def security(root):
    try:
        inactive = workflows_inactive(root)
    except (OSError, ValueError):
        inactive = False
    try:
        with os.scandir(root) as entries:
            clean = not any(sensitive_name(entry.name) for entry in entries)
    except OSError:
        clean = False
    return {
        "seguranca.python_isolado": bool(sys.flags.isolated),
        "seguranca.workflows_inativos": inactive,
        "seguranca.nomes_na_raiz": clean,
    }


class UniqueOption(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error("repeated option")
        setattr(namespace, self.dest, values)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # Argumentos desconhecidos podem conter dados privados.
        raise ValueError("uso_invalido")


def main(argv=None):
    parser = Parser(allow_abbrev=False, description=__doc__)
    parser.add_argument("comando", choices=("ambiente", "estrutura", "seguranca", "diagnostico"))
    parser.add_argument("--root", action=UniqueOption, help="subdiretório relativo da fundação")
    try:
        args = parser.parse_args(argv)
        root = target("." if args.root is None else args.root)
    except (ValueError, OSError):
        print(json.dumps({"schema": 1, "ok": False, "erro": "uso_ou_alvo_invalido"}))
        return 2

    results = {}
    if args.comando in ("ambiente", "diagnostico"):
        results.update(environment())
    if args.comando in ("estrutura", "diagnostico"):
        results.update(structure(root))
    if args.comando in ("seguranca", "diagnostico"):
        results.update(security(root))
    ok = all(results.values())
    print(json.dumps({"schema": 1, "ok": ok, "checks": results}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

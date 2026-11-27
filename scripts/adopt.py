"""Instala o inventário em foundation-kit ou o retira para uma pasta de guarda."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foundation import BASE, REQUIRED, directory, metadata, target, workflows_inactive
from workflowlib.local import Invalid
from workflowlib.policy import asset


KIT = "foundation-kit"
STAGE = ".fnd-partial"
MARK = ".foundation-distribution"
STAMP = b"foundation-kit/1\n"


def present(path):
    try:
        metadata(path)
        return True
    except FileNotFoundError:
        return False


def owned(folder):
    if asset(directory(folder), MARK, {MARK}) != STAMP:
        raise Invalid("unrecognized_installation")


def install(project):
    final, stage = project / KIT, project / STAGE
    info = {"project_policy": present(project / "AGENTS.md"),
            "project_workflows_active": not workflows_inactive(project)}
    installed = present(final)
    if installed:
        owned(final)
        if present(stage):
            raise Invalid("partial_conflict")
    elif present(stage):
        owned(stage)
    else:
        stage.mkdir()
        with (stage / MARK).open("xb") as stream:
            stream.write(STAMP)
    folder = final if installed else stage
    # Somente a área parcial admite completar um prefixo interrompido.
    for name in REQUIRED:
        data = asset(BASE, name, REQUIRED)
        if not data:
            raise Invalid("distribution_empty:" + name)
        path = folder / name
        parent = folder
        for part in Path(name).parts[:-1]:
            parent = parent / part
            if not installed:
                parent.mkdir(exist_ok=True)
            directory(parent)
        if present(path):
            previous = asset(folder, name, REQUIRED)
            if previous == data:
                continue
            if installed or not data.startswith(previous):
                raise Invalid("distribution_conflict:" + name)
            with path.open("ab") as stream:
                stream.write(data[len(previous):])
        elif installed:
            raise Invalid("distribution_missing:" + name)
        else:
            with path.open("xb") as stream:
                stream.write(data)
    if not installed:
        # Não promover arquivos estranhos da área parcial para o kit executável.
        known = {Path(name) for name in (*REQUIRED, MARK)}
        parents = {parent for path in known for parent in path.parents}
        entries = known | parents
        for parent in parents:
            for child in directory(stage / parent).iterdir():
                if child.relative_to(stage) not in entries:
                    raise Invalid("unexpected_staging_entry")
        stage.rename(final)
    return dict(info, status="installed", files=len(REQUIRED))


def withdraw(project, backup):
    final = project / KIT
    if project == backup or project in backup.parents:
        raise Invalid("backup_inside_project")
    if present(project / STAGE):
        raise Invalid("installation_incomplete")
    if not present(final):
        return {"status": "absent"}
    owned(final)
    dest = backup / KIT
    if present(dest):
        raise Invalid("backup_conflict")
    final.rename(dest)
    return {"status": "removed"}


def main(args):
    if (len(args), args[:1]) not in ((2, ["install"]), (3, ["remove"])):
        print('{"ok":false,"error":"invalid_arguments"}')
        return 2
    try:
        root = Path.cwd()
        project = target(args[1], root)
        if project == BASE or project / KIT in BASE.parents or project / KIT == BASE:
            raise Invalid("source_overlap")
        if args[0] == "install":
            result = install(project)
        else:
            result = withdraw(project, target(args[2], root))
    except Invalid as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    except (ValueError, OSError):
        print('{"ok":false,"error":"invalid_path_or_conflict"}')
        return 1
    print(json.dumps({"ok": True, "result": result}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

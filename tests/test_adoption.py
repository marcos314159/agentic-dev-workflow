import json
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
from unittest.mock import patch

from support import BASE, LocalCase
import adopt
from foundation import REQUIRED


PROJECTS = {
    "python": {"main.py": "print(6 * 7)\n", "pyproject.toml": "[project]\nname='sample'\nversion='1'\n"},
    "javascript": {"package.json": '{"type":"module"}', "main.js": "console.log(6 * 7)",
                   "main.ts": "const n: number = 6; console.log(n * 7)"},
    "static": {"index.html": "<title>Sample</title><p>42</p>"},
    "dotnet": {"Sample.csproj": '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>'
                                '<OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework>'
                                '</PropertyGroup></Project>',
               "Program.cs": "class Program { static int Main() => 42; }"},
}


class AdoptionTests(LocalCase):
    def cli(self, *args, expected=0, source=BASE):
        run = subprocess.run([sys.executable, "-I", "-B", str(source / "scripts/adopt.py"), *args],
                             cwd=self.base, capture_output=True, timeout=15)
        self.assertEqual(run.stderr, b"")
        self.assertEqual(run.returncode, expected, run.stdout)
        return json.loads(run.stdout)

    def test_round_trip_for_every_stack(self):
        for stack, sources in PROJECTS.items():
            with self.subTest(stack=stack):
                project = self.base / stack
                backup = self.base / ("save-" + stack)
                project.mkdir()
                backup.mkdir()
                original = dict(sources, **{"AGENTS.md": "consumer policy", ".gitignore": "*.tmp"})
                for name, contents in original.items():
                    (project / name).write_bytes(contents.encode())
                first = self.cli("install", stack)
                self.assertTrue(first["result"]["project_policy"])
                self.assertFalse(first["result"]["project_workflows_active"])
                kit = project / adopt.KIT
                stamps = [(kit / name).stat().st_mtime_ns for name in REQUIRED]
                self.assertEqual(self.cli("install", stack), first)
                self.assertEqual(stamps, [(kit / name).stat().st_mtime_ns for name in REQUIRED])
                self.assertEqual({p.name for p in project.iterdir()}, set(original) | {adopt.KIT})
                self.assertFalse((kit / ".github").exists())
                self.assertEqual(self.cli("remove", stack, backup.name)["result"]["status"], "removed")
                self.assertEqual(self.cli("remove", stack, backup.name)["result"]["status"], "absent")
                self.assertEqual({p.name: p.read_bytes() for p in project.iterdir()},
                                 {n: s.encode() for n, s in original.items()})
                self.assertTrue((backup / adopt.KIT / "scripts/workflow.py").is_file())

    def test_interrupt_resume_and_conflicts(self):
        # Todo caminho que cabe no destino deve caber também na área parcial.
        self.assertLessEqual(len(adopt.STAGE), len(adopt.KIT))
        project = self.base / "p"
        project.mkdir()
        original = adopt.asset
        def interrupt(base, name, allowed):
            if base == BASE and name == "AGENTS.md":
                raise InterruptedError
            return original(base, name, allowed)
        with patch.object(adopt, "asset", side_effect=interrupt), self.assertRaises(InterruptedError):
            adopt.install(project)
        self.assertFalse((project / adopt.KIT).exists())
        partial = project / adopt.STAGE / "README.md"
        partial.write_bytes(partial.read_bytes()[:10])
        self.cli("install", "p")
        config = project / adopt.KIT / "templates/gates/pilot.json"
        config.write_bytes(b"consumer config")
        result = self.cli("install", "p", expected=1)
        self.assertEqual(result["error"], "distribution_conflict:templates/gates/pilot.json")
        self.assertEqual(config.read_bytes(), b"consumer config")
        backup = self.base / "backup"
        backup.mkdir()
        (backup / adopt.KIT).mkdir()
        self.cli("remove", "p", "backup", expected=1)
        self.assertTrue(config.is_file())

    def test_unowned_directory_preserved(self):
        for name in (adopt.STAGE, adopt.KIT):
            project = self.base / ("p" + str(len(name)))
            folder = project / name
            folder.mkdir(parents=True)
            self.cli("install", project.name, expected=1)
            self.assertEqual(list(folder.iterdir()), [])

    def test_empty_required_source_stops_install_and_permits_resume(self):
        (self.base / "s").mkdir()
        self.cli("install", "s")
        source = self.base / "s" / adopt.KIT
        project = self.base / "app"
        project.mkdir()
        name = "templates/aceitacao.md"
        original = (source / name).read_bytes()
        (source / name).write_bytes(b"")
        result = self.cli("install", "app", source=source, expected=1)
        self.assertEqual(result["error"], "distribution_empty:" + name)
        self.assertFalse((project / adopt.KIT).exists())
        (source / name).write_bytes(original)
        self.cli("install", "app", source=source)
        self.assertEqual((project / adopt.KIT / name).read_bytes(), original)

    def prepare(self, stack):
        project = self.base / stack
        project.mkdir()
        for name, body in PROJECTS[stack].items():
            (project / name).write_text(body, encoding="utf-8")
        self.cli("install", stack)
        return project

    def test_python_and_static_smoke(self):
        project = self.prepare("python")
        run = subprocess.run([sys.executable, "-I", "-B", "main.py"], cwd=project, timeout=5,
                             capture_output=True, check=True)
        self.assertEqual(run.stdout.strip(), b"42")
        text = []
        parser = HTMLParser()
        parser.handle_data = text.append
        parser.feed((self.prepare("static") / "index.html").read_text(encoding="utf-8"))
        parser.close()
        self.assertEqual(text, ["Sample", "42"])

    def test_node_smoke(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node indisponível")
        project = self.prepare("javascript")
        def run(name):
            return subprocess.run([node, name], cwd=project, capture_output=True, check=True, timeout=8).stdout.strip()
        self.assertEqual(run("main.js"), b"42")
        version = tuple(map(int, run("--version")[1:].split(b".")[:2]))
        if version < (22, 18) or (23, 0) <= version < (23, 6):
            self.skipTest("JS executado; TypeScript direto indisponível nesta versão")
        self.assertEqual(run("main.ts"), b"42")

    def test_dotnet_smoke(self):
        dotnet = shutil.which("dotnet")
        if not dotnet:
            self.skipTest("host .NET indisponível")
        project = self.prepare("dotnet")
        def run(*args):
            return subprocess.run([dotnet, *args], cwd=project, capture_output=True, timeout=15)
        # Compilador e runtime instalados. Sem restore, NuGet ou carregamento do projeto.
        def installed(option, pattern):
            result = run(option)
            self.assertEqual(result.returncode, 0)
            return re.findall(pattern, result.stdout.decode(), re.M)
        sdks = installed("--list-sdks", r"^([\d.]+) \[([^\]]+)\]")
        runtimes = installed("--list-runtimes", r"^Microsoft\.NETCore\.App ([\d.]+) \[([^\]]+)\]")
        if not sdks or not runtimes:
            self.skipTest("SDK/runtime .NET estável indisponível")
        sdk, location = sdks[-1]
        version, shared = runtimes[-1]
        compiler = Path(location) / sdk / "Roslyn/bincore/csc.dll"
        core = Path(shared) / version / "System.Private.CoreLib.dll"
        build = run(str(compiler), "/noconfig", "/nostdlib+", "/out:sample.dll", "/r:" + str(core), "Program.cs")
        self.assertEqual(build.returncode, 0, build.stdout)
        config = {"runtimeOptions": {"framework": {"name": "Microsoft.NETCore.App", "version": version},
                                     "tfm": "net" + version.rsplit(".", 1)[0]}}
        (project / "sample.runtimeconfig.json").write_text(json.dumps(config), encoding="utf-8")
        self.assertEqual(run("sample.dll").returncode, 42)

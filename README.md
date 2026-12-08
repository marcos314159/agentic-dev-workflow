# Agentic Development Workflow

> **Status: Active development**
>
> **Latest documented validation milestone: Foundation v0.4.** The project is still evolving. Changes made after this milestone remain under development and should not be considered features validated as part of v0.4.

Foundation v0.4 is an offline toolkit for planning, implementing, verifying, and reviewing software changes. It includes diagnostics, an executable pilot, a SQLite task board, verification gates, and local handoff support. Start with the [quickstart](docs/quickstart.md). The [v0.4 results](docs/validacao-v04.md) document the test suite, mutation tests, and adoption validation.

## First run

From the root of this worktree, use PowerShell. Each command returns its own exit code, available in `$LASTEXITCODE`.

```powershell
git status --short --branch
python -I -B scripts/foundation.py ambiente
python -I -B scripts/foundation.py estrutura
python -I -B scripts/foundation.py seguranca
python -I -B -m unittest discover -s tests -v
python -I -B scripts/foundation.py diagnostico
```

`-I` isolates Python's module search from the environment, and `-B` prevents bytecode cache files. To save the diagnostic output locally in Windows PowerShell, choose a new destination and check both the write result and `$LASTEXITCODE`.

```powershell
python -I -B scripts/foundation.py diagnostico | Out-File -Encoding utf8 -NoClobber diagnostico.json
```

| Subcommand | What it checks |
| --- | --- |
| `ambiente` | The running interpreter version and whether Git and PowerShell executables can be found through PATH. The CLI does not launch those programs. |
| `estrutura` | Presence, type, and positive size of distribution files. Rejects links and reparse points in required paths. |
| `seguranca` | Effective Python isolated mode (`-I`), absence of YAML entries in `.github/workflows`, and root-level indicators by name (`.env`, `.env.*`, `.aws`, `.ssh`, `*.pem`, `*.key`, `*.pfx`, `*.p12`). It preserves the contents of identified items. |
| `diagnostico` | Combines the three checks into JSON with a schema version, overall status, and results by identifier. |

All commands emit JSON. Exit code **0** means success, **1** means a check failed or could not be confirmed, and **2** means invalid usage or target. The default target is the root identified from the script location. To inspect a copy within the same worktree, for example, run `python -I -B scripts/foundation.py estrutura --root example`. The path is relative to the foundation root. Links, absolute paths, and `..` components are rejected. The CLI reads target metadata and writes only to standard output.

For `--root`, use components containing ASCII letters, numbers, underscores, dots, or hyphens, separated by slashes or backslashes. The CLI rejects trailing dots, Windows reserved names, Git metadata, and the sensitive names listed above. An indicator may match a harmless sample. The responsible operator must classify each finding in an authorized environment.

## Task workflow

1. Fill in the [specification](templates/especificacao.md) and [acceptance criteria](templates/aceitacao.md). Use stable identifiers for the criteria.
2. Define the owner, worktree, files, and risk using the [issue template](templates/issue.md). Review the [governance guide](docs/governanca.md) before execution.
3. Give the agent the project instructions, the specification path, and the skill for the current stage. Keep context concise, use synthetic data, and work on one verifiable criterion at a time. Before proposing or installing packages, follow the [dependency security skill](skills/seguranca-dependencias/SKILL.md).
4. Record evidence in the [verification report](templates/verificacao.md). Use the [pull request](templates/pull-request.md) and [review](templates/revisao.md) templates to support the integration decision.

## Structure and adoption

| Path | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Rules for maintaining this infrastructure. |
| [docs](docs/) | Governance, architectural decisions, and execution reports. |
| [templates](templates/) | Copy the required templates and adapt their fields for the consuming project. The [project AGENTS.md](templates/AGENTS.md) is the entry point. |
| [skills](skills/) | Seven independent procedures, each in a SKILL.md file. Open the file for the stage you need. |
| [scripts](scripts/) and [tests](tests/) | Local CLI and offline tests for the complete distribution. |
| [PROGRESS.md](PROGRESS.md) | Completed stages, evidence, and the resumption point. |

To install the kit in a consuming project and test its removal, follow the [adoption procedure](docs/quickstart.md#instalar-e-retirar). Codex, Copilot, Antigravity, and Orca can receive the project's AGENTS.md and the relevant stage's SKILL.md as explicit context. Structural validation applies to the complete copy. The [integration contract](docs/integracoes.md) describes routing, resumption, and review using local mocks.

### CI and delivery templates

The examples are inactive in the distribution. The Python, JavaScript/TypeScript, static Web, and .NET templates depend on an `analysis.yml` file in the same workflows directory of the consuming project. The pair requires the project's lockfiles, rules, and tests. The commands in `ci.yml` and the verification job in `entrega.yml` assume the Foundation distribution is at the checkout root. An installation under `foundation-kit/` requires selecting the consuming project's own verification command. Before an approved activation, check the pinned checkout revision, commands, runners, and permissions. The security check flags active workflows in the inspected root. See the [templates](templates/workflows/) and the [CI contract](docs/ci.md).

The CI template runs tests and validates the structure on pull requests with read permission. The delivery template is manual. It requires a protected tag reference beginning with `v`, reruns the tests, and creates a GitHub Release from the existing tag. Before activation, configure rules that prevent the tag from being moved or deleted, and configure the `release` environment with mandatory human reviewers and no self-approval. The publishing job receives write access only to contents. The configuration and availability of these protections must be confirmed in the consuming repository.

The [architectural decisions](docs/decisoes.md) document the foundation's origins. The [v0.1 report](docs/entrega.md) preserves the historical reference. The current Foundation v0.4 results are in the [v0.4 report](docs/validacao-v04.md).

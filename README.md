# Agentic Development Workflow

Foundation v0.1 é um kit local para planejar, implementar, verificar e revisar mudanças com assistência de IA. Esta distribuição inclui instruções, modelos e uma CLI de diagnóstico. O uso inicial requer uma worktree, Python 3.9 ou superior, Git e PowerShell. A execução de referência usa Windows e inferência remota apenas pelo agente escolhido pelo operador.

## Primeira execução

Na raiz desta worktree, use o PowerShell. Cada comando devolve um código independente em `$LASTEXITCODE`.

```powershell
git status --short --branch
python -I -B scripts/foundation.py ambiente
python -I -B scripts/foundation.py estrutura
python -I -B scripts/foundation.py seguranca
python -I -B -m unittest discover -s tests -v
python -I -B scripts/foundation.py diagnostico
```

`-I` isola a busca de módulos do ambiente Python e `-B` evita caches de bytecode. Para guardar localmente o diagnóstico no Windows PowerShell, escolha um destino novo e confira o resultado da gravação e `$LASTEXITCODE`.

```powershell
python -I -B scripts/foundation.py diagnostico | Out-File -Encoding utf8 -NoClobber diagnostico.json
```

| Subcomando | O que verifica |
| --- | --- |
| `ambiente` | Versão do interpretador em execução e descoberta dos executáveis Git e PowerShell pelo PATH. A CLI não inicia esses programas. |
| `estrutura` | Presença, tipo e tamanho positivo dos arquivos da distribuição. Rejeita links e reparse points nos caminhos obrigatórios. |
| `seguranca` | Modo isolado efetivo do Python (`-I`), ausência de entradas YAML em `.github/workflows` e indicadores pelos nomes na raiz (`.env`, `.env.*`, `.aws`, `.ssh`, `*.pem`, `*.key`, `*.pfx`, `*.p12`). Preserva o conteúdo dos itens identificados. |
| `diagnostico` | Agrega as três verificações em JSON com versão de esquema, estado geral e resultados por identificador. |

Todos os comandos emitem JSON. Código **0** indica sucesso, **1** indica check reprovado ou impossível de confirmar, **2** indica uso ou alvo inválido. O alvo padrão é a raiz identificada pela localização do script. Para uma cópia dentro da mesma worktree, use, por exemplo, `python -I -B scripts/foundation.py estrutura --root exemplo`. O caminho é relativo à raiz da fundação. Links, caminhos absolutos e componentes `..` são rejeitados. A CLI lê metadados do alvo e escreve apenas na saída padrão.

Em `--root`, use componentes com letras ASCII, números, sublinhado, ponto ou hífen, separados por barra ou contrabarra. A CLI rejeita ponto final, nomes reservados do Windows, metadados Git e os nomes sensíveis listados acima. Um indicador pode corresponder a uma amostra inofensiva. Cabe ao responsável classificar a ocorrência em ambiente autorizado.

## Fluxo de uma tarefa

1. Preencha [a especificação](templates/especificacao.md) e [os critérios de aceitação](templates/aceitacao.md). Use identificadores estáveis para os critérios.
2. Delimite responsável, worktree, arquivos e risco com o [modelo de issue](templates/issue.md). Consulte a [governança](docs/governanca.md) antes da execução.
3. Forneça ao agente as instruções do projeto, o caminho da especificação e a skill da etapa. Trabalhe com contexto curto, dados sintéticos e um critério verificável por vez.
4. Registre a evidência no [relatório de verificação](templates/verificacao.md). Use os modelos de [pull request](templates/pull-request.md) e [revisão](templates/revisao.md) para a decisão de integração.

## Organização e adoção

| Caminho | Uso |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Regras para manter esta infraestrutura. |
| [docs](docs/) | Governança, decisões arquiteturais e relatório da execução. |
| [templates](templates/) | Copie os modelos necessários e adapte os campos ao consumidor. O [AGENTS.md de projeto](templates/AGENTS.md) é o ponto de entrada. |
| [skills](skills/) | Seis procedimentos independentes em SKILL.md. Abra o arquivo da etapa desejada. |
| [scripts](scripts/) e [tests](tests/) | CLI local e testes offline da distribuição completa. |
| [PROGRESS.md](PROGRESS.md) | Etapas concluídas, evidência e ponto de retomada. |

Codex, Copilot, Antigravity e Orca podem usar os mesmos arquivos como contexto explícito. No cliente escolhido, indique o AGENTS.md do projeto e o SKILL.md da etapa. Essa adoção manual dispensa plugins específicos. A validação de estrutura é destinada a uma cópia integral da fundação. Para adoção seletiva em outro projeto, adapte o inventário e os comandos ao layout do consumidor.

### Templates de CI e entrega

Os [workflows](templates/workflows/) ficam inativos na distribuição. Antes de uma adoção aprovada, revise a revisão fixa do checkout, os comandos, runners e permissões. Copie apenas o YAML escolhido para `.github/workflows/` no consumidor. A verificação de segurança desta fundação acusa qualquer workflow ativo, inclusive um aprovado no consumidor. Adapte essa política no consumidor se ele adotar CI.

O modelo de CI executa testes e valida a estrutura em pull requests com permissão de leitura. O modelo de entrega é manual. Ele exige uma referência de tag protegida iniciada por `v`, repete os testes e cria uma GitHub Release com a tag existente. Antes da ativação, configure regras que impeçam mover/excluir a tag e configure o ambiente `release` com revisores humanos obrigatórios e sem autoaprovação. O job de publicação recebe escrita apenas em conteúdo. A configuração e a disponibilidade dessas proteções precisam ser confirmadas no repositório consumidor.

As [decisões arquiteturais](docs/decisoes.md) descrevem os compromissos da versão. Consulte o [relatório de entrega](docs/entrega.md) para os resultados e limites observados nesta execução.

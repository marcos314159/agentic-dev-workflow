# Entrega da Foundation v0.1

**Resultado:** 15 testes passaram e o diagnóstico local aprovou 30 de 30 verificações. A implementação está na worktree da branch `marcos314159/overnight-bootstrap`, com as alterações pendentes para revisão humana. Os workflows estão inativos.

## Funcionalidades e arquivos

| Arquivos na worktree | Alteração e finalidade |
| --- | --- |
| `README.md` | Ampliado com instalação dispensada, execução, interpretação dos resultados e adoção por projeto consumidor. |
| `.gitignore`, `AGENTS.md`, `PROGRESS.md` | Criados para exclusões locais, instruções de desenvolvimento e retomada incremental. |
| `docs/decisoes.md`, `docs/governanca.md`, `docs/entrega.md` | Criados para decisões, níveis de risco, aprovações, resposta a incidentes e evidências desta entrega. |
| `scripts/foundation.py`, `tests/test_foundation.py` | Criados para a CLI de quatro subcomandos e sua suíte offline. |
| `templates/AGENTS.md`, `templates/especificacao.md`, `templates/issue.md`, `templates/aceitacao.md` | Criados para configurar o contexto do consumidor, delimitar a mudança e torná-la verificável. |
| `templates/pull-request.md`, `templates/revisao.md`, `templates/verificacao.md` | Criados para comunicar impacto, decisão e evidências. |
| `templates/workflows/ci.yml`, `templates/workflows/entrega.yml` | Criados como modelos de CI de leitura e publicação manual de GitHub Release após testes e aprovação configurada no ambiente. |
| `skills/{planejamento,implementacao,verificacao,revisao-codigo,revisao-seguranca,simplificacao}/SKILL.md` | Seis arquivos criados, cada um com entrada, procedimento, saída e condição de parada. |
| `diagnostico.json` | Gerado localmente, ignorado pelo Git. Contém a versão do esquema, o resultado agregado e os checks individuais. |

São 23 arquivos novos destinados ao repositório e um README modificado, além do JSON local.

## Decisões e controles

Uma única CLI com biblioteca padrão reduz o custo de instalação e compartilha verificações entre comandos. O inventário explícito protege a composição da distribuição. Markdown permite adoção manual por agentes diferentes. As decisões e os procedimentos para paralelismo autorizado estão em [decisões](decisoes.md) e [governança](governanca.md).

No uso documentado, a CLI valida componentes relativos à worktree, rejeita links e reparse points nos caminhos percorridos e consulta apenas metadados do alvo. Verifica o modo isolado do Python, detecta YAML no diretório de workflows ativos e sinaliza nomes sensíveis na raiz. Os resultados incluem IDs definidos pelo código e valores booleanos. Argumentos inválidos geram um erro genérico. Os testes verificaram a ausência de marcadores sintéticos de nome, conteúdo e variável de ambiente em stdout e stderr.

Aprovação humana, isolamento efetivo de processos, bloqueio de push, proteção de tags e revisão do ambiente de publicação são atribuições do operador ou do provedor. A v0.1 documenta essas políticas. O template separa o job que executa o código, com leitura, do job de publicação, com escrita. Durante esta missão não houve execução remota, commit, push, merge ou deploy.

## Evidências locais

Windows PowerShell 5.1, Python 3.13.7 e Git 2.51.0.windows.1.

| Comando na raiz | Resultado |
| --- | --- |
| `python -I -B -m unittest discover -s tests -v` | 15 testes aprovados, código 0. Incluem CLI real em subprocesso com timeout, fixtures completas e incompletas, repetição, erros de entrada, falhas de acesso simuladas, links simulados e confidencialidade. |
| `python -I -B scripts/foundation.py ambiente` | 3 de 3, código 0. |
| `python -I -B scripts/foundation.py estrutura` | 24 arquivos regulares não vazios esperados, código 0. |
| `python -I -B scripts/foundation.py seguranca` | 3 de 3, código 0. |
| `python -I -B scripts/foundation.py diagnostico` | 30 de 30, código 0. O JSON salvo foi relido pelo PowerShell. |
| `python -I -B scripts/foundation.py estrutura --root templates` | Código 1 esperado para distribuição parcial. Entradas inválidas também foram exercitadas pela suíte e retornaram código 2. |

## Problemas, correções e limites

- A primeira suíte encontrou acesso negado nos diretórios privados criados por TemporaryDirectory. A versão corrigida usa permissões herdadas, valida o destino antes da limpeza e conclui os testes. Onze diretórios ignorados com prefixo `.foundation-test-` da primeira execução permaneceram inacessíveis. A tentativa de remoção não recursiva foi recusada. O conteúdo desses resíduos não pôde ser inspecionado.
- Na revisão, o teste de reparse point passou a partir de uma árvore válida, o diagnóstico passou a conferir o isolamento do interpretador e o exemplo de gravação passou a preservar um JSON preexistente.
- A validação estrutural mede presença, tipo e tamanho. O check de nomes sensíveis cobre somente a raiz. Os três checks de segurança aprovados não atestam ausência de segredos em conteúdo, subdiretórios ou histórico. A inspeção pressupõe que nenhum processo substitua os diretórios durante a execução.
- A suíte foi executada na combinação de versões acima. As skills e os templates foram avaliados localmente. A execução em cada cliente de IA, a compatibilidade com outras versões de Python, as proteções hospedadas e o funcionamento dos runners GitHub continuam sem teste de integração.

## Próximas etapas recomendadas

1. Adotar os modelos em uma tarefa piloto com dados sintéticos. Vincular um critério de aceitação ao comando de teste e entregar a evidência para revisão.
2. Se o consumidor decidir ativar CI ou entrega, obter aprovação específica, adaptar o inventário e os comandos, verificar a referência do checkout e configurar proteções de tag e revisores do ambiente antes de copiar os workflows.

# Validação e entrega da Foundation v0.4

## Fechamento da v0.3

Os 65 caminhos em `git ls-files` coincidiam com o inventário inicial. Em diretório novo sob a worktree foram copiados somente os bytes desses arquivos. Os quatro diagnósticos, a política, o piloto e a simulação retornaram 0. A suíte executada a partir dessa cópia retornou 0. A simulação registrou 4 tarefas concluídas, 1 em revisão, 7 tentativas e 34 eventos. A etapa 10 já tinha duas rodadas registradas. Essa reprodução e o quickstart encerram sua pendência e a etapa 11.

## Resultados da v0.4

A suíte inicial descobriu 53 testes. No fechamento, a suíte descobriu **69**, com **68 aprovados** e **1 omitido** no Windows. O diagnóstico aprovou **79/79** checks (3 de ambiente, 73 de estrutura, 3 de segurança). O inventário final compreende 65 caminhos já versionados na base `bf6420d` e oito arquivos novos presentes na worktree. O marcador de instalação é criado no destino.

Para reproduzir em uma pasta nova, execute a instalação do [quickstart](quickstart.md#instalar-e-retirar). Antes da retirada, entre em `app/foundation-kit`, execute os seis comandos de primeira execução e rode `python -I -B scripts/mutations.py` dali. A simulação cria o banco no próprio kit instalado. Volte à pasta inicial para executar a retirada e conferir que o backup contém esse estado.

### Requisitos, controles e testes

Na repetição final, a suíte levou 22,610 s na worktree e 21,828 s na cópia instalada. A auditoria de mutação retornou código 0 nas duas raízes: **10 detectadas, zero sobreviventes e zero inconclusivas** em cada execução. O gate sintético obrigatório retornou 1 como previsto. Após a retirada, o projeto de verificação ficou vazio e o SQLite da simulação estava no diretório de guarda.

Os nomes abaixo podem ser usados com `python -I -B -m unittest discover -s tests -v -k NOME`. A opção `-p test_adoption.py` seleciona todo o módulo. Para CI, os testes locais inspecionam o contrato do template; a execução dos jobs exige o ambiente hospedado.

| Requisito | Controle e resultado observado | Teste ou comando |
| --- | --- | --- |
| Integridade da distribuição e adoção limpa | Inventário explícito comparado aos diretórios distribuídos. Instalação conferida sem Git, banco, diagnóstico anterior ou cache. | `test_inventory_covers_distribution_directories`, quickstart, `foundation.py diagnostico` |
| Gates obrigatórios, dados opcionais e frescor | Perfil fechado, decisão recalculada, TTL de 3.600 s, hash das entradas, relatório vinculado à tentativa. O perfil sintético bloqueia por Semgrep; ausência opcional permite aprovação. | `test_missing_optional_invalid_required_and_freshness`, `test_two_real_processes_and_manual_gate_binding` |
| Relatório corrompido e falha ao gerar evidência | Envelope exige campos explícitos, checksum e coerência interna. Falha entre INSERT e commit deixou zero registros; nova execução aprovou. | `test_report_requires_explicit_binding_fields`, `test_report_tampering_and_missing_run`, `test_report_failure_rolls_back_new_run` |
| Reserva, dependências e transições | Três processos com barreira por arquivos disputaram uma vaga. Uma reserva da tarefa A e duas respostas de fila indisponível. | `test_processes_contend_for_one_slot`, `test_priority_assignment_dependency_and_review`, `test_invalid_transitions_leave_state_and_history_intact` |
| Falhas simultâneas, atraso e repetição | Dois workers falharam em conexões independentes, cada qual com um evento de falha na tentativa 1. O quadro rejeitou submissão duplicada e recuperação atrasada sem mudar o histórico. | `test_simultaneous_claims_and_failures`, `test_duplicate_submission_and_recovery_preserve_history` |
| Interrupção, contenção e recuperação | Saída 23 antes do commit deixou a tarefa disponível na tentativa 1. Escritor retido causou timeout SQLite, seguido por reserva válida. Simulação reabriu uma tarefa abandonada em running. | `test_process_exit_before_commit`, `test_held_writer_times_out_without_changing_state`, `test_simulation_and_refusal_to_replace_existing_space` |
| Banco corrompido e migração | Bytes inválidos preservados; inconsistência tarefa/evento detectada; tarefa do esquema v1 recuperada com histórico. | `test_corrupt_store_is_preserved`, `test_direct_state_edit_disagrees_with_last_event`, `test_existing_v1_task_and_history_survive_upgrade` |
| Caminhos e tamanho | Catálogo exato, inspeção de pais e folha, hard link real recusado. Leitura aceita 131.072 bytes e recusa o byte excedente antes de abrir. | `test_paths_rejected_before_open_and_reparse_on_parent_or_leaf`, `test_hard_link_if_supported`, `test_asset_exact_size_limit_and_one_extra_byte` |
| Configuração, comandos, logs e política | Perfil fechado e campos únicos; rejeição de opção singular duplicada. Texto sintético inerte, saída operacional limitada. Alteração de política e programa detectada. | `test_profile_cannot_grant_privileges_or_select_commands`, `test_ambiguous_scalar_options`, `test_document_and_task_text_stay_inert`, `test_unreviewed_program_and_changed_policy_prevent_execution` |
| Preservação, retirada e retomada | Quatro projetos mantiveram bytes preexistentes. Segunda instalação conservou mtimes. Interrupção, prefixo parcial, diretório sem marcador, configuração divergente e backup ocupado exercitados. | `test_round_trip_for_every_stack`, `test_interrupt_resume_and_conflicts`, `test_unowned_directory_preserved` |
| Execução no consumidor | Python e Node JS/TS emitiram 42; HTMLParser leu o título e o conteúdo; C# compilado com o SDK instalado e executado no host .NET devolveu 42. | `test_python_and_static_smoke`, `test_node_smoke`, `test_dotnet_smoke` |
| Delegação e futuros provedores | Handoff corrente, destinatário, tentativa, revisão, cursor, IDs e oráculo independente exigidos. Mocks testaram pausa, retomada e escalonamento. | `test_routing.py`, `test_context.py`, [contratos](integracoes.md) |
| CI inativo e separação de privilégios | Testes verificam os termos dos passos no job de verificação, referências fixas e permissões dos modelos. O instalador conserva YAML em templates. | `test_stack_jobs_require_project_and_reusable_gate`, `test_inactive_ci_uses_pinned_actions_and_scoped_permissions`, `test_round_trip_for_every_stack` |

### Auditoria e mutação dirigida

Execute `python -I -B scripts/mutations.py`. Cada variante copia somente o inventário para um diretório exclusivo, roda o teste sem alteração, exige uma âncora única, modifica um módulo da cópia e repete o mesmo teste em outro interpretador. A limpeza se restringe à cópia criada pela execução. Código zero exige que todas as variantes sejam detectadas. Timeout, skip, erro de carga, exceção inesperada ou baseline inválido são inconclusivos.

| Defeito introduzido | ID no resultado | Primeira execução | Fechamento |
| --- | --- | --- | --- |
| Inverter aprovação | gate | Detectada | Detectada |
| Aceitar evidência com idade superior ao TTL | ttl | Detectada | Detectada |
| Dispensar check obrigatório | obrigatorio | Detectada | Detectada |
| Aceitar estado de origem incorreto | transicao | Detectada | Detectada |
| Ignorar pré-requisito | dependencia | Detectada | Detectada |
| Aceitar tentativa anterior | tentativa | Detectada | Detectada |
| Ignorar teto global de reservas | vagas | Detectada | Detectada |
| Admitir um arquivo sintético fora da seleção | escopo | Inconclusiva | Detectada |
| Ignorar mudança na política | politica | Detectada | Detectada |
| Aceitar campos JSON repetidos | json | Sobrevivente | Detectada |

O teste de chave duplicada usava um perfil inválido por dois motivos. A regressão agora parte de um perfil válido e muda só a repetição. No caso de escopo, o arquivo não selecionado precisava existir para o teste distinguir recusa de leitura de ausência. A suíte também aceitava o relatório de um gate avulso sem o campo obrigatório `attempt`, mesmo com checksum coerente. A regressão falhou antes da correção e passou após exigir o envelope completo. A CLI aceitava duas prioridades e aplicava a última; agora rejeita opções singulares repetidas com o código de uso inválido.

Os testes estruturais de CI localizavam comandos até em comentários. Os termos de verificação passaram a ser procurados em linhas de execução do job correspondente. As verificações de interrupção por exceção e por saída abrupta têm sobreposição intencional: só a segunda exercita a recuperação do SQLite após perder o processo. Os testes de threads e de processos também continuam separados para verificar mecanismos distintos de concorrência. Os dez defeitos dirigidos delimitam o alcance da medição.

### Custo local e simplificação

Uma amostra sequencial no Windows, com Python 3.13.7, Node 26.13.1 e SDK .NET 10.0.400, incluiu o tempo de iniciar cada interpretador. Na cópia limpa, três repetições por operação deram as seguintes medianas. O banco continha as cinco tarefas do piloto.

| Operação | Mediana |
| --- | ---: |
| Diagnóstico completo | 84 ms |
| Verificador do piloto | 229 ms |
| Relatório SQLite | 107 ms |
| Handoff de entregar | 107 ms |
| Gate pilot | 846 ms |

A simulação completa levou 1.383 ms em uma execução. A primeira instalação levou 153 ms, e as duas conferências seguintes, 207 e 109 ms. Para repetir as medidas, execute o quickstart e cronometre três vezes cada comando com `Measure-Command`, incluindo a chamada ao Python. Use o mesmo espaço para `report`, `handoff entregar --to human-review` e `gate`. Use outro espaço novo para cada simulação. Os números incluem sistema de arquivos, cache do SO e inicialização. A carga limitada não estabelece capacidade máxima, SLA, economia de tokens ou desempenho remoto.

O quadro tem utilidade comprovada em trabalho local que exige recuperação de uma reserva e rejeição de uma resposta antiga. Para uma tarefa única com revisão imediata, o piloto e a evidência de verificação já atendem ao fluxo básico. Em adoções com Orca responsável pelo ciclo dos workers, um segundo agendador duplicaria a autoridade sobre a reserva. Com GitHub Actions, o runner e o status do job já existem no provedor. Uma futura simplificação é consumir apenas o handoff e a evidência nesses ambientes e medir o custo de manter o quadro antes de duplicar suas transições.

As seis skills têm 20 linhas cada, com 104 a 130 palavras. Entrada, procedimento e parada cabem em um único arquivo por etapa. Revisão de código trata comportamento; revisão de segurança trata acesso e privilégio. Fundir os dois roteiros aumentaria o contexto de tarefas simples. O template compacto passou a reutilizar ID, destinatário e tentativa do handoff. Os parsers de relatórios continuam limitados às fixtures aceitas. Expansão para outros formatos depende de um consumidor real. Nenhum componente público foi removido.

### Riscos e verificações pendentes

A primeira execução da suíte no consumidor detectou dois casos JS que falhavam quando o caminho temporário chegava a 260 caracteres. A área parcial passou a ter nome mais curto que o destino. Na auditoria de mutação instalada, o aninhamento de duas fixtures ainda podia levar o caminho do journal a 285 caracteres e deixou sete variantes inconclusivas. As duas fixtures agora usam sufixos aleatórios mais curtos e criação exclusiva. O comprimento absoluto suportado continua dependendo do host.

O teste real de symlink foi omitido por WinError 1314. Hard link real e atributos simulados de reparse passaram. Os nomes de workers, checksums, marcadores e registros SQLite dependem da confiança no operador local. O sistema operacional e o provedor devem fornecer isolamento, autenticação e controle de acesso. A adoção pressupõe um escritor e caminhos estáveis, com origem e destino autorizados. Interrupção antes da criação completa do marcador é um conflito que preserva a pasta para inspeção. Os limites detalhados estão na [revisão de segurança](seguranca-local.md).

O teste estático usou parser HTML, o TypeScript rodou diretamente no Node, e o C# foi compilado e executado sem restore. Renderização em navegador, checagem estática de tipos, MSBuild/NuGet, execução hospedada dos YAMLs, provedores de IA, advisory feeds, autenticação remota, outros sistemas operacionais e compatibilidade de todas as versões declaradas permanecem sem validação nesta missão.

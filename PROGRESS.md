# Progresso da Foundation v0.1

## 1. Inventário e plano

Worktree confirmada na branch `marcos314159/overnight-bootstrap`, inicialmente limpa. O único arquivo versionado era o README com o título. A execução usa apenas esta worktree, sem agentes adicionais, serviços externos ou operações de integração.

Sequência de trabalho:

1. Definir procedimento de uso, governança, decisões e modelos de trabalho.
2. Entregar seis skills portáteis em Markdown.
3. Implementar as verificações locais e o diagnóstico.
4. Exercitar entradas válidas, inválidas, limites e confidencialidade.
5. Revisar segurança, simplicidade e consistência, corrigir e repetir os testes. Registrar evidências e limitações na entrega.

## 2. Documentação e templates

README, instruções permanentes, governança, decisões e templates criados. CI e entrega são exemplos inativos. A entrega descreve as proteções que o consumidor precisa configurar. Python 3.13.7, Git 2.51.0.windows.1 e Windows PowerShell 5.1 responderam aos comandos locais de versão.

Ponto de retomada: elaborar as seis skills, implementar a interface descrita no README e validar com fixtures. O guia de autoria instalado fica fora da worktree e não foi consultado.

## 3. Skills locais

Seis arquivos em `skills/<nome>/SKILL.md` descrevem entrada, procedimento, entrega e condição de parada. Cada um tem nome e descrição em front matter. Nenhuma skill foi instalada.

Ponto de retomada: implementar a CLI, preparar testes e exercitar o diagnóstico agregado.

## 4. Automação

`scripts/foundation.py` implementa ambiente, estrutura, segurança e diagnóstico com a biblioteca padrão. O inventário inclui os entregáveis da distribuição. O alvo relativo é validado componente a componente e os resultados usam identificadores conhecidos. O relatório de entrega já tem destino reservado.

Ponto de retomada: executar testes da interface pública e simular condições de falha sem elevação ou leitura de conteúdo sensível.

## 5. Primeira execução dos testes

O diagnóstico da worktree passou. A suíte iniciou 14 testes e registrou 19 erros incluindo falhas de limpeza. No Windows com este sandbox, os diretórios privados criados por TemporaryDirectory ficaram inacessíveis até para a fixture. Sua rotina interna de recuperação recebeu acesso negado ao tentar ajustar permissões. Substituído por mkdir com permissões herdadas e limpeza limitada ao diretório sintético confirmado. A próxima execução verifica a correção.

A repetição passou nos 14 testes. A remoção simples, sem recursão, dos 11 diretórios da primeira tentativa recebeu recusa do sistema. Foram deixados na raiz, ignorados pelo Git. A estratégia corrigida limpou as próprias fixtures.

## 6. Revisão de segurança e consistência

Revisados CLI, suíte, modelos de CI e entrega, documentação e inventário. Incluída verificação do modo isolado efetivo do Python. Corrigido o teste de reparse point para usar um arquivo regular válido como controle. Documentados os limites dos nomes aceitos e a premissa de worktree sem substituição concorrente de diretórios. A gravação do exemplo de diagnóstico passou a preservar um arquivo preexistente.

Ponto de retomada: repetir a suíte, verificar integridade dos documentos, gerar o JSON final e completar o relatório de entrega.

## 7. Entrega

A suíte final passou nos 15 testes. Ambiente, estrutura e segurança passaram com 3, 24 e 3 resultados, respectivamente. O fluxo agregado retornou código 0 e produziu `diagnostico.json`, validado pelo PowerShell. O mesmo validador aplicado ao subdiretório parcial `templates` retornou código 1 como esperado. Os testes confirmaram código 2 para uso inválido.

O inventário da entrega, as correções, os 11 resíduos inacessíveis da primeira tentativa e os limites de integração estão em `docs/entrega.md`. Ponto de retomada para o responsável: revisar as alterações locais e decidir a adoção piloto. Nenhuma operação de integração foi iniciada.

## Continuação autorizada • v0.2 e v0.3

Raiz e branch conferidas com `git rev-parse --show-toplevel` e `git status --short --branch`. O README modificado e os arquivos da v0.1 ainda sem commit são a base desta missão. Escopo de escrita nesta worktree: documentação e progresso, scripts, testes, piloto, modelos, inventário e exclusões locais. Um executor. Risco médio por alterar lógica compartilhada e modelos inativos. Revisão humana antes de integrar. Parar a operação diante de necessidade de rede, credenciais, elevação, acesso externo ou alteração destrutiva. Preservar os resíduos históricos.

Critérios de entrega: reproduzir a referência, demonstrar reprovações intencionais, persistir tarefas e recuperar interrupções, validar entradas e limites, consolidar gates com evidência, reproduzir a simulação e permitir adoção a partir do guia. A evidência de cada etapa aparece abaixo.

### Etapa 1 • Referência independente

Lidos AGENTS, README, relatórios, governança, implementação, testes, seis skills e templates. Python 3.13.7 no Windows. Os quatro subcomandos do README retornaram 0 (3/24/3 e 30 no agregado). `python -I -B -m unittest discover -s tests -v` passou em 15 testes. A estrutura parcial em `templates` retornou 1. Inspeção rasa por metadados confirmou 11 diretórios históricos comuns, todos com acesso negado à enumeração. Permaneceram no lugar. O diagnóstico histórico também foi preservado.

Reproduzido: `seguranca --root ausente --root .` aprovou o segundo alvo, embora o comando fosse ambíguo. O teste do diagnóstico aceitava qualquer falha estrutural real desde que o código agregado fosse coerente. Próximo passo: rejeitar a duplicidade, exigir integridade da distribuição real no teste e iniciar o piloto.

Correções verificadas pelos mesmos 15 testes com as novas asserções. A CLI pública rejeita o alvo repetido (JSON genérico e código 2 verificados em subprocesso). A skill de planejamento agora permite declarar passos independentes, em acordo com o modelo de issue. As demais skills correspondem às entradas, evidências e decisões dos modelos.

### Etapa 2 • Piloto

`pilot/spec.md` vincula três critérios a cinco tarefas. Implementação padrão, fixtures sintéticas, revisão de segurança e rascunho de PR locais em `pilot/`. `python -I -B pilot/verify.py` aprovou 3/3 pela CLI. A execução de `test_pilot.py` passou nos quatro testes. Uma resposta com quantidade incorreta e código 0 reprovou na comparação com o oráculo. O inventário passou a incluir o piloto. Retomada: usar o mesmo contrato para testar distribuição e recuperação no gerenciador.

### Etapa 3 • Quadro local

SQLite em `.foundation-local/<space>/tasks.db`, com transação por comando, histórico no mesmo commit local do SQLite e tentativa numerada para recusar respostas de um worker atrasado. Prioridade decrescente, desempate por ID, dependências concluídas, um trabalho em execução por worker e teto global. As cinco situações pedidas têm transições explícitas. `python -I -B -m unittest discover -s tests -p test_tasks.py -v` passou nos seis testes. A simulação inicial completou três tarefas em cinco tentativas, incluindo falha e recuperação. A CLI foi testada com processos sucessivos sobre o mesmo quadro. Próximo passo: contenção, interrupção abrupta, configurações inválidas e limites.

### Etapa 4 • Robustez

Quatro concorrentes em conexões independentes obtiveram exatamente duas vagas. Duas falhas simultâneas preservaram os bloqueios por limite. Um subprocesso encerrou com 23 dentro da transação; na reabertura, histórico e tentativa refletiam o último estado confirmado. Banco sintético corrompido permaneceu byte a byte igual. Testados ciclos transitivos, transições inválidas, rejeição de critérios parciais, privacidade da saída, limites e caminhos inválidos.

Rodada de revisão da v0.2: a opção duplicada de espaço recebeu a mesma proteção do alvo da v0.1. Simplificados o tratamento da raiz de teste e a validação de texto. Suíte completa novamente com 31 testes aprovados, diagnóstico com 46 checks aprovados. A v0.2 satisfaz os critérios do piloto e do protótipo. Retomada: exercitar as fronteiras de confiança da extensão com fixtures inertes.

### Etapa 5 • Fronteiras de confiança

`test_security.py` executou oito casos: sete passaram e a criação de symlink real foi indisponível. Hard link real e atributos de reparse simulados foram exercitados. Fixtures inertes verificaram isolamento de texto, rejeição de comandos/privilégios no perfil, adulteração de política, inconsistência entre tarefa e evento e invalidação da evidência de revisão. `workflow.py policy` conferiu os dois arquivos de política. Os seis testes do quadro continuaram verdes. Controles e premissas estão em `docs/seguranca-local.md`. A adulteração de relatórios de ferramentas será testada com o consolidado da etapa 7. Próximo passo: templates inativos por tecnologia.

### Etapa 6 • CI/CD inativo

Quatro modelos de PR e um workflow de análise reutilizável em `templates/workflows/`, junto aos dois exemplos anteriores. Contrato dos locks, scripts, revisão, proteção do check e pré-requisitos em `docs/ci.md`. Dois testes estruturais passaram. Uma leitura adicional com o PyYAML já instalado encontrou um erro de sintaxe em dois comandos pip. Corrigidas as aspas; os sete YAMLs foram relidos com sucesso pelo BaseLoader. O diagnóstico de segurança passou. Sem execução de runners, consultas a advisories ou instalação. Próximo passo: evidência de quality gates locais.

### Etapa 7 • Gates locais

O catálogo e o perfil fechado executaram dois processos reais do piloto e conferiram a política. A CLI gerou o Markdown de `fixtures` e retornou 1 pelo achado Semgrep sintético obrigatório. O erro ESLint opcional apareceu separadamente. Oito testes de gates passaram, incluindo falta de dados, incoerência de contagem, alteração do código autorizado, vencimento, adulteração e vínculo da aprovação à tarefa e à tentativa. A primeira execução identificou uma fixture de migração que usava o tipo de linha errado; ela passou a carregar o estado anterior com SQL explícito. A atualização transacional preservou tarefa e histórico v1. Reprodução em `docs/gates.md`. Retomada: manifesto por tarefa e pacote de handoff.

### Etapa 8 • Contexto

Manifestos versionados, decisões, notas curtas e handoff JSON com cursor por tarefa. Três testes verificaram alteração e ausência de arquivo, rollback de seleção inválida, leitura apenas do caminho selecionado e paginação sem perder eventos. Os oito testes de gates foram repetidos após a evolução do esquema. O quadro de evidência da etapa anterior reabriu. Contrato dos futuros adaptadores e protocolo de medição em `docs/contexto.md`. Economia de tokens permanece sem medição. Próximo passo: combinar o quadro, os gates e o handoff no ciclo do piloto.

### Etapa 9 • Simulação integrada

`workflow.py --space piloto-v03 simulate` percorreu as cinco tarefas da especificação. O mesmo verificador do piloto rejeitou a primeira resposta sintética (4 unidades de A7, código 1) e aprovou a implementação que produz 5. Uma segunda tarefa foi reencontrada em running, recuperada, bloqueada por entrada e liberada. O gate local da tarefa verificar passou. Resultado persistido: 7 tentativas, 34 eventos, 4 tarefas concluídas e entregar em review com handoff atual para human-review. Os seis testes do quadro passaram, incluindo ordenação por dependências e ausência de aprovação final automática. Próximo passo: revisão crítica integrada e repetição da suíte.

### Etapa 10 • Auditoria integrada

Segunda rodada de revisão. A suíte anterior executou 52 testes com uma omissão de plataforma. Encontradas três lacunas de evidência: o oráculo aceitava chave JSON duplicada se o último valor estivesse correto, o relatório podia aceitar a combinação contraditória de “passou” com saída 1 em evidência com checksum consistente e o inventário era conferido principalmente contra ele mesmo. Corrigidos os três pontos, acrescentada proteção na leitura direta de fixtures do piloto e unificada a rejeição de opções ambíguas entre as CLIs. A impressão digital de um gate inclui o runtime. A consulta ao gate anterior à mudança retornou `stale` e código 1.

A repetição passou em 52 testes, com 1 omitido de 53 descobertos. Os sete YAMLs foram novamente lidos pelo parser local. Os templates por stack também podem compor o job de verificação da entrega manual. O quadro resolveu reserva, recuperação e triagem no piloto; agendamento distribuído, autenticação e runners continuam a cargo de ferramentas existentes. Limites de escala, confiança e custo de adoção entram no guia final. Próximo passo: verificar o quickstart numa cópia limpa do inventário e registrar entrega.

## Foundation v0.4

Objetivo autorizado: fechar o quickstart v0.3 e entregar validação offline da adoção, gates, quadro e contratos. Risco médio nas interfaces locais. Um executor, somente documentação, inventário, scripts, testes e cópias sintéticas nesta worktree. Parar a operação que exija rede, credencial, elevação, escrita externa, integração ou remoção de dados preexistentes.

Raiz e branch confirmadas; `git status --short --branch` inicialmente limpo. A etapa 10 anterior já tinha duas revisões; pendiam reprodução limpa e entrega (11). Antes da primeira edição, `python -I -B -m unittest discover -s tests -v` descobriu 53 casos em 10,391 s: 52 passaram, symlink real omitido. Aceitação: reproduzir quickstart sem estado local, medir detecção de mutantes, verificar recuperação e instalação repetida nos consumidores sintéticos, publicar a matriz local e distinguir verificações reais de mocks.


### Fechamento v0.3 e auditoria inicial

Cópia nova dos 65 arquivos do inventário, conferidos com `git ls-files`. Os quatro subcomandos, o piloto, policy, simulate e a suíte passaram na cópia. Simulação em 1,433 s, suíte em 10,026 s. README, quickstart e relatório registram a etapa 11. Testes antigos de concorrência usavam threads, o teste do perfil com chave duplicada tinha mais de um motivo para reprovar e os testes de CI buscavam substrings. O caso de symlink tentava criação real; a omissão por indisponibilidade precisa continuar visível. Próximo passo: controles dirigidos em cópias e regressões por comportamento.

### Mutação dirigida

Primeira execução de `python -I -B scripts/mutations.py`: 8 detectadas, JSON sobrevivente, escopo inconclusiva. O caso JSON anterior era inválido também pelo esquema; agora a única diferença no controle é a chave repetida. O caminho sintético não autorizado agora existe na fixture para observar a recusa antes da leitura. Cada mutante tem cópia nova e controle verde do mesmo teste; erros inesperados e timeouts são inconclusivos. Sondagem de symlink retornou WinError 1314. O teste agora distingue privilégio ausente de erros inesperados. A CLI também aceitou duas prioridades singulares e aplicou a última (2). Próximo passo: verificar regressões e contenção.

### Robustez, fronteiras e adoção

`test_gates.py` passou nos 10 casos após reproduzir em vermelho o envelope sem `attempt` que o relatório aceitava. A falha injetada durante o relatório deixou zero execuções persistidas; a repetição aprovou. Rejeitadas opções singulares repetidas na CLI, preservados defaults. `test_robustness.py` passou nos 10 casos, inclusive timeout real com escritor SQLite retido, três processos para uma vaga, reapresentação e recuperação atrasada. Na primeira rodada o pool multiprocessing recebeu WinError 5 no pipe nomeado. A segunda usou subprocessos finitos e marcadores na própria fixture. Os dez mutantes foram detectados após a melhoria dos dois controles.

`test_adoption.py` passou nos seis casos em 4,791 s. Quatro árvores consumidoras, repetição sem reescrita, retomada após interrupção, conflito de configuração, retirada reversível e backup ocupado. Executados Python, Node para JS e TS, parser HTML e compilador/runtime .NET locais sem restore. Próximo passo: testar os contratos de encaminhamento com handoff real e respostas sintéticas, registrar a matriz e repetir em instalação limpa.

### Contratos e revisão de simplicidade

`test_routing.py` passou nos três testes com pacote real e mock, cobrindo seleção local/remota, pausa, retomada, oráculo independente e sugestões limitadas ao catálogo. Sem transporte ou provedor conectado. As seis skills têm 20 linhas cada e 104–130 palavras; o prompt de nove linhas repetia três campos do handoff e agora remete ao pacote. Templates de CI passaram a exigir que os termos dos comandos de verificação estejam em linhas de execução do job correto. A segurança documenta prevenção, detecção e obrigações do ambiente. Próximo passo: medições sequenciais e verificação integral da entrega.

### Primeira verificação integral e correção de adoção

Worktree: 69 descobertos, 68 aprovados e 1 skip em 22,270 s; dez mutantes detectados. Diagnóstico 79/79. O quickstart passou na instalação limpa, mas dois casos de adoção JS aninhada falharam na suíte executada a partir dela. Reprodução direta mostrou FileNotFoundError no caminho de 260 caracteres para javascript.yml. O nome da pasta de estágio era maior que o do destino final. Encurtado para `.fnd-partial`; manter a mesma profundidade na repetição. Caminhos além do limite efetivo do host permanecem dependentes da plataforma.

### Verificação da ferramenta a partir do consumidor

Após encurtar o estágio, as duas suítes passaram: 68 aprovados e um skip em cada; a retirada preservou o banco na guarda. Executar também as mutações de dentro dessa instalação profunda revelou sete controles inconclusivos antes de aplicar os defeitos. A composição de duas fixtures de UUID longo resultava em até 285 caracteres para o journal SQLite. Reduzidos apenas os sufixos aleatórios dessas duas fixtures para 16 hexadecimais, preservando criação exclusiva, confinamento, carga e asserções. Repetir nas duas raízes.

### Entrega v0.4

Repetição final sequencial: ambiente 3/3, estrutura 73/73, segurança 3/3, diagnóstico 79/79. Suíte completa na worktree em 22,610 s e no kit instalado em 21,828 s; em cada raiz, 69 descobertos, 68 aprovados e um skip de symlink. Dez mutações detectadas nas duas raízes, zero sobreviventes e zero inconclusivas (9,819 s e 9,622 s incluindo inicialização). Gate pilot aprovou, fixtures retornou 1 como esperado, e a retirada deixou o consumidor vazio com o banco preservado na guarda. Testados a mesma profundidade e os mesmos oráculos após a correção dos comprimentos de caminho.

`git diff --check` passou; inventário confrontado com `git ls-files` e novos arquivos não ignorados nas pastas de distribuição. Links relativos e oito arquivos novos inspecionados. Relatório, comandos, limites e recomendações em `docs/validacao-v04.md`. Alterações locais prontas para revisão humana. Os resíduos históricos permanecem preservados.

## Auditoria independente da v0.4

Raiz e branch conferidas pelos dois comandos Git do AGENTS.md. A referência é `bf6420d`. O estado inicial continha 12 arquivos versionados modificados e oito novos. O objetivo é decidir a prontidão de adoção com evidência local independente. Critérios de conclusão incluem comparar o inventário, repetir o README e as mutações, conferir os controles e os contratos de CI, instalar e retirar uma distribuição limpa, reproduzir cada defeito corrigido e repetir as verificações afetadas.

Um executor nesta worktree, com até duas rodadas. O risco é médio para correções no kit e nos testes. Os caminhos de escrita abrangem este progresso, o relatório em docs, correções mínimas nos arquivos examinados e fixtures exclusivas da execução. Parar a operação que dependa de rede, credencial, privilégio adicional, dados preexistentes a remover, ativação ou execução hospedada. Próxima etapa é estabelecer a linha de base e confrontar os resultados com os contratos.

### Rodada 1 • evidência antes das correções

Os 65 caminhos de HEAD mais os oito novos coincidiram com os 73 do inventário. Os comandos do README retornaram 0, com 3/73/3 checks e 79 no agregado. Python 3.13.7 executou 69 testes em 22,267 s, com 68 aprovações e uma omissão do symlink real. O hard link passou. Os dez mutantes catalogados foram detectados. Um controle sem mudança sobreviveu e a âncora inexistente ficou inconclusiva.

Em cópia exclusiva, o instalador devolveu 0 com um template obrigatório vazio. Logo após, estrutura devolveu 1 para esse mesmo arquivo. Os dois testes de workflows passaram tanto com uma linha de typecheck substituída por texto impresso como com a referência ao ambiente de release ausente em memória. O parser YAML local leu os sete originais. Um mutante adicional que expirava o gate exatamente no segundo 3.600 sobreviveu. Próxima etapa é corrigir a instalação, os oráculos desses contratos e a instrução de CI, mantendo os YAMLs inativos.

O caso público de instalação com arquivo vazio passou após a correção, incluindo a retomada. O teste de frescor passou com as duas fronteiras inclusivas. Os três testes de workflows passaram com os originais, e cada variante de CI produziu uma falha de asserção. O README identifica os dois arquivos necessários por stack. O relatório de auditoria entrou no inventário. A segunda rodada é a verificação integral, com o quickstart executado dentro do consumidor sintético.

### Verificação externa e correções de encerramento

O operador reproduziu na worktree o diagnóstico 80/80, os três critérios do piloto, as duas políticas, 71 testes (70 aprovados e um skip de symlink) em 25,692 s, dez mutações detectadas e `git diff --check` sem saída. Esses resultados precedem as correções abaixo.

A revisão externa no PR #1 identificou dependências ausentes no hash de evidência e condições de CI que os contratos textuais não detectavam. O catálogo passou a incluir foundation, local, storage e inicialização do pacote; foram adicionadas regressões de invalidação de evidências e de condições de execução, incluindo variantes sintéticas com typecheck pulado e publicação sem dependência bem-sucedida. Os YAMLs permanecem inativos. Pendente: executar a suíte e as mutações sobre esta revisão, incluindo cópia instalada e controle negativo dos gates. A validação hospedada continua fora do escopo. Nenhuma execução de testes desta nova revisão é alegada aqui.

### Encerramento das verificações da revisão 1459651

O operador executou novamente a suíte na worktree (74 descobertos, 73 aprovados e um skip, 25,855 s) e no kit instalado em consumidor sintético (mesma contagem, 25,816 s). As dez mutações foram detectadas nas duas raízes; o diagnóstico do kit instalado retornou `ok: true`. Na simulação integrada da worktree, foram registradas quatro tarefas concluídas, uma em revisão, sete tentativas e 34 eventos, sem tarefas prontas. O gate negativo retornou código 1 e `approved: false`: policy, pilot e unit aprovados; Semgrep obrigatório e ESLint opcional reprovados conforme fixtures; JUnit e SonarQube opcionais aprovados. Estes resultados foram fornecidos pelo operador, não executados pelo revisor remoto.

A padronização Git foi adicionada por `.gitattributes`, com LF para texto e exceções CRLF para scripts .bat/.cmd. O arquivo integra o inventário e a asserção de cobertura correspondente, sem renormalização em massa ou alteração dos workflows. Pendente somente a regressão dessa alteração de inventário e a decisão humana de merge. A validação hospedada, as integrações reais e o symlink omitido permanecem fora do fechamento offline.

## Segurança de dependências e revisão independente — proposta

- O operador confirmou os padrões de npm e pip e o acionamento do Socket Firewall em downloads de pacotes conhecidos. A detecção de malware não foi exercitada. O wrapper não protege chamadas diretas nem garante a análise de artefatos em cache.
- Copilot: bloqueios de instalação direta testados com política administrativa, com confirmação humana para o Socket. Antigravity: regras por expressão regular validadas nos comandos testados; escrita no workspace pelo sandbox ainda falha. Codex: três decisões de regras verificadas, Socket localizado e pedido de autorização observado; conexão ao registry falhou no sandbox. Nenhum desses testes demonstra bloqueio universal de instalações indiretas. A aprovação humana é requisito explícito da política.
- Esta proposta inclui skill de segurança de dependências, regras de governança, revisão sem ancoragem na justificativa do executor e critérios de simplificação, com inventário atualizado. Não instala ferramentas nem ativa workflows; não altera os protótipos de fila ou roteamento. Pendentes: execução da suíte desta revisão, auditoria independente, integração real de ferramentas de análise de dependências e duplicação, validação negativa segura e configuração dos consumidores.
- Roadmap: avaliar Elephant-Goldfish com sessões independentes, limites de revisão e memória persistente; comparar harnesses (Codex/OpenCode e outros elegíveis) em tarefas e modelos equivalentes; avaliar sobreposição com Orca Bots; integrar análise de duplicação, fallbacks, código morto e viés de comentários a checks proporcionais ao risco. Retomar Orca Mobile após esta etapa.

### Revisão independente do PR #2 e correções

O operador executou na revisão 154f7db: diagnóstico verdadeiro, dois hashes verificados, 74 testes descobertos (73 aprovados e um skip, 27,848 s) e dez mutações detectadas. O Goldfish avaliou o diff antes de ler PROGRESS.md, confirmou o inventário e relatou 13 testes compatíveis com leitura. Identificou seis lacunas: aprovação de dependências em CI desvinculada da revisão executada (alta); interpretação permissiva de contorno, resolução de lockfile sem controles explícitos e ancoragem pelo handoff (médias); cobertura limitada dos hashes e generalização de gates de complexidade (baixas).

As correções estabelecem precondição de CI vinculada à revisão e aplicada antes da instalação, inclusive na análise; separam autorização de resolução da autorização de instalação e exigem controle em ambas; tornam inequívoca a parada diante de bloqueio; orientam o coordenador a selecionar a entrada inicial; explicitam a integridade limitada e a adoção de revisão aprovada; condicionam novos detectores a cobertura adicional demonstrada. O esquema de handoff, inventário e YAMLs permanecem inalterados. Nenhum gate de CI efetivo foi implementado. Pendente: regressão e revisão focal das correções nesta nova revisão, antes do merge.

### Revisão focal de 37645fb

O revisor independente classificou cinco achados como resolvidos e o terceiro como parcialmente resolvido: faltava conferir alterações produzidas durante a instalação antes de executar testes. Relatou policy, cinco testes de contrato de workflows e diff sem erros, sem executar a suíte integral, adoção ou CI hospedado. O passo 6 da skill passa a exigir instalação restrita ao conjunto aprovado, conferência pós-instalação dos arquivos e versões instaladas e interrupção antes de auditoria, build ou testes em caso de falha ou divergência. A regressão e a aprovação desta correção permanecem pendentes.

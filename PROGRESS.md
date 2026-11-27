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

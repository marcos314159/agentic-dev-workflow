# Governança e resposta a incidentes

## Decisão antes da tarefa

| Risco | Exemplos | Ação |
| --- | --- | --- |
| Baixo | Documentação pública, fixture sintética, teste local | O responsável pode executar dentro do escopo já autorizado. |
| Médio | Mudança de interface, lógica compartilhada, template inativo de CI | Registrar impacto, teste de regressão e recuperação. Pedir revisão independente antes da integração. |
| Alto | Autenticação, permissões, acesso a dados de clientes, segredo, dependência externa, workflow ativo ou runner | Exigir decisão humana antes de acessar o recurso ou executar a alteração. |
| Crítico | Produção, exclusão, histórico Git reescrito, publicação, transferência de dados | Interromper. Exigir autorização humana específica para alvo, ação, janela e recuperação. |

O maior impacto determina o risco. A permissão para implementar uma tarefa termina no limite acordado. Push, merge, ativação de pipeline, publicação e deploy sempre passam por aprovação humana.

## Isolamento e dados

- Atribua uma branch e worktree exclusivas a cada executor autorizado. O coordenador delimita arquivos e dependências antes de distribuir tarefas. Reconcilie resultados por revisão humana. Worktrees compartilham objetos, refs e configuração Git. Isolamento de acesso requer sandbox ou conta separada.
- Comece com um executor em máquinas de 16 GB. Divida tarefas independentes quando houver autorização e memória disponível. Interrompa novas tarefas diante de paginação ou contenção.
- Conceda leitura e escrita apenas no escopo necessário. Habilite rede, ferramentas externas e tokens por tarefa, com escopo mínimo e validade curta, mediante aprovação. Em CI use runners efêmeros e permissões por job.
- Use exemplos sintéticos. Mantenha segredos em cofre aprovado e dados de clientes em ambiente autorizado. Agentes remotos recebem somente o contexto autorizado e sanitizado. Evite dumps de ambiente, configuração Git completa, logs brutos, diffs de dados e transcrições.
- Descreva falhas com identificadores estáveis e resultados. Diante de possível exposição, evite copiar a ocorrência para chats, issues ou relatórios.

## Dependências e cadeia de suprimentos

- A proposta de nova dependência, atualização, alteração de lockfile ou instalação é de risco alto. Confirme necessidade, identidade exata, versão, origem, scripts, vulnerabilidades, escopo de rede e evidências disponíveis sobre transitivas antes de solicitar autorização humana. Quando a resolução for necessária para completar a evidência, autorize somente a produção controlada de um candidato, sem instalação ou execução de código de dependências, e revise-o antes de autorizar a instalação. Use a skill de segurança de dependências. Uma dependência existente não tem autorização perpétua para atualização.
- Para resoluções externas e instalações locais autorizadas com npm ou pip, use Socket Firewall (`sfw`) e a política de versões, scripts e integridade do consumidor. Se a ferramenta estiver indisponível, a análise for inconclusiva ou houver alerta relevante, pare e encaminhe ao operador; não instale por outro caminho. Exceções e outros gerenciadores exigem decisão humana específica e controle equivalente verificado.
- Não desabilite sandbox, proxy, TLS, filtros, scripts bloqueados ou regras de aprovação para concluir uma instalação. Não use executores de pacotes, scripts auxiliares, URLs alternativas ou outro agente para contornar bloqueios. Uma aprovação assistida por IA não substitui a autorização humana exigida.
- Socket, regras de comandos, configurações de gerenciador e arquivos Markdown são camadas complementares, não isolamento inviolável. Bloqueio de rede, menor privilégio, cache confiável, ausência de segredos e revisão do lockfile continuam necessários. Não presuma que um pacote sem alerta seja seguro.
- Em CI, só habilite resolução ou instalação automática quando o controle confiável do consumidor, não contornável pelo PR, verificar antes da operação que a aprovação cobre o conjunto de arquivos da revisão efetivamente executada, incluindo o lock da análise, conforme o contrato em `docs/ci.md`. A revisão inicial do workflow ou aprovação apenas para merge não basta. Não exponha credenciais a código ou dependências de PR. Os templates atuais são inativos e não implementam um firewall de pacotes.

## Revisão independente e simplicidade

Para alterações médias ou superiores, o revisor deve receber uma sessão independente quando disponível, com objetivo, critérios, revisão exata e fontes necessárias. O coordenador envia inicialmente apenas objetivo, critérios, revisão exata e fontes necessárias, sem notas de decisão e progresso que contenham a defesa do executor (ver `docs/contexto.md`). Faça a primeira avaliação antes de ler justificativas do executor; consulte decisões anteriores depois para confirmar requisitos, não para substituir evidência. Registre limitações se a independência não puder ser obtida. Não use esse procedimento como autorização para enviar código a outro provedor.

Verifique duplicação literal e semântica, fallback sem cenário comprovado, tratamento de exceção que mascara falha, código morto e abstração prematura. Preserve invariantes, verificações de segurança em fronteiras distintas e recuperação exigida por contrato. Não remova controle apenas para reduzir linhas; peça teste de equivalência e correção mínima.

## Interrupção, recuperação e incidente

1. Ao sair do escopo, detectar arquivo sensível, falha de isolamento ou ação externa imprevista, interrompa o comando local com Ctrl+C. Suspenda novas tarefas e encaminhe o evento ao responsável.
2. Registre etapa, horário, escopo, identificador da verificação e efeitos conhecidos, sem valores de credenciais, nomes de clientes ou caminhos pessoais. Preserve evidência em canal restrito conforme orientação do responsável.
3. O responsável identifica destinos, revoga acessos e coordena rotação de segredos e notificação do cliente pelo canal acordado. Exclusão de histórico ou reversão em produção exige decisão específica.
4. Na retomada, leia o progresso, confirme branch e alterações pendentes. Preserve trabalho alheio. Reproduza a falha com fixture sintética, aplique a correção mínima e repita a verificação. Para risco alto ou crítico, aguarde liberação humana registrada.

## Alcance dos controles

A CLI aplica confinamento do alvo, rejeição de links nos caminhos inspecionados, saída de diagnóstico com campos predefinidos e verificações locais descritas no README. A localização dos templates os mantém inativos. O arquivo de ignore reduz inclusões acidentais pelo Git e permite exceções operacionais como adição forçada.

Execute os checks em uma worktree sob controle do operador. As inspeções por caminho pressupõem que outro processo não substitua diretórios durante a leitura. O modo isolado do Python reduz a influência do ambiente na importação de módulos. O sandbox do executor controla o acesso efetivo ao sistema.

Aprovação humana, segregação entre agentes, proteção de branches/tags, revisores de ambientes, cofre e retenção de dados dependem do ambiente consumidor. O operador deve configurá-los e verificá-los antes de habilitar integrações. Os checks locais não consultam o provedor Git nem certificam ausência de segredos.

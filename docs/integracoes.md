# Contratos locais de integração

`workflowlib.routing` consome um pacote produzido localmente por `context.handoff`. O chamador confere todas as páginas, monta o contexto autorizado e escolhe o destinatário. Após receber uma resposta, consulta novamente a mesma tarefa. `route` e `assess` são funções puras. O transporte, identidade, autorização de envio e mudanças de estado ficam com o operador.

| Consumidor futuro | Entrada e retorno no contrato local |
| --- | --- |
| Orca Bots e delegação entre agentes | Uma reserva vigente, destinatário, tentativa e manifesto. O coordenador consulta `route(packet, complexity, risk)` com a classificação acordada. `refresh` exige pacote corrente e final da paginação. |
| Ollama e OpenCode | Para tarefa simples e de baixo risco com critério objetivo e arquivos delimitados, `local` indica elegibilidade. Ollama pode produzir a resposta do modelo, OpenCode pode agir como executor local autorizado. |
| Provedor remoto e revisor mais capaz | Mudança entre componentes, raciocínio complexo ou risco médio gera `remote-review`. Risco alto/crítico gera `human`. A decisão é uma indicação para o coordenador. Enviar conteúdo exige autorização própria. |
| Limite de utilização e troca de provedor | Resposta `limit` com lista vazia devolve `paused`. Guardar cursor, suspender novas reservas e revalidar a tentativa antes de retomar. Se a responsabilidade mudar, recuperar a tarefa, reservar nova tentativa e gerar outro handoff. |
| Context7 | Sugestão JSON com um único campo `ref`, ID de documento e versão já autorizados. |
| Graphify | Mesmo formato com caminho já selecionado. Uma descoberta nova exige revisão do manifesto. |
| OpenViking | Mesmo formato com ID de pacote/revisão já autorizado. |
| Revisor externo de código | Mesmo formato com ID de critério da revisão. O parecer orienta a revisão humana. |
| Semgrep | `adapters.analyze("semgrep", bytes)` consome a fixture com arrays de resultados e erros. Erro de análise bloqueia; achado obrigatório impede aprovação no perfil fixtures. |

A resposta de trabalho é JSON UTF-8 de até 16 KiB. Copia exatamente os campos `schema, task, attempt, to, revision, cursor` do pacote. Acrescenta `status` (`ready` ou `limit`) e `criteria` (IDs em ordem alfabética, sem repetições). A validação exige a mesma vinculação e a saída de um oráculo **independente** que o operador fornece como mapa de ID para booleano. O mapa nunca vem da resposta do provedor. Exemplo de oráculo é `pilot.verify.check()` para AC-01 a AC-03.

`verified` permite propor a submissão à revisão. Dados malformados, critério ausente ou oráculo reprovado devolvem `review` e encaminham a decisão a um revisor mais capaz autorizado. Tentativa ou contexto desatualizado exige `refresh`. O gate exigido pela tarefa e a aprovação final mantêm seus próprios controles. As referências consultivas usam `reference(provider, bytes, approved)` com catálogo local e limite de 4 KiB.

Reprodução: `python -I -B -m unittest discover -s tests -p test_routing.py -v`. Os testes conectam um handoff SQLite real a um mock em memória e exercitam interrupção, retomada, troca de tentativa, rejeição e seleção de referências. A compatibilidade com protocolos e versões reais dos fornecedores continua pendente.

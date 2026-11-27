# Decisões arquiteturais da v0.1

| Escolha | Motivo e consequência |
| --- | --- |
| Uma CLI Python com subcomandos e testes unittest | Compartilha inventário e regras entre verificações e relatório. Roda no PowerShell sem módulos adicionais. A presença de Python é requisito para iniciar. |
| Inventário explícito de arquivos | Dá uma definição testável à distribuição. Novos componentes obrigatórios exigem atualização deliberada. |
| Diagnóstico local com campos permitidos | Conserva evidências comparáveis sem caminhos pessoais, dados do ambiente ou mensagens de exceção. A investigação detalhada fica com o operador autorizado. |
| Markdown e SKILL.md autocontidos | Codex, Copilot, Antigravity e Orca podem receber o caminho do material como contexto. Descoberta automática e aplicação de instruções variam por adaptador. |
| Templates GitHub Actions distribuídos fora da pasta ativa | O consumidor escolhe quando adotar CI e entrega. A fundação roda e pode ser verificada offline. |
| Coordenação por especificação, critérios de aceitação e relatório | Reduz repetição de contexto e permite retomada. O consumidor decide quando precisa de um orquestrador. |

Uma tarefa percorre especificação, issue, implementação, verificação e revisão. O relatório registra a correspondência entre critério e evidência. O responsável humano decide a integração segundo o risco.

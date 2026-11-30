# Fronteiras de confiança

| Entrada | Controle determinístico | Condição de confiança |
| --- | --- | --- |
| Descrição de tarefa e critério | Texto limitado, parâmetros SQL, projeção de campos nos relatórios. O gerenciador nunca interpreta texto como comando. | Um agente futuro pode obedecer a instruções embutidas em texto livre. O adaptador precisa tratá-lo como dados. |
| Seleção de arquivo | Lista de caminhos exatos no código, inspeção de cada diretório, rejeição de links/reparse points e de arquivo com múltiplos hard links. Leitura limitada em bytes. | O operador controla a raiz, seus ancestrais e alterações concorrentes. Um processo hostil com escrita simultânea exige isolamento de SO. |
| Perfil de verificação | JSON com campos, nomes de checks e tipos fechados. Checks mínimos obrigatórios definidos no código. | O código instalado e o interpretador fazem parte da base confiável. |
| Política de segurança | `workflow.py policy` compara SHA-256 de AGENTS e governança com a referência local, normalizando CRLF. A CLI exige a conferência antes de completar ou simular. | Quem puder editar também o verificador pode mudar a referência. Uma mudança legítima exige revisão dos dois lados. |
| Quadro SQLite | Transações, limites, vínculo com a tentativa, integridade referencial, validação de esquema, último evento e cobertura de critérios ao reabrir. | O arquivo é de um operador local confiável. Alterações coerentes em banco e histórico podem escapar à detecção. O nome do worker é um identificador, sem autenticação. |
| Aprovação | Submissão exige todos os IDs da tarefa e conclusão exige revisão da tentativa vigente. | O operador atesta os critérios manuais. Um conjunto de IDs declarado pelo worker, isoladamente, não prova a qualidade do código nem a identidade do revisor. |

O check `workflow.py policy` cobre apenas `AGENTS.md` e `docs/governanca.md`. A presença da skill `seguranca-dependencias` no inventário não comprova a integridade de seu conteúdo nem a aprovação humana. Antes da adoção e de qualquer atualização, o operador deve identificar a revisão Git aprovada da distribuição e conferir os arquivos do kit contra ela, inclusive a skill, conforme `docs/quickstart.md`. O resultado do verificador local não substitui essa conferência independente.

Use somente IDs e textos sintéticos ou previamente autorizados. O SQLite guarda títulos e descrições em claro. A projeção das saídas reduz divulgação acidental, mas um identificador pode conter informação privada. O diagnóstico legado só examina indicadores de nome na raiz. O sandbox, os controles de acesso, o armazenamento de segredos e a aprovação de publicação pertencem ao ambiente consumidor.

## Revisão v0.4

| Fronteira | Prevenção no código | Detecção e premissas |
| --- | --- | --- |
| Arquivos da distribuição e adoção | Inventário fechado, leitura limitada, checagem de diretórios, reparse e número de links antes da cópia. Instalação em namespace próprio e retirada por renomeação. | A conferência acusa arquivo divergente ou instalação sem marcador. A operação exige controle exclusivo dos caminhos e das raízes pelo operador. O marcador identifica o layout local. |
| Execução e configuração | O gate escolhe argumentos fixos, executa Python isolado sem shell e passa ambiente mínimo. SQL de conteúdo usa parâmetros. O perfil aceita checks conhecidos e preserva os obrigatórios. | Hash dos programas e políticas detecta mudança relativa à referência local. O ambiente hospedeiro impõe restrições de rede, arquivos e processos. Um processo filho herda os direitos efetivos do executor. |
| Evidência e registros | Esquema fechado do envelope, tipos, validade, tentativa e critérios. Comandos de resultado só projetam campos definidos. | Relatório recalculado, checksums e eventos detectam inconsistências. Quem consegue reescrever implementação, banco e referências pode produzir evidência coerente falsa. Identidade e autenticação precisam ser fornecidas externamente. |
| Relatórios e prompts | A saída operacional omite texto livre e stdout/stderr brutos de checks. O handoff seleciona arquivos e limita cada página. | O handoff contém textos e identificadores em claro. A decisão de compartilhar exige classificação humana. Uma instrução em Markdown depende da obediência do agente. |
| Modelos, ferramentas e CI | O contrato local limita tamanho, vínculo e campos das respostas. Os exemplos de workflow ficam em templates. | O adaptador recebe o oráculo de fonte independente. Revisão humana, sandbox, controle de acesso, proteções do provedor e identidade de revisores exigem configuração operacional. |

Na plataforma de referência, o hard link foi exercitado sobre arquivo sintético. Symlink real exigiu privilégio ausente (WinError 1314). O teste específico de reparse em pai e folha simula metadados; o caso de symlink continua disponível em plataformas compatíveis. O diagnóstico estrutural legado usa metadados; a verificação de múltiplos hard links ocorre nos caminhos que o quadro, o piloto e o instalador abrem para ler conteúdo.

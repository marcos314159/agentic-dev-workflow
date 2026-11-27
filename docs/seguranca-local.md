# Fronteiras de confiança

| Entrada | Controle determinístico | Condição de confiança |
| --- | --- | --- |
| Descrição de tarefa e critério | Texto limitado, parâmetros SQL, projeção de campos nos relatórios. O gerenciador nunca interpreta texto como comando. | Um agente futuro pode obedecer a instruções embutidas em texto livre. O adaptador precisa tratá-lo como dados. |
| Seleção de arquivo | Lista de caminhos exatos no código, inspeção de cada diretório, rejeição de links/reparse points e de arquivo com múltiplos hard links. Leitura limitada em bytes. | O operador controla a raiz, seus ancestrais e alterações concorrentes. Um processo hostil com escrita simultânea exige isolamento de SO. |
| Perfil de verificação | JSON com campos, nomes de checks e tipos fechados. Checks mínimos obrigatórios definidos no código. | O código instalado e o interpretador fazem parte da base confiável. |
| Política de segurança | `workflow.py policy` compara SHA-256 de AGENTS e governança com a referência local, normalizando CRLF. A CLI exige a conferência antes de completar ou simular. | Quem puder editar também o verificador pode mudar a referência. Uma mudança legítima exige revisão dos dois lados. |
| Quadro SQLite | Transações, limites, vínculo com a tentativa, integridade referencial, validação de esquema, último evento e cobertura de critérios ao reabrir. | O arquivo é de um operador local confiável. Alterações coerentes em banco e histórico podem escapar à detecção. O nome do worker é um identificador, sem autenticação. |
| Aprovação | Submissão exige todos os IDs da tarefa e conclusão exige revisão da tentativa vigente. | O operador atesta os critérios manuais. Um conjunto de IDs declarado pelo worker, isoladamente, não prova a qualidade do código nem a identidade do revisor. |

Use somente IDs e textos sintéticos ou previamente autorizados. O SQLite guarda títulos e descrições em claro. A projeção das saídas reduz divulgação acidental, mas um identificador pode conter informação privada. O diagnóstico legado só examina indicadores de nome na raiz. O sandbox, os controles de acesso, o armazenamento de segredos e a aprovação de publicação pertencem ao ambiente consumidor.

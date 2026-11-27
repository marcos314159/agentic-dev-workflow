# Instruções para desenvolver esta fundação

1. Confirme a raiz e a branch com `git rev-parse --show-toplevel` e `git status --short --branch`. Preserve alterações existentes. Trabalhe na worktree e na tarefa autorizadas.
2. Leia o README, a especificação ou issue e a política em `docs/governanca.md`. Registre objetivo, critérios verificáveis, risco, caminhos permitidos e condições de parada. Em caso de dúvida material sobre autorização, pare antes da ação.
3. Use uma tarefa por vez nesta worktree. Paralelismo só com autorização, worktrees distintas e responsáveis definidos. Comece com um executor. Evite indexar o projeto inteiro ou compartilhar transcrições.
4. Prefira Python padrão, arquivos pequenos e comandos locais com duração limitada. Preserve a interface pública e os códigos de saída. Ao alterar a estrutura obrigatória, atualize o inventário do validador e os testes.
5. Execute os comandos de verificação do README. Inspecione arquivos novos e diferenças versionadas dentro do escopo. Registre comandos, resultados, limitações e próximo passo em `PROGRESS.md` após cada etapa relevante.
6. Mantenha as skills autocontidas e os exemplos de CI/CD em `templates/workflows/`. Ativação, publicação, merge e deploy exigem autorização específica. Nunca inclua dados reais de clientes em fixtures, exemplos ou relatórios.

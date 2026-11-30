# Instruções do projeto consumidor

Preencha antes da adoção e coloque este arquivo na raiz do projeto.

- Objetivo e stack suportada — [descrição e versões].
- Escopo de escrita e dados autorizados — [diretórios e classificação]. Use dados sintéticos em exemplos.
- Comandos locais — configurar [comando aprovado], testar [comando], verificar [comando]. Indique duração máxima esperada.
- Convenções e interfaces estáveis — [referências locais].
- Fluxo de trabalho — ler especificação, confirmar critério de aceitação, implementar a menor mudança, anexar evidência sanitizada e revisar.
- Isolamento — [worktree, branch, executor e limites de rede]. Compartilhar somente o contexto necessário.
- Aprovação — [responsável e canal]. Pare antes de mexer em dados restritos, permissões, automação ativa ou produção.
- Recuperação — [como interromper, registrar progresso e retomar].
- Dependências — indique o caminho da skill `seguranca-dependencias`, registry, política de idade e integridade, comandos de instalação aprovados, Socket Firewall ou controle equivalente e responsável pela autorização. Instalação ou resolução externa exige autorização humana específica e os controles previstos na política. Diante de bloqueio, interrompa e encaminhe ao responsável; não contorne o controle. Uma exceção exige nova decisão humana específica e controle equivalente previamente verificado.
- Revisão — indique as skills de revisão e simplificação; verifique duplicações, fallbacks, complexidade e comentários sem evidência. Para mudanças de risco médio ou superior, prefira sessão independente com critérios e fontes relevantes, sem a defesa inicial do executor.

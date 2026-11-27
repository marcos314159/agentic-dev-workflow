# Quality gates locais

O catálogo fechado em `workflowlib/gates.py` autoriza a conferência das políticas e dois processos Python isolados. O verificador do piloto confere os três critérios pela CLI. O segundo processo executa o módulo de testes do piloto e exige contagem positiva de pelo menos quatro testes e conclusão bem-sucedida. Há timeout, argumentos fixos e ambiente mínimo. Antes de chamar um processo, o runner confere os arquivos executáveis revisados por SHA-256. Uma alteração nesses arquivos requer revisão e atualização explícita da referência.

Os perfis ficam em `templates/gates/`. `pilot` exige os três checks locais. `fixtures` acrescenta entradas sintéticas. A referência Semgrep contém um achado obrigatório médio, o ESLint contém um erro opcional alto, JUnit contém dois casos e SonarQube contém uma condição OK. O resultado esperado desse perfil é código 1. Os leitores aceitam apenas os subconjuntos demonstrados pelas fixtures. Um erro de parsing ou relatório incompleto reprova o check.

```powershell
python -I -B scripts/workflow.py --space auditoria init
$gate = python -I -B scripts/workflow.py --space auditoria gate | ConvertFrom-Json
python -I -B scripts/workflow.py --space auditoria gate-report $gate.result.id --format markdown
python -I -B scripts/workflow.py --space auditoria gate --profile fixtures --format markdown
```

Cada execução recebe ID próprio. O banco conserva versão, perfil, tarefa e tentativa quando vinculadas, instante, checks, códigos de saída, durações e hashes das entradas e saídas. O JSON contém esses campos, o Markdown apresenta a decisão e a tabela de resultados. Para exportar, direcione o formato desejado a um arquivo novo com `Out-File -Encoding utf8 -NoClobber`. Ambos devolvem 1 ao bloquear. O texto bruto de stdout, stderr e achados fica fora do relatório.

`gate-report` e a conclusão de tarefa recalculam a decisão. Ausência de evidência obrigatória, erro, timeout, hash divergente ou idade superior a uma hora impedem aprovação. Relógio no futuro também invalida a evidência. Somente o último gate da mesma tarefa, perfil e tentativa em revisão é elegível. Um gate avulso serve para diagnóstico. Para exigir o gate, use `add ... --gate pilot`, depois `submit`, `gate --task ID --attempt N` e `complete ID N`. Tarefas manuais usam a atestação dos critérios pelo operador.

O checksum local detecta inconsistência acidental. Acesso de escrita coordenada ao verificador, ao código executado e ao banco permite falsificação. A checagem de idade exige relógio confiável. Para produção, a proveniência de ferramentas reais e a identidade do executor devem vir do runner e das proteções do provedor.

A impressão digital dos checks inclui os módulos locais de inspeção de arquivos e armazenamento, além do catálogo, dos parsers e da política. Mudanças nesses módulos invalidam evidências anteriores. Esse controle detecta alterações da base de validação, mas não autentica código nem substitui o isolamento do executor.

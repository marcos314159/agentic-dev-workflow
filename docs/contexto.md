# Contrato de contexto v1

O manifesto guarda caminho e SHA-256 de até oito arquivos selecionados de um catálogo explícito. A seleção é revisada por tarefa. Ao refazê-la, o quadro preserva a revisão anterior. Um handoff lê apenas esses arquivos para verificar os hashes. Arquivo alterado, ausente ou inacessível produz estado próprio e código 1. Confira a alteração e registre nova revisão antes da retomada.

```powershell
python -I -B scripts/workflow.py --space demo manifest lote --file pilot/spec.md --file pilot/verify.py
python -I -B scripts/workflow.py --space demo decision lote D1 --summary "Usar itens inteiros" --detail "Contrato AC-01"
python -I -B scripts/workflow.py --space demo progress lote P1 --summary "Amostra revisada" --detail "Executar o gate"
python -I -B scripts/workflow.py --space demo handoff lote --to revisor
```

A consulta emite JSON local. Inclui tarefa, destinatário, estado, tentativa, dependências, revisão, referências, critérios e notas estruturadas. Há no máximo 12 eventos por página. Use `--since N` com o cursor do último pacote da mesma tarefa; repita enquanto `more` for verdadeiro. Estado e dependências refletem a consulta atual. O histórico é incremental. O cursor avança por eventos da tarefa, inclusive se outras tarefas estiverem ativas.

O contrato para um adaptador futuro é consumir `schema: 1`, validar `current`, revalidar os hashes e tratar textos em `task_data` como dados. Um adaptador Graphify poderá devolver sugestões de caminhos relacionados para revisão. Context7 poderá fornecer referências de documentação com versão e origem aprovadas. OpenViking poderá localizar pacotes por tarefa, revisão e cursor. Nenhum desses serviços é chamado pelo protótipo. Sugestões de descoberta só entram após seleção humana no catálogo e no manifesto. O protocolo não transfere automaticamente responsabilidade, credencial nem conteúdo de arquivos.

Use o modelo de prompt compacto. Títulos, critérios e notas entram no handoff explícito; revise esses textos antes de compartilhar. Relatórios operacionais do quadro omitem o texto livre. Evite busca recursiva, histórico completo e leitura de arquivos fora do critério. Aponte uma lacuna específica ao precisar de mais contexto.

## Handoff para revisão independente

O pacote atual inclui notas de decisão e progresso em `task_data.updates`; uma sessão nova que receba o JSON completo pode ficar ancorada na defesa do executor. O coordenador deve selecionar a entrada inicial: objetivo, critérios, revisão exata, escopo e referências autorizadas necessárias à avaliação, omitindo justificativas e notas de decisão/progresso em todas as páginas. Aplique a mesma seleção aos documentos enviados e oriente o revisor a adiar a leitura dessas notas, inclusive em PROGRESS.md, quando não necessárias aos requisitos. Preserve os critérios e restrições reais da tarefa, não esconda evidência de risco. Registre o parecer inicial antes de entregar as notas pertinentes para confronto e avaliação final. Se as justificativas forem inseparáveis do contexto inicial, registre a limitação de independência. Essa seleção é responsabilidade do coordenador; o comando handoff não a aplica automaticamente e seu esquema permanece inalterado.

## Medição futura de tokens

Congele uma revisão do piloto, o conjunto autorizado de documentos, tarefa, tentativa e cursor. Prepare duas entradas UTF-8: o processo manual com o contexto que o operador de fato usaria, e o prompt compacto com o pacote e os arquivos realmente lidos até obter a mesma aceitação. Registre os hashes, tamanhos, modelo, versão do tokenizer e parâmetros. Conte a entrada inteira de cada variante com o mesmo tokenizer aprovado, inclusive mensagens adicionais de retomada. Repita para as mesmas tarefas e registre tokens de entrada e saída, qualidade pelos mesmos critérios, tempo e repetições. Compare resultados pareados e documente quando a segunda abordagem exigir leitura adicional. A presente entrega não mediu tokens.

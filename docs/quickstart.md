# Primeira execução offline

Na raiz do kit, use Python 3.9+ e um diretório sob controle do operador. A verificação de ambiente também procura Git e PowerShell no PATH.

```powershell
python -I -B scripts/foundation.py diagnostico
python -I -B pilot/verify.py
python -I -B scripts/workflow.py policy
python -I -B scripts/workflow.py --space primeiro simulate
python -I -B scripts/workflow.py --space primeiro report
python -I -B -m unittest discover -s tests -v
```

Os três critérios do piloto devem ser verdadeiros. A simulação exige um nome de espaço novo e termina com 4 tarefas concluídas, 1 em revisão, 7 tentativas e 34 eventos. Para consultar novamente, use `report` com o mesmo nome. O gate sintético documentado em [gates](gates.md) tem falha obrigatória esperada.

O inventário de distribuição está em `scripts/foundation.py` (`REQUIRED`). `git ls-files` mostra os caminhos versionados e `git status --short` identifica mudanças locais e novos arquivos candidatos. O consumidor recebe somente o inventário. Bancos em `.foundation-local/`, `diagnostico.json`, caches e resíduos de testes são estado local. Um checkout da revisão anterior ainda contém a versão anterior do kit.

Consulte [a matriz de verificação](validacao-v04.md) para reproduzir a auditoria e [os limites de confiança](seguranca-local.md) antes de usar resultados de terceiros.

## Instalar e retirar

Abra o PowerShell na pasta autorizada que contém o consumidor. No exemplo, `kit-fonte` contém a distribuição, `app` é o projeto existente e `guarda` é uma pasta de backup existente no mesmo volume, fora de `app`. Use um operador por projeto durante instalação e retirada.

```powershell
python -I -B kit-fonte/scripts/adopt.py install app
python -I -B app/foundation-kit/scripts/foundation.py diagnostico
python -I -B kit-fonte/scripts/adopt.py install app
python -I -B kit-fonte/scripts/adopt.py remove app guarda
```

A primeira execução copia o inventário para `app/.fnd-partial` e publica `app/foundation-kit` por renomeação. No agente do consumidor, indique explicitamente o AGENTS.md do **projeto** e a skill escolhida no kit. A política interna da distribuição rege o seu próprio código. A saída sinaliza política e workflows preexistentes do consumidor. A configuração desses arquivos continua sob responsabilidade do projeto.

Use a mesma revisão de origem para retomar uma cópia parcial identificada. A segunda instalação confere os bytes e preserva os horários de modificação. Um caminho ocupado sem marcador, caminhos ligados, arquivo alterado no inventário ou backup ocupado causam código 1. Uma interrupção antes de gravar o marcador exige inspecionar a pasta parcial antes de tentar novamente. Uma atualização que conflite com alterações locais exige conciliação humana.

Se um arquivo obrigatório da origem estiver vazio, a instalação devolve 1. Restaure a origem íntegra da mesma revisão e repita o comando para concluir a cópia parcial. O diagnóstico estrutural também verifica o tamanho dos arquivos. A revisão da procedência da distribuição cabe ao operador. Antes de adotar ou atualizar, identifique e registre o commit aprovado por revisão humana, confirme que a origem corresponde a esse commit sem alterações nos arquivos do inventário e confira os bytes da cópia instalada contra a origem aprovada (a reinstalação com a mesma origem faz a comparação). Inclua a skill `seguranca-dependencias` nessa conferência. `workflow.py policy` compara somente AGENTS.md e docs/governanca.md com hashes locais; não certifica a revisão nem o conteúdo de outras skills. Se houver divergência ou faltar aprovação, interrompa a adoção e encaminhe ao responsável.

A retirada move o kit identificado, inclusive seu SQLite e arquivos adicionados pelo operador, para `guarda/foundation-kit`. Uma nova retirada devolve `absent`. Para verificar sem afetar um projeto real, use `python -I -B -m unittest discover -s tests -p test_adoption.py -v` na distribuição.

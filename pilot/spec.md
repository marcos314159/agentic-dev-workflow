# Piloto de reposição de estoque

Um almoxarifado fictício precisa saber quais itens repor. A entrada da CLI é uma lista JSON em UTF-8, recebida pela entrada padrão. Cada linha contém exatamente `item` (letra A–Z seguida de até 15 letras A–Z ou dígitos), `stock` e `minimum` (inteiros de 0 a 10000). A lista admite até 100 itens distintos e a entrada inteira até 16384 bytes.

| Critério | Entrada ou condição | Resultado exigido |
| --- | --- | --- |
| AC-01 | Estoque inferior ao mínimo | Devolver a diferença positiva por item, ordenada pelo identificador. |
| AC-02 | Identificador repetido, tipo incorreto ou entrada fora do contrato | Encerrar com 2 e somente o erro público `invalid_input`. |
| AC-03 | Estoque igual ou superior ao mínimo, inclusive lista vazia | Omitir esses itens. Repetir a entrada produz a mesma lista e código 0. |

| Tarefa | Depende de | Aceitação | Artefato e responsável no piloto |
| --- | --- | --- | --- |
| contrato | — | Três critérios com oráculos definidos | Este documento, planejador simulado |
| calculo | contrato | AC-01 e AC-03 em função pura | `stock.py`, implementador simulado |
| amostras | contrato | Casos públicos válido e inválido | `fixtures/`, verificador simulado |
| verificar | calculo, amostras | Três critérios pelo processo da CLI | `verify.py` e testes, revisor simulado |
| entregar | verificar | Evidência e risco disponíveis para decisão | `delivery.md`, responsável humano pela integração |

Escopo do piloto em `pilot/` e `tests/test_pilot.py`. Risco baixo, somente dados sintéticos. O processo termina na preparação local do PR. Para retomar, reproduza os testes e a verificação antes de revisar a entrega.

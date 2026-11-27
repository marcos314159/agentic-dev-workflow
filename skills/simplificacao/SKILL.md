---
name: simplificacao
description: Reduzir complexidade de uma alteração preservando contratos e evidência de comportamento.
---

# Simplificação de código

## Entrada

Trecho delimitado, comportamento esperado e verificação de referência.

## Procedimento

1. Identifique duplicação, ramificações redundantes ou abstrações sem uso atual. Confirme quem usa cada interface.
2. Escolha a menor simplificação com benefício concreto. Evite combinar refatoração local e mudança de comportamento.
3. Repita a mesma verificação antes e depois, incluindo falhas. Compare as saídas e preserve a legibilidade.

## Saída e condição de parada

Mudança localizada com justificativa e evidência de equivalência. Encerre se a simplificação exigir novo requisito ou perder cobertura.

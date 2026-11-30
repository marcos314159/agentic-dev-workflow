---
name: simplificacao
description: Reduzir complexidade de uma alteração preservando contratos e evidência de comportamento.
---

# Simplificação de código

## Entrada

Trecho delimitado, comportamento esperado e verificação de referência.

## Procedimento

1. Identifique duplicação literal e semântica, regras paralelas, código morto, ramificações redundantes ou abstrações sem uso atual. Confirme quem usa cada interface e se a regra compartilhada tem um único responsável. Não unifique verificações independentes apenas por aparência.
2. Examine cada fallback, valor padrão, captura genérica, tentativa adicional e caminho de compatibilidade: qual cenário real cobre, qual evidência sustenta sua necessidade, qual condição de parada possui e se pode esconder uma falha. Compare com um caminho explícito de erro. Comentários e justificativas do autor não são evidência suficiente.
3. Escolha a menor simplificação com benefício concreto. Evite combinar refatoração local e mudança de comportamento.
4. Repita a mesma verificação antes e depois, incluindo falhas. Compare as saídas e preserve a legibilidade.

## Saída e condição de parada

Mudança localizada com justificativa e evidência de equivalência. Encerre se a simplificação exigir novo requisito ou perder cobertura.

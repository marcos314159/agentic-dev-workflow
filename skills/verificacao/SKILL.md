---
name: verificacao
description: Verificar critérios de aceitação com casos reproduzíveis e evidência sanitizada.
---

# Verificação de funcionalidades

## Entrada

Critérios numerados, implementação candidata e ambiente local autorizado.

## Procedimento

1. Associe cada critério a uma observação e defina o resultado esperado antes de executar.
2. Exercite ao menos o caminho normal, uma entrada inválida e um limite relevante. Para operações repetíveis, verifique o estado final na segunda execução.
3. Anote comando, código de saída e diferença observada. Revise a saída antes de compartilhá-la. Use identificadores estáveis no lugar de dados privados.

## Saída e condição de parada

Tabela de critério, esperado, observado e estado. Registre bloqueios sem declarar sucesso para verificações que não rodaram.

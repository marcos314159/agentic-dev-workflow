---
name: revisao-codigo
description: Revisar comportamento, compatibilidade e manutenção de uma mudança delimitada.
---

# Revisão de código

## Entrada

Mudança local, objetivo, contratos afetados e testes existentes.

## Procedimento

1. Leia a diferença e os pontos de entrada relacionados. Identifique o comportamento que os chamadores esperam.
2. Percorra um caso normal e uma falha. Verifique estado parcial, repetição, compatibilidade e a correspondência entre teste e requisito.
3. Para cada achado, cite arquivo, impacto observável, evidência e correção mínima. Separe lacunas de evidência de falhas confirmadas.

## Saída e condição de parada

Achados priorizados e decisão de revisão. Solicite correção dos bloqueadores e registre risco residual antes da integração.

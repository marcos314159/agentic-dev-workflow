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

4. Faça a primeira avaliação a partir do objetivo, critérios e código na revisão exata, sem receber a defesa da implementação. O coordenador deve selecionar o contexto inicial conforme `docs/contexto.md`, sem repassar o handoff integral com notas de decisão e progresso. Registre o parecer inicial antes de receber essas notas. Depois confronte achados com documentação e decisões anteriores; comentários são hipóteses verificáveis, não prova de correção. Se não houver sessão independente, registre essa limitação.
5. Use a skill `simplificacao` para examinar duplicação semântica, código morto, abstrações prematuras e fallbacks. Não presuma que uma decisão anterior é necessária apenas porque foi documentada. Preserve independência de oráculos e controles de segurança justificáveis.
6. Se o diff afetar dependências, examine as evidências exigidas pela skill `seguranca-dependencias`, inclusive mudanças transitivas e scripts. Ausência de evidência não equivale a aprovação.

## Saída e condição de parada

Achados priorizados e decisão de revisão. Solicite correção dos bloqueadores e registre risco residual antes da integração.

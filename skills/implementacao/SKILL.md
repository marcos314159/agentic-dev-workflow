---
name: implementacao
description: Implementar uma mudança local guiada por especificação e critérios de aceitação.
---

# Implementação por especificação

## Entrada

Especificação aceita, IDs de aceitação, caminhos permitidos e comandos de teste.

## Procedimento

1. Localize o ponto de entrada e os contratos existentes. Confirme que as alterações pendentes podem ser preservadas.
2. Implemente a menor mudança que satisfaça o critério. Preserve dados anteriores, trate falhas previsíveis e evite dependências novas.
3. Exercite a entrada pública com dados sintéticos e compare o resultado ao esperado. Registre o que mudou e a evidência de cada critério.

4. Se uma dependência parecer necessária, siga a skill `seguranca-dependencias` antes de propor ou executar alterações em manifests, locks ou instalações. Não use a autorização da tarefa como autorização para instalar.

## Saída e condição de parada

Alterações locais, resultado dos testes e limitações. Pare se precisar ampliar o escopo, acessar credenciais ou praticar uma ação externa.

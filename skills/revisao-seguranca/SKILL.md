---
name: revisao-seguranca
description: Revisar defensivamente acesso a dados, fronteiras de confiança e permissões de uma mudança.
---

# Revisão de segurança

## Entrada

Arquivos autorizados, classificação dos dados e política de risco.

## Procedimento

1. Mapeie entradas, destinos de escrita e saídas que o operador pode compartilhar. Use nomes de categorias e exemplos sintéticos.
2. Confira contenção de caminhos, tratamento de erros, limites de execução e privilégios de tokens ou jobs pelas definições locais. Preserve o conteúdo de dados restritos fora da inspeção.
3. Para cada risco, diferencie controle observado de política dependente do ambiente. Registre impacto, mitigação mínima e verificação local segura.

4. Confira alterações em dependências, configurações de registry, lockfiles, scripts e ferramentas de instalação segundo a skill `seguranca-dependencias`. Distinga verificações prévias à execução de auditorias posteriores. Registre se o isolamento, a filtragem e a autorização humana foram realmente aplicados ou apenas previstos.

## Saída e condição de parada

Relatório sanitizado com prioridade e pendências. Ao detectar possível exposição, interrompa a inspeção e acione o responsável no canal restrito.

# Contrato dos templates inativos

Os quatro modelos por tecnologia chamam o mesmo workflow reutilizável de análise. O consumidor precisa revisar o par `<tecnologia>.yml` e `analysis.yml`. Uma ativação aprovada usa ambos na pasta de workflows do consumidor. Cada passo obrigatório precisa devolver código diferente de zero ao falhar. O gate recebe o resultado do job de projeto, exige `success` e roda Semgrep com regras locais. Configure o check final correspondente como obrigatório na proteção do PR.

| Modelo | Pré-requisitos no projeto consumidor |
| --- | --- |
| Python | `.ci/python.lock` com versões, hashes, dependências de runtime, Ruff, pytest, build, backend e pip-audit. Testes em `tests/unit` e `tests/integration`. Configuração de pacote em pyproject.toml. A auditoria cobre o lock indicado. |
| JavaScript e TypeScript | package-lock.json revisado e scripts npm de formato, lint, tipos, unidade, integração e build indicados no YAML. Em JS puro, o consumidor pode configurar a análise de tipos com checkJs. |
| Web estática | Lock npm com validadores de HTML e CSS, testes de componentes, build e verificação de links sobre a saída construída. Os testes de integração devem abrir a saída local e falhar se faltar uma página esperada. |
| .NET | Substituir os caminhos de solução e projetos pelos reais. Fixar SDK compatível em global.json e dependências em packages.lock.json. Os dois projetos de teste devem participar da solução. Habilitar analisadores no projeto. Restore com auditoria requer SDK e fontes que a suportem. |

Em todos, prepare `.ci/analysis.lock` com Semgrep e dependências transitivas fixadas por hash e `.ci/semgrep.yml` com regras revisadas para a stack. Confirme a disponibilidade de wheels, SDK, advisories e runtimes no runner escolhido. A instalação de pacotes e a consulta a bases de vulnerabilidades nesses modelos pertencem a uma futura execução aprovada pelo consumidor. A preparação local da Foundation usa apenas a biblioteca padrão.

Os jobs usam runner hospedado e efêmero, permissões por job, checkout fixado por SHA e descarte da credencial do checkout. O modelo npm desabilita scripts de instalação. Comandos de build e testes ainda executam código do PR. Proteja alterações em workflows, locks, regras e scripts de teste por revisão obrigatória. Confira a procedência do SHA, a política de rede e as versões do runner antes de ativar. Resultados hospedados, disponibilidade do SHA e eficácia das regras Semgrep dependem de verificação no ambiente de adoção.

O `ci.yml` da v0.1 continua dedicado à distribuição Foundation. O `entrega.yml` é o exemplo separado de release manual com aprovação de ambiente e tag protegida. Os modelos de PR usam somente leitura. A Foundation local termina ao preparar evidências para o responsável.

Os quatro modelos aceitam também `workflow_call`. Para uma futura entrega aprovada de outra stack, o consumidor pode substituir o job `verificar` de `entrega.yml` pelo trecho abaixo, ajustando o nome fixo do workflow. O job `publicar` mantém a dependência de `verificar`, o ambiente protegido e a revisão humana.

```yaml
  verificar:
    if: github.ref_type == 'tag' && github.ref_protected && startsWith(github.ref_name, 'v')
    permissions:
      contents: read
    uses: ./.github/workflows/javascript.yml
```

## Segurança de dependências antes da ativação

Os exemplos de CI ainda não aplicam Socket Firewall, validação de identidade, idade mínima de publicação ou revisão automática de dependências. Antes de ativar um modelo, o operador deve definir um controle equivalente verificável de filtragem e procedência, revisar manifests/locks e restringir os destinos de rede. Prefira registry aprovado, cache confiável, versões fixadas e integridade; não exponha credenciais a dependências ou scripts de PR. A auditoria posterior não substitui o controle prévio ao download e à execução. Não instale ferramentas de segurança no runner a partir de versões flutuantes sem revisão.

A aprovação precisa corresponder à revisão efetivamente executada, inclusive ao conteúdo de manifests, locks, configurações de origem, workflows e scripts capazes de alterar a resolução ou instalação, tanto do projeto quanto da análise (`.ci/analysis.lock`). Antes de qualquer resolução externa, download, instalação ou execução de dependências, um controle confiável do consumidor, que o próprio PR não possa modificar ou ignorar, deve verificar essa vinculação e bloquear por padrão se faltar aprovação, se o conteúdo divergir ou se a verificação falhar. Uma aprovação anterior só pode ser reutilizada se o controle demonstrar que todo o conjunto aprovado permanece idêntico e válido para a revisão executada. Revisão exigida apenas para merge não impede instalação durante checks de PR. Não ative os modelos enquanto essa precondição não estiver implementada e testada, inclusive para o job de análise e chamadas reutilizáveis. Valide casos de aprovação ausente, arquivos alterados após aprovação e falha do controle sem baixar ou executar pacotes não aprovados.

Mantenha revisão de duplicação, complexidade, fallbacks e comentários proporcional ao risco. Reaproveite checks existentes e adicione detector automatizado apenas quando uma lacuna concreta justificar sua cobertura e custo; valide casos positivos e negativos antes de torná-lo obrigatório. Os YAMLs deste kit permanecem inativos.

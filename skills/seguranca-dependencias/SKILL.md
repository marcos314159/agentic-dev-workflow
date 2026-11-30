---
name: seguranca-dependencias
description: Verificar identidade, procedência e risco de dependências antes de solicitar instalação ou atualização autorizada.
---

# Segurança de dependências

## Entrada

Objetivo, stack, gerenciador e versão, manifests e lockfiles atuais, fontes autorizadas, política do consumidor e responsável pela aprovação.

## Procedimento

1. Confirme que a dependência resolve necessidade real. Procure solução existente ou biblioteca padrão; não instale para experimentar nomes sugeridos por IA. Inspecione manifests e lockfiles locais antes de propor pacote novo.
2. Para cada pacote direto proposto, confirme nome exato, namespace, registry, versão e vínculo entre documentação oficial ou repositório do projeto e a publicação. Existência no registry ou popularidade não basta. Verifique fontes independentes quando houver dúvida de identidade, mantenedor ou mudança de propriedade. Se a consulta externa não estiver autorizada, peça autorização somente para a consulta de metadados, sem instalar.
3. Inspecione as informações disponíveis sobre idade da versão, origem, advisories, sinais de malware, scripts de instalação/build e transitivas. Identifique lacunas antes de solicitar resolução. Não aceite pacote desconhecido, nome ambíguo, origem inesperada ou alerta relevante sem revisão específica.
4. Solicite autorização humana específica antes de qualquer resolução externa, geração de lockfile, download, atualização ou instalação. Informe pacote e versão, motivo, origem, comando, rede, scripts, riscos e exceções. Toda operação que possa baixar artefatos ou executar código deve usar ambiente isolado, rede restrita, cache confiável, filtragem verificada e ausência de credenciais desnecessárias. Para npm/pip locais use Socket Firewall (`sfw`) com comando suportado e validado; para outros gerenciadores ou CI exija controle equivalente previamente validado. Se faltar controle ou houver bloqueio, pare; não tente outro caminho.
5. Se não houver lockfile ou requisitos completos revisados, solicite autorização limitada à resolução para produzir um candidato, com os controles do passo anterior, sem instalar ou executar código de dependências. Se o gerenciador não oferecer uma resolução compatível com essas restrições, encaminhe ao operador. Revise o candidato e o diff de manifests, inclusive transitivas, versões, URLs, hashes, scripts e alterações não relacionadas. Exija lockfile e integridade verificável quando suportados; npm usa lockfile e pip usa versões e hashes aprovados. Um hash confirma integridade, não benignidade.
6. Antes de instalar, obtenha autorização humana vinculada ao conjunto exato de arquivos e versões revisados. A autorização de resolução não autoriza a instalação. Revalide o conjunto e aplique os controles do passo 4, scripts de instalação bloqueados por padrão no npm e ambiente virtual/wheels no pip; use hashes nos requisitos revisados. Use um comando de instalação que se limite ao conjunto exato aprovado, sem atualizar ou resolver versões fora dele. Em CI, siga também o contrato de adoção em `docs/ci.md`. Após o comando de instalação e antes de executar auditoria, build ou testes, confira novamente manifests, lockfiles ou requisitos e configurações de origem contra o conjunto aprovado, inclusive o diff e as versões instaladas. Se houver divergência, alteração não autorizada, falha do comando ou impossibilidade de conferir o conjunto, interrompa e encaminhe para nova revisão; não execute código das dependências. Execute auditoria e testes aprovados em ambiente isolado somente após essa conferência. Não execute código do pacote apenas para provar que é seguro. Registre resultados e riscos residuais.

## Saída e condição de parada

Registre identidade e versão verificadas, fontes consultadas, necessidade, evidências de segurança, aprovação, comando autorizado, alterações e limitações. Pare se faltar evidência, autorização, mecanismo de filtragem, lockfile exigido ou se houver alerta não resolvido. Um resultado limpo não certifica ausência de malware. Nunca exponha segredos ao pacote ou ao serviço de análise.

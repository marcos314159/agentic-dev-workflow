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
3. Inspecione idade da versão, origem, advisories, sinais de malware, scripts de instalação/build e alterações transitivas. Exija lockfile revisado e integridade verificável quando suportados; npm usa lockfile e pip usa versões e hashes aprovados. Um hash confirma integridade, não benignidade. Não aceite pacote desconhecido, nome ambíguo, origem inesperada ou alerta relevante sem revisão específica.
4. Solicite autorização humana antes de instalar, atualizar ou gerar lockfile que possa acionar resolução externa. Informe pacote e versão, motivo, origem, comando, rede, scripts, riscos e exceções. Não trate aprovação assistida ou sucesso anterior como autorização.
5. Instale apenas com mecanismo autorizado no ambiente isolado, sem credenciais desnecessárias. Para npm/pip locais, use `sfw npm ...` ou `sfw pip ...` conforme a governança. Use cache confiável, scripts de instalação bloqueados por padrão no npm e ambiente virtual/wheels no pip; use hashes nos requisitos revisados. Para outros gerenciadores ou CI, exija controle equivalente previamente validado. Se a ferramenta, filtro, rede ou política impedir a operação, pare; não tente outro shell, pacote, executor ou agente para contornar.
6. Revise o diff de manifest e lockfile, inclusive versões transitivas, URLs de origem, hashes, scripts e alterações não relacionadas. Execute auditoria e testes aprovados em ambiente isolado. Não execute código do pacote apenas para provar que é seguro. Registre resultados e riscos residuais.

## Saída e condição de parada

Registre identidade e versão verificadas, fontes consultadas, necessidade, evidências de segurança, aprovação, comando autorizado, alterações e limitações. Pare se faltar evidência, autorização, mecanismo de filtragem, lockfile exigido ou se houver alerta não resolvido. Um resultado limpo não certifica ausência de malware. Nunca exponha segredos ao pacote ou ao serviço de análise.

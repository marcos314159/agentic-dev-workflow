# Rascunho local de pull request • reposição de estoque

Implementa o contrato de lote descrito em [spec.md](spec.md). Com a amostra válida, a CLI devolveu pedidos de 5 unidades de A7 e 2 de Z9, nessa ordem. Itens no mínimo ou acima dele foram omitidos. O lote com identificador repetido devolveu `invalid_input` e código 2.

| Evidência | Observado |
| --- | --- |
| `python -I -B pilot/verify.py` | AC-01, AC-02 e AC-03 aprovados pela interface pública. |
| `python -I -B -m unittest discover -s tests -p test_pilot.py -v` | Quatro testes aprovados, incluindo rejeição de resposta adulterada com código 0. |

Revisão de segurança: o lote entra por stdin, com limite de bytes e de linhas. O cálculo aceita campos e tipos fechados. O erro público é constante. Foram exercitados UTF-8 inválido, chave repetida e JSON profundo. O verificador usa executável, script, fixtures e timeout definidos no código.

Risco baixo. A verificação depende da confiança no intérprete, no verificador e na cópia de código usada. A adoção em outro projeto requer avaliar se os limites e as quantidades inteiras atendem ao caso real. A decisão de integração cabe ao responsável humano. Para recuperar uma sessão, execute os dois comandos e confira os critérios da especificação.

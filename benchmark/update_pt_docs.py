from pathlib import Path

p = Path("benchmark/RELATORIO.md")
t = p.read_text(encoding="utf-8")
add = """

### Caso 2: e-mail em português (Marina)

`examples/email-marina/`. O `y0` gerado pelo v15 tinha 139 palavras, dava a
aprovação da Carla como fato consumado e dizia "o prazo continua mantido" junto
com "precisa de mais duas semanas", sem a condição que concilia as duas coisas.

| Etapa | Resultado |
| --- | --- |
| Auditores | 6, um por aspecto, 22 achados |
| Verificadores | 9 (2 por aspecto com alta), 1 desempate de alta |
| Achados confirmados | 7 de 22 (o resto foi refutado ou empatado e descartado) |
| Corretores | 3 (A1, A2, A4) |
| Patches | 7 de conteúdo + 2 de formato (vocativo, assinatura) |
| Portão | bloqueou 1 vez (desempate + entidade), depois liberou |
| `y1` | 153 palavras, 0 travessão, condição explícita, aprovação pendente, sem repetição |

O `y1` resultante:

```text
Marina,

O prazo de 15 de março continua mantido para a migração se a Carla aprovar o
orçamento até sexta. Sem essa aprovação, a migração fica para 29 de março. O
cenário de banco lento falhou nos testes de homologação e o ajuste pede mais
duas semanas. O orçamento extra de 12 mil reais ainda não foi aprovado: a
decisão é da diretora Carla. O link do painel de incidentes é
https://status.exemplo.com/incidentes.

O rollback mencionado por você ainda não foi testado em produção, pois os
testes ocorreram apenas no ambiente de homologação. O teste em homologação
passou em três dos quatro cenários planejados, e agora precisamos ajustar o
cenário de banco lento antes de prosseguir.

Decidi focar na correção imediata do banco lento no ambiente de homologação com
a equipe. Na sexta eu trago a resposta da Carla. O prazo de 15 de março só se
mantém com a aprovação dela.

Abraço, Frederico
```
"""
t = t.rstrip() + add + "\n"
p.write_text(t + "\n", encoding="utf-8")

v = Path("benchmark/VALIDACOES.md")
tv = v.read_text(encoding="utf-8")
tv += """

## 8. Caso PT: e-mail da Marina (2026-12-12)

- 6 auditores, 22 achados; 9 verificadores; 1 desempate de alta; 3 corretores;
  7 patches de conteúdo e 2 de formato.
- Portão bloqueou uma vez (alta empatada + entidade do brief na grafia errada)
  e liberou depois: `153 palavras · travessões: 0`.
- O linter PT-BR no `y1` só aponta `SIZE_OUT_OF_BAND` porque a banda genérica
  do modo `short` é 90 palavras; a faixa do cenário é 120-190.
"""
tv = tv.rstrip() + "\n"
v.write_text(tv, encoding="utf-8")
print("docs PT atualizados")

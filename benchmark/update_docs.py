import json
from pathlib import Path

# RELATORIO: acrescenta a rodada de e-mail e a régua determinística
p = Path("benchmark/RELATORIO.md")
t = p.read_text(encoding="utf-8")
add = """

## Rodada 2 (2026-12-12): e-mail técnico e régua determinística

O caso que falhou: resposta ao Mike (inglês, 180 a 320 palavras) saiu com 4
travessões, bullets, cadeia de rótulos e resposta em português. O juiz JEV deu
97,5% de humanidade ao texto original e ao corrigido, ou seja, **não distingue**.
A régua primária passou a ser determinística (travessão, idioma, bullets,
rótulos, faixa de palavras).

| Versão | Idioma | Travessão | Bullets | Rótulos | Faixa | Conformidade |
| --- | --- | --- | --- | --- | --- | ---: |
| v11 | PT (errado) | 0 | 5 | 0 | fora | 0/2 |
| v12 | PT (errado) | 0 | 0 | 0 | fora | 0/2 |
| v13 | PT (errado) | 0 | 0 | 0 | fora | 0/2 |
| v14 | EN correto | 0 | 0 | 0 | fora | 0/2 |
| **v15** | **correto** | **0** | **0** | **0** | 1 de 2 | **1/2 (50%)** |

O v15 acerta idioma, travessão, bullets, rótulos e tamanho no cenário em
inglês; falta o cenário em português, que sai com 139 palavras (mínimo 170).

### Pipeline multiagente no caso real

`examples/email-mike/`: 6 auditores, 31 achados, 10 verificadores (2 por
aspecto com alta), 3 desempates, 3 corretores, 13 patches. Resultado: `y1.txt`
com 277 palavras, zero travessão, sem bullets, sem cadeia de rótulos, fatos
preservados. O portão `validar_entrega.py` bloqueou 4 vezes (ledger incompleto,
achado alto empatado, rótulos, entidades) e liberou só depois de tudo fechado.

| | Original | y1 corrigido |
| --- | ---: | ---: |
| Travessões | 4 | 0 |
| Bullets | 0 | 0 |
| Rótulos em cadeia | 5 | 0 |
| Palavras | 264 | 277 |
| Portão | bloqueado | liberado |
| JEV "humanidade" | 97,5% | 97,5% (não distingue) |
"""
t = t.rstrip() + add + "\n"
p.write_text(t + "\n", encoding="utf-8")

# AVALIACAO: acrescenta a lição
p2 = Path("references/avaliacao.md")
t2 = p2.read_text(encoding="utf-8")
t2 += """

## O juiz LLM não basta (medido em 2026-12-12)

No cenário de e-mail técnico, o juiz JEV deu **97,5% de humanidade** a três
textos: o original com 4 travessões, o corrigido sem nenhum e uma versão
gerada. Ele não distingue. Para este domínio, a régua primária é
determinística:

| Verificação | Como | Bloqueia |
| --- | --- | --- |
| travessão | contar U+2014/U+2013 | sim |
| idioma | stopwords PT vs EN | sim |
| bullets | linhas `- `, `* `, `1. ` | sim em e-mail |
| rótulos | `^[A-Z][A-Za-z ]{1,24}:` | mais de 1 |
| faixa | ±10% do brief | sim |
| entidades | números/URLs do y0 no y1 | sim |

O JEV continua útil para medir voz e concretude em texto geral; para
conformidade de gênero e formato, quem decide é o portão.
"""
p2.write_text(t2, encoding="utf-8")

# README: v14 -> v15
p3 = Path("README.md")
t3 = p3.read_text(encoding="utf-8")
t3 = t3.replace("O v14 acerta o\nidioma e a prosa; o portão ainda bloqueou o texto por rótulos residuais.",
                "O v15 acerta idioma, prosa, travessão, bullets e rótulos; ainda falha o tamanho no cenário em português.")
p3.write_text(t3, encoding="utf-8")
print("docs atualizados")

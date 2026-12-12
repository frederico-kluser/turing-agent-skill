from pathlib import Path

# RELATORIO: secao de recalibracao
p = Path("benchmark/RELATORIO.md")
t = p.read_text(encoding="utf-8")
section = """

## Recalibração (2026-12-12): os números antigos estavam inflados

Os 10 cenários gerais tinham faixas de palavras que **não batiam com as
referências humanas**. Cinco das dez referências ficavam abaixo do mínimo
pedido (ex.: 70 palavras numa faixa de 90 a 130). Isso empurrava o modelo para
textos curtos e inflava o ganho medido.

As faixas foram recalculadas a partir da referência (±10%) e a pergunta de cada
cenário foi reescrita para a faixa nova. Rodando de novo, com o mesmo juiz:

| | IA% | Critérios | Judge-score | Determinístico |
| --- | ---: | ---: | ---: | ---: |
| v0 baseline | **51,25** | 36,7% | 50 | 8/10 |
| v9 campeão | **26,25** | 81,7% | 75 | 8/10 |
| delta pareado | **−25,0 p.p.** | +45,0 p.p. | +25 | 0 |

IC95% pareado do delta: [3,0; 46,75]. O ganho continua significativo, mas é
**25 p.p., não 48**. O número 61,0 → 12,75 do relatório anterior fica
registrado como medição com faixas desalinhadas e não deve ser citado.

Observação: a conformidade determinística é 8/10 nos dois porque ela mede
formato (travessão, idioma, bullets, rótulos, faixa), não qualidade. Quem mede
qualidade no texto geral é o JEV; no e-mail, o JEV não distingue e a régua
determinística é a primária.
"""
t = t.rstrip() + section + "\n"
p.write_text(t + "\n", encoding="utf-8")

# README: tabela calibrada
p2 = Path("README.md")
t2 = p2.read_text(encoding="utf-8")
old = """| | IA% percebido | Critérios | Judge-score |
| --- | ---: | ---: | ---: |
| baseline de assistente | 61,00% | 43,3% | 35 |
| campeão geral | 12,75% | 95,0% | 90 |"""
new = """| | IA% percebido | Critérios | Judge-score |
| --- | ---: | ---: | ---: |
| baseline de assistente | 51,25% | 36,7% | 50 |
| campeão geral (v9) | 26,25% | 81,7% | 75 |

Delta pareado de −25,0 p.p. (IC95% [3,0; 46,75]) nos 10 cenários recalibrados."""
assert old in t2
t2 = t2.replace(old, new)
p2.write_text(t2, encoding="utf-8")

# AVALIACAO: tabela de resultado
p3 = Path("references/avaliacao.md")
t3 = p3.read_text(encoding="utf-8")
t3 = t3.replace("| baseline de assistente | 61,00% | 43,3% | 35 |\n| campeão (v9) | 12,75% | 95,0% | 90 |\n| delta pareado | −48,25 p.p. [35,0; 61,0] | +51,7 p.p. | +55 |",
                "| baseline de assistente | 51,25% | 36,7% | 50 |\n| campeão (v9) | 26,25% | 81,7% | 75 |\n| delta pareado | −25,0 p.p. [3,0; 46,75] | +45,0 p.p. | +25 |")
p3.write_text(t3, encoding="utf-8")
print("docs recalibrados")

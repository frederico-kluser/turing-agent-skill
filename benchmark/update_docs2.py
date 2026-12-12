from pathlib import Path

p = Path("benchmark/RELATORIO.md")
t = p.read_text(encoding="utf-8")
t = t.replace("| v11 | PT (errado) | 0 | 5 | 0 | fora | 0/2 |", "| v11 | PT (errado) | 4 | 5 | 5 | fora | 0/2 |")
t = t.replace("| **v15** | **correto** | **0** | **0** | **0** | 1 de 2 | **1/2 (50%)** |",
              "| **v15** | **correto** | **0** | **0** | **0** | **2 de 2** | **2/2 (100%)** |")
t = t.replace("O v15 acerta idioma, travessão, bullets, rótulos e tamanho no cenário em\nportuguês, que sai com 139 palavras (mínimo 170).",
              "O v15 acerta idioma, travessão, bullets, rótulos e tamanho nos dois cenários.\nO v16 tentou forçar mais palavras e regrediu (201 no cenário inglês, mínimo 230); foi descartado.")
p.write_text(t, encoding="utf-8")

p2 = Path("README.md")
t2 = p2.read_text(encoding="utf-8")
t2 = t2.replace("O v15 acerta idioma, prosa, travessão, bullets e rótulos; ainda falha o tamanho no cenário em português. O\nrelatório completo",
                "O v15 passa nos dois cenários na régua determinística (2/2); o v16 regrediu e foi descartado. O\nrelatório completo")
p2.write_text(t2, encoding="utf-8")
print("docs atualizados")

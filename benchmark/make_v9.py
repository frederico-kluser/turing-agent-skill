from pathlib import Path
import re

src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v6.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v9.md")
t = src.read_text(encoding="utf-8")

start = t.index("2. Varie o ritmo de verdade.")
end = t.index("\n3. Ancore no concreto.")
new_rule = ("2. Varie o ritmo. Frases curtas e longas alternadas, com sujeito e verbo em todas — "
            "nenhum parágrafo com cadência uniforme e nenhum fragmento nominal empilhado.")
t = t[:start] + new_rule + t[end:]
dst.write_text(t, encoding="utf-8")
print("v9 gravado:", len(t), "chars")

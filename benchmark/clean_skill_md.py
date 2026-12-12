from pathlib import Path
import re

p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\SKILL.md")
t = p.read_text(encoding="utf-8")
t = t.replace(" — ", ", ").replace("—", ",").replace(" – ", " a ").replace("–", "-")
t = re.sub(r",\s*,", ",", t)
t = re.sub(r"  +", " ", t)
p.write_text(t, encoding="utf-8")
print("SKILL.md em:", t.count("\u2014"), "en:", t.count("\u2013"))

g = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\gramatica-e-registro.md")
gt = g.read_text(encoding="utf-8")
gt = gt.replace("| Travessão duplo | 0 | ≤1 no texto | ≤1 | 0 |", "| Travessão (— ou –) | 0 | 0 | 0 | 0 |")
gt = gt.replace("no máximo 1 travessão no texto", "zero travessão no texto")
g.write_text(gt, encoding="utf-8")

x = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\taxonomia-trejeitos.md")
xt = x.read_text(encoding="utf-8")
xt = xt.replace("≤1 no texto; 0 em PT-BR comercial/casual", "0 no texto, em qualquer registro")
xt = xt.replace("| Travessão duplo (—) | ≤1 no texto; 0 em PT-BR comercial/casual |", "| Travessão (— ou –) | 0 no texto, em qualquer registro |")
x.write_text(xt, encoding="utf-8")
print("docs de regra atualizados")

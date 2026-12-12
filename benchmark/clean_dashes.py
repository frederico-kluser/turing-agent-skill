from pathlib import Path
import re

files = [Path("references/gramatica-e-registro.md"), Path("references/taxonomia-trejeitos.md"),
         Path("references/tamanho-e-edicao.md"), Path("references/arquitetura-e-auditoria.md"),
         Path("references/avaliacao.md"), Path("agents/slop-auditor.md"),
         Path("agents/calibrador-registro.md"), Path("agents/editor-cirurgico.md")]
for p in files:
    t = p.read_text(encoding="utf-8")
    t = t.replace(" — ", ", ").replace("—", ",").replace(" – ", " a ").replace("–", "-")
    t = re.sub(r",\s*,", ",", t)
    t = re.sub(r"  +", " ", t)
    p.write_text(t, encoding="utf-8")
    print(p, "ok")

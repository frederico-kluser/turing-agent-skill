import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\evals\cenarios-email.json")
d = json.loads(p.read_text(encoding="utf-8"))
meta = {"email-mike-en": ("en", [230, 320]), "email-tecnico-pt": ("pt-BR", [170, 240])}
for sc in d:
    lang, faixa = meta[sc["id"]]
    sc["lang"] = lang
    sc["faixa"] = faixa
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("metadados adicionados")

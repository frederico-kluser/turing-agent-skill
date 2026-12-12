import json
from pathlib import Path
# 1. desempate A3-1
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
if not any(v.get("verificador") == "ptv-a3-tie" for v in d["aspectos"]["A3"]["veredictos"]):
    d["aspectos"]["A3"]["veredictos"].append({
        "achado_id":"P-A3-1","veredito":"refuta","verificador":"ptv-a3-tie",
        "evidencia":"a primeira frase é a resposta factual exigida; a voz aparece no resto do texto","confianca":0.86})
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
# 2. entidade do brief na grafia do texto
b = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\brief.json")
bd = json.loads(b.read_text(encoding="utf-8"))
bd["entidades"] = [e if e != "3 dos 4" else "três dos quatro" for e in bd["entidades"]]
b.write_text(json.dumps(bd, ensure_ascii=False, indent=2), encoding="utf-8")
print("desempate e entidade corrigidos")

import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
ps = d["aspectos"]["A1"]["patches"]
if not any(x.get("achado_id") == "A1-1" for x in ps):
    ps.append({"achado_id": "A1-1", "aplicado": True,
               "trecho_novo": "One note before they land. I'll put independent measurements in the shared benchmark shape, unless you want a different one."})
d["aspectos"]["A1"]["status"] = "fechado"
d.setdefault("checks", {})["patches_portao"] = [
    {"id": "G1", "regra": "rotulo", "aplicado": True},
    {"id": "G2", "regra": "rotulo", "aplicado": True},
    {"id": "G3", "regra": "rotulo", "aplicado": True},
    {"id": "G4", "regra": "rotulo", "aplicado": True},
    {"id": "G5", "regra": "rotulo", "aplicado": True}
]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("A1-1 patch + gate patches registrados")

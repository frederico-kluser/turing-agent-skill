import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
ps = d["aspectos"]["A2"]["patches"]
if not any(x.get("achado_id") == "A2-6" for x in ps):
    ps.append({"achado_id": "A2-6", "aplicado": True, "trecho_novo": "That ledger is the only number I can publish."})
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("A2-6 patch registrado")

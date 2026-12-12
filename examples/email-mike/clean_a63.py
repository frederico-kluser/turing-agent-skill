import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
a6 = d["aspectos"]["A6"]
a6["achados"] = [x for x in a6["achados"] if x.get("id") != "A6-3"]
a6["veredictos"] = [v for v in a6["veredictos"] if v.get("achado_id") != "A6-3"]
a6["status"] = "fechado"
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("A6-3 removido; A6 fechado")

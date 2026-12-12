import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
a6 = d["aspectos"]["A6"]
if not any(x.get("id") == "A6-3" for x in a6["achados"]):
    a6["achados"].append({
        "id": "A6-3",
        "trecho": "Confidence: mine already returns the raw top probability, so nothing changes here.",
        "categoria": "rotulos_em_cadeia",
        "severidade": "media",
        "sugestao": "converter os rótulos (Confidence:, One correction:, Memory:, Report and raw JSON:, Three issues coming:) em prosa corrida"
    })
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("A6-3 adicionado")

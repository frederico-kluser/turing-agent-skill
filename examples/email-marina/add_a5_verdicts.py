import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
d["aspectos"]["A5"]["veredictos"] = [
    {"achado_id":"P-A5-1","veredito":"refuta","verificador":"ptv-a5-1","evidencia":"sujeito explícito; construção idiomática","confianca":0.72},
    {"achado_id":"P-A5-2","veredito":"refuta","verificador":"ptv-a5-1","evidencia":"adjunto comitativo sem ambiguidade","confianca":0.70},
    {"achado_id":"P-A5-3","veredito":"refuta","verificador":"ptv-a5-1","evidencia":"ponto final da frase; URL intacta","confianca":0.74},
]
d["aspectos"]["A5"]["status"] = "fechado"
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("A5 fechado")

import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
def add(aid, v):
    d["aspectos"][aid]["veredictos"].append(v)
add("A1", {"achado_id":"A1-1","veredito":"confirma","verificador":"ver-a1-1-tie","evidencia":"a decisão esperada (declarar o formato) não é dada; a pergunta volta ao Mike","confianca":0.80})
add("A2", {"achado_id":"A2-4","veredito":"refuta","verificador":"ver-a2-4-tie","evidencia":"a base (gap p50/p95) e a unidade ms estão no mesmo parágrafo","confianca":0.80})
add("A5", {"achado_id":"A5-5","veredito":"refuta","verificador":"ver-a5-5-tie","evidencia":"não há ambiguidade de referente; 'authors' é escolha lexical","confianca":0.75})
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("desempates registrados")

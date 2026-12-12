import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
def V(a, vd, ver, ev, c): return {"achado_id":a,"veredito":vd,"verificador":ver,"evidencia":ev,"confianca":c}
d["aspectos"]["A3"]["veredictos"] = [
    V("P-A3-1","refuta","ptv-a3-1","abertura impessoal compatível com R1",0.66),
    V("P-A3-1","confirma","ptv-a3-2","boletim impessoal sem marca de quem escreve",0.72),
    V("P-A3-2","refuta","ptv-a3-1","passiva neutra; problema é factual",0.72),
    V("P-A3-2","refuta","ptv-a3-2","defeito factual coberto por A2",0.62),
    V("P-A3-3","refuta","ptv-a3-1","registro compatível; reparo de estilo",0.68),
    V("P-A3-3","refuta","ptv-a3-2","R1 correto; correção exigida pelo brief",0.60),
    V("P-A3-4","refuta","ptv-a3-1","posição já declarada",0.60),
    V("P-A3-4","confirma","ptv-a3-2","falta o limite e o risco aceito",0.66),
    V("P-A3-5","refuta","ptv-a3-1","brief não fornece reação; exigiria inventar",0.70),
    V("P-A3-5","confirma","ptv-a3-2","sem reação de quem escreve",0.63),
    V("P-A3-6","refuta","ptv-a3-1","fecho concreto",0.70),
    V("P-A3-6","refuta","ptv-a3-2","fecho diz o que faz e até quando",0.70),
]
d["aspectos"]["A4"]["veredictos"] = [
    V("P-A4-1","refuta","ptv-a4-1","construção aspectual, não repetição",0.62),
    V("P-A4-2","refuta","ptv-a4-1","oração única com ação e ordem",0.60),
    V("P-A4-3","confirma","ptv-a4-1","justificativa genérica e não falseável",0.84),
    V("P-A4-4","confirma","ptv-a4-1","nominalização com cópula",0.60),
    V("P-A4-5","refuta","ptv-a4-1","perífrase progressiva com prazo",0.80),
    V("P-A4-6","refuta","ptv-a4-1","referência neutra; culpa é A3",0.75),
]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("veredictos A3/A4 registrados")

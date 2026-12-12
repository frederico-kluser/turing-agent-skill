import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
def V(a, vd, ver, ev, c): return {"achado_id":a,"veredito":vd,"verificador":ver,"evidencia":ev,"confianca":c}
d["aspectos"]["A1"]["veredictos"] = [
    V("P-A1-1","confirma","ptv-a1-1","prazo sem a condição exigida",0.9),
    V("P-A1-1","confirma","ptv-a1-2","sem condição nem alternativa",0.9),
    V("P-A1-2","confirma","ptv-a1-1","repetição de bloco já dito",0.86),
    V("P-A1-2","confirma","ptv-a1-2","corte não remove âncora",0.84),
    V("P-A1-3","refuta","ptv-a1-1","data de conclusão não existe no brief",0.75),
    V("P-A1-3","refuta","ptv-a1-2","a decisão já está explícita",0.70),
    V("P-A1-4","confirma","ptv-a1-1","fecho não retoma prazo/aprovação",0.70),
    V("P-A1-4","confirma","ptv-a1-2","fecha no relatório interno",0.72),
]
d["aspectos"]["A2"]["veredictos"] = [
    V("P-A2-1","confirma","ptv-a2-1","aritmética do brief conflita",0.9),
    V("P-A2-1","confirma","ptv-a2-2","datas em conflito aparente",0.76),
    V("P-A2-2","confirma","ptv-a2-1","'é aprovado' dá aval pendente como fato",0.8),
    V("P-A2-2","confirma","ptv-a2-2","suprime a pendência",0.86),
    V("P-A2-3","confirma","ptv-a2-1","converte estimativa em necessidade causal",0.78),
    V("P-A2-3","refuta","ptv-a2-2","o nexo já é fato do brief",0.66),
    V("P-A2-4","refuta","ptv-a2-1","imprecisão de fecho, não erro factual",0.66),
    V("P-A2-4","refuta","ptv-a2-2","brief não fixa data absoluta",0.72),
]
d["aspectos"]["A6"]["veredictos"] = [
    V("P-A6-1","refuta","ptv-a6-1","brief não fixa saudação",0.82),
    V("P-A6-2","refuta","ptv-a6-1","A6 não cobre assinatura",0.90),
]
d["aspectos"]["A6"]["status"] = "fechado"
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("veredictos A1/A2/A6 registrados")

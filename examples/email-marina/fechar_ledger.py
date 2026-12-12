import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
d["aspectos"]["A1"]["patches"] = [
    {"achado_id":"P-A1-1","aplicado":True,"trecho_novo":"condição da Carla e 29 de março (aplicado via P-A2-1)","nota":"duplicado de P-A2-1"},
    {"achado_id":"P-A1-2","aplicado":True,"trecho_novo":"frase repetida removida"},
    {"achado_id":"P-A1-4","aplicado":True,"trecho_novo":"Na sexta eu trago a resposta da Carla. O prazo de 15 de março só se mantém com a aprovação dela."},
]
d["aspectos"]["A2"]["patches"] = [
    {"achado_id":"P-A2-1","aplicado":True,"trecho_novo":"prazo condicionado à aprovação da Carla até sexta; senão 29 de março"},
    {"achado_id":"P-A2-2","aplicado":True,"trecho_novo":"O orçamento extra de 12 mil reais ainda não foi aprovado: a decisão é da diretora Carla."},
]
d["aspectos"]["A4"]["patches"] = [
    {"achado_id":"P-A4-3","aplicado":True,"trecho_novo":"justificativa abstrata removida junto com a frase repetida (via P-A1-2)","nota":"duplicado de P-A1-2"},
    {"achado_id":"P-A4-4","aplicado":True,"trecho_novo":"Decidi focar"},
]
for aid in ["A1","A2","A3","A4","A5","A6"]:
    d["aspectos"][aid]["status"] = "fechado"
d.setdefault("checks", {})["patches_portao"] = [
    {"id":"G1","regra":"vocativo","aplicado":True},
    {"id":"G2","regra":"assinatura","aplicado":True},
]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("ledger PT fechado")

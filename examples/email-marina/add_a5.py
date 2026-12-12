import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")
d = json.loads(p.read_text(encoding="utf-8"))
d["aspectos"]["A5"]["achados"] = [
    {"id":"P-A5-1","trecho":"e precisa de mais duas semanas","categoria":"ambiguidade","severidade":"media","sugestao":"acrescentar 'de ajuste'"},
    {"id":"P-A5-2","trecho":"no ambiente de homologação com a equipe","categoria":"ambiguidade","severidade":"media","sugestao":"mover 'com a equipe' para depois de 'focar'"},
    {"id":"P-A5-3","trecho":"https://status.exemplo.com/incidentes.","categoria":"pontuacao","severidade":"baixa","sugestao":"isolar o link para o ponto final não ser lido como parte da URL"},
]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("A5 atualizado")

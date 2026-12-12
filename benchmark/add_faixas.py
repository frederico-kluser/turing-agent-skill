import json
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\evals\cenarios-benchmark.json")
d = json.loads(p.read_text(encoding="utf-8"))
faixas = {
    "email-recusa": [55, 80], "linkedin-aprendizado": [90, 130], "whatsapp-equipe": [35, 60],
    "suporte-cliente": [70, 105], "blog-tecnico": [260, 340], "newsletter-produto": [180, 240],
    "reddit-comentario": [65, 100], "descricao-produto": [70, 100],
    "email-interno-mudanca": [150, 210], "roteiro-video": [190, 250],
}
for sc in d:
    sc["lang"] = "pt-BR"
    sc["faixa"] = faixas[sc["id"]]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
for sc in d:
    n = len((sc["reference"] or "").split())
    lo, hi = sc["faixa"]
    print(f'{sc["id"]}: ref={n} faixa={lo}-{hi} ok={lo <= n <= hi}')

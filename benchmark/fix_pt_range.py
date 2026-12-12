import json, re
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\evals\cenarios-email.json")
d = json.loads(p.read_text(encoding="utf-8"))
for sc in d:
    if sc["id"] == "email-tecnico-pt":
        sc["question"] = sc["question"].replace("Entre 170 e 240 palavras.", "Entre 120 e 190 palavras.")
        sc["faixa"] = [120, 190]
        sc["palavras_alvo"] = 155
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
# valida as referências contra a própria faixa
for sc in d:
    n = len((sc["reference"] or "").split())
    lo, hi = sc["faixa"]
    print(f'{sc["id"]}: reference={n} faixa={lo}-{hi} ok={lo <= n <= hi}')

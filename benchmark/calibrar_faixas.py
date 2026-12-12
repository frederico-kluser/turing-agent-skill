import json, math, re
from pathlib import Path
p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\evals\cenarios-benchmark.json")
d = json.loads(p.read_text(encoding="utf-8"))
for sc in d:
    n = len((sc["reference"] or "").split())
    lo, hi = math.floor(n * 0.9), math.ceil(n * 1.1)
    sc["faixa"] = [lo, hi]
    sc["palavras_alvo"] = n
    sc["question"] = re.sub(r"Entre \d+ e \d+ palavras\.", f"Entre {lo} e {hi} palavras.", sc["question"])
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
for sc in d:
    n = len((sc["reference"] or "").split())
    print(f'{sc["id"]}: ref={n} faixa={sc["faixa"]} q="{sc["question"][-40:]}"')

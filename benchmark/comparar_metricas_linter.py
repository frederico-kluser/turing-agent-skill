import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SC = json.loads((ROOT / "evals" / "cenarios-benchmark.json").read_text(encoding="utf-8"))


def texts_from_run(run: str) -> dict[int, str]:
    d = json.loads((ROOT / "benchmark" / f"{run}.json").read_text(encoding="utf-8"))
    r = d["data"]["run"]
    out = {}
    for st in r["stages"]:
        for resp in st["responses"]:
            if resp["contestantId"] == "original":
                out[st["index"]] = resp["text"]
    return out


def num(x) -> float:
    if isinstance(x, bool):
        return 0.0
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, dict):
        return float(x.get("count", 0) or 0)
    if isinstance(x, list):
        return float(len(x))
    return 0.0


def agg(src) -> dict:
    keys = ["tier1", "tier2", "chatbot_artifacts", "negative_parallelism", "staging", "gerund_chains"]
    tot = {k: 0.0 for k in keys}
    tot.update({"cv": 0.0, "burstiness": 0.0, "cv_gate_ok": 0, "comas": 0.0, "travessoes": 0.0})
    for i, s in enumerate(SC):
        tmp = ROOT / "benchmark" / "_t.txt"
        tmp.write_text(src.get(i, ""), encoding="utf-8")
        mode = "short" if s["tamanho"] == "short" else "medium"
        p = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "lint_ptbr.py"), str(tmp),
             "--mode", mode, "--register", s["registro"], "--loose"],
            capture_output=True, text=True, encoding="utf-8")
        d = json.loads(p.stdout)
        m = d["metrics"]
        for k in keys:
            tot[k] += num(m.get(k))
        cv = float(m.get("cv") or 0)
        tot["cv"] += cv
        tot["burstiness"] += float(m.get("burstiness_b") or 0)
        meta = d.get("meta", {})
        if meta.get("cv_active") and cv >= 0.48:
            tot["cv_gate_ok"] += 1
        punct = m.get("punctuation") or {}
        tot["comas"] += num(punct.get("virgulas"))
        tot["travessoes"] += num(punct.get("travessoes"))
    n = len(SC)
    out = {k: round(v / n, 2) for k, v in tot.items() if k not in ("cv_gate_ok",)}
    out["textos_no_gate_cv"] = f"{tot['cv_gate_ok']}/{n}"
    return out


if __name__ == "__main__":
    base = texts_from_run("run-v0")
    champ = texts_from_run("run-v9")
    human = {i: s["reference"] for i, s in enumerate(SC)}
    result = {"baseline": agg(base), "campeao": agg(champ), "humano": agg(human)}
    (ROOT / "benchmark" / "validacoes-linter.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    tmp = ROOT / "benchmark" / "_t.txt"
    if tmp.exists():
        tmp.unlink()

#!/usr/bin/env python3
"""Validação determinística: linter nos textos do baseline, do campeão e na
referência humana, nos 10 cenários do benchmark.

Independe do juiz LLM. Mede o que o linter enxerga (clichês, ritmo, pontuação,
ortografia, artefatos de chat) e mostra se o texto gerado pelo prompt campeão
se aproxima da referência humana e se afasta do baseline.

Uso:
  python benchmark/validar_textos.py
Saída: benchmark/validacoes-linter.{json,md} + exit 1 se o campeão não for
melhor que o baseline em violações ponderadas.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINTER = ROOT / "scripts" / "lint_ptbr.py"
SCENARIOS = json.loads((ROOT / "evals" / "cenarios-benchmark.json").read_text(encoding="utf-8"))


def texts_from_run(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    run = data.get("data", data).get("run", data)
    out = {}
    for st in run.get("stages", []):
        for resp in st.get("responses", []) or []:
            if resp.get("contestantId") == "original":
                out[st.get("index")] = resp.get("text", "")
    return out


def lint(text: str, mode: str, register: str) -> dict:
    tmp = ROOT / "benchmark" / "_lint_tmp.txt"
    tmp.write_text(text, encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(LINTER), str(tmp), "--mode", mode, "--register", register, "--loose"],
        capture_output=True, text=True, encoding="utf-8",
    )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"error": proc.stderr[:400], "counts": {"alta": 0, "media": 0, "baixa": 0},
                "findings": [], "metrics": {}}


def score(report: dict) -> int:
    c = report.get("counts", {})
    return 3 * c.get("alta", 0) + 2 * c.get("media", 0) + c.get("baixa", 0)


def main() -> int:
    baseline = texts_from_run(ROOT / "benchmark" / "run-v0.json")
    champion = texts_from_run(ROOT / "benchmark" / "run-v9.json")

    rows = []
    totals = {"baseline": 0, "campeao": 0, "humano": 0}
    for i, sc in enumerate(SCENARIOS):
        mode = "short" if sc["tamanho"] == "short" else "medium"
        reg = sc["registro"]
        rb = lint(baseline.get(i, ""), mode, reg)
        rc = lint(champion.get(i, ""), mode, reg)
        rh = lint(sc["reference"], mode, reg)
        rows.append({
            "id": sc["id"], "registro": reg, "modo": mode,
            "baseline": {"score": score(rb), "counts": rb.get("counts"), "cv": rb.get("metrics", {}).get("cv"),
                         "tier1": len(rb.get("metrics", {}).get("tier1", []) or [])},
            "campeao": {"score": score(rc), "counts": rc.get("counts"), "cv": rc.get("metrics", {}).get("cv"),
                        "tier1": len(rc.get("metrics", {}).get("tier1", []) or [])},
            "humano": {"score": score(rh), "counts": rh.get("counts"), "cv": rh.get("metrics", {}).get("cv"),
                       "tier1": len(rh.get("metrics", {}).get("tier1", []) or [])},
        })
        for k in totals:
            totals[k] += rows[-1][k]["score"]

    media = {k: round(v / len(rows), 2) for k, v in totals.items()}
    ok = media["campeao"] < media["baseline"]
    out = {"cenarios": rows, "media_score_ponderado": media,
           "campeao_melhor_que_baseline": ok,
           "distancia_campeao_humano": round(media["campeao"] - media["humano"], 2)}

    (ROOT / "benchmark" / "validacoes-linter.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["| Cenário | Registro | Baseline | Campeão | Humano |", "| --- | --- | ---: | ---: | ---: |"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['registro']} | {r['baseline']['score']} | {r['campeao']['score']} | {r['humano']['score']} |")
    lines += ["", f"**Média ponderada** (alta=3, media=2, baixa=1): baseline **{media['baseline']}**, "
              f"campeão **{media['campeao']}**, humano **{media['humano']}**."]
    (ROOT / "benchmark" / "validacoes-linter.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\ncampeão melhor que baseline: {ok}")
    tmp = ROOT / "benchmark" / "_lint_tmp.txt"
    if tmp.exists():
        tmp.unlink()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

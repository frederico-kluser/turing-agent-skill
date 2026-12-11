#!/usr/bin/env python3
"""Extrai as métricas de um run do prompt-builder para o benchmark.

Métrica principal — `ia_pct` ("% percebido como escrito por robô"):
  humanidade_i = p(resolve) + 0.5 * p(parcial)   (probabilidades declaradas pelo
                                                   juiz JEV, contínuas)
  ia_pct      = 100 * (1 - média_i humanidade_i)
Quanto menor, melhor. `ia_pct` usa as probabilidades, não o veredito declarado,
porque o veredito é grosseiro (3 níveis) e não enxerga ganhos de 1 ponto.

Métricas secundárias:
  - criterios_pct: % de critérios de humanidade satisfeitos (noul >= 0.5)
  - judge_score: régua oficial do prompt-builder (resolve + 0.5*parcial)/n * 100
  - por_criterio: taxa de satisfação de cada critério (diagnóstico do próximo ciclo)

Uso:
  python benchmark/extract_metrics.py --run benchmark/run-v1.json --label v1
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_run(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    payload = data.get("data", data)
    return payload.get("run", payload)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="JSON de `runs show <id> --json`")
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    run = load_run(Path(args.run))
    stages = run.get("stages", [])
    contestants = [c["id"] for c in run.get("contestants", [])]

    agg = {cid: {"human": [], "crit": {0: [], 1: [], 2: [], 3: [], 4: [], 5: []},
                 "verdicts": [], "words": []} for cid in contestants}
    per_stage = []

    for st in stages:
        ref = st.get("referenceJudge", {}) or {}
        cells = ref.get("jevByContestant", {}) or {}
        row = {"stage": st.get("index"), "id": (st.get("spec") or {}).get("id")}
        for cid, cell in cells.items():
            probs = cell.get("probabilities") or {}
            p_res = float(probs.get("resolve", 0.0))
            p_par = float(probs.get("parcial", 0.0))
            human = p_res + 0.5 * p_par
            crit = cell.get("criteria") or {}
            crit_vals = [bool(crit.get(f"criterio_{i+1}", False)) for i in range(6)]
            agg[cid]["human"].append(human)
            agg[cid]["verdicts"].append(cell.get("verdict", "?"))
            for i, v in enumerate(crit_vals):
                agg[cid]["crit"][i].append(v)
            row[cid] = {
                "humanidade": round(human, 4),
                "verdict": cell.get("verdict"),
                "criterios": sum(crit_vals),
                "confianca": cell.get("confidence"),
            }
        # tamanho do texto de cada competidor
        for r in st.get("responses", []) or []:
            cid = r.get("contestantId")
            if cid in agg:
                agg[cid]["words"].append(len((r.get("text") or "").split()))
        per_stage.append(row)

    out = {"label": args.label, "runId": run.get("id"), "cenarios": len(stages),
           "modo": run.get("mode"), "competidores": {}}
    for cid, a in agg.items():
        n = len(a["human"]) or 1
        crit_flat = [v for vals in a["crit"].values() for v in vals]
        out["competidores"][cid] = {
            "ia_pct": round(100 * (1 - sum(a["human"]) / n), 2),
            "humanidade_pct": round(100 * sum(a["human"]) / n, 2),
            "criterios_pct": round(100 * sum(crit_flat) / len(crit_flat), 2) if crit_flat else None,
            "judge_score_bruto": round(sum(1.0 if v == "resolve" else 0.5 if v == "parcial" else 0.0 for v in a["verdicts"]) / n * 100, 2),
            "palavras_media": round(sum(a["words"]) / len(a["words"]), 1) if a["words"] else None,
            "por_criterio": {f"c{i+1}": round(100 * sum(v) / len(v), 1) if v else None for i, v in a["crit"].items()},
            "vereditos": {k: a["verdicts"].count(k) for k in ("resolve", "parcial", "nao")},
        }
    out["por_cenario"] = per_stage
    text = json.dumps(out, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Consolida as métricas dos ciclos do benchmark numa tabela única.

Lê `benchmark/metrics-*.json` (saída de extract_metrics.py) e produz:
  - tabela de evolução (ia_pct, critérios, judge-score) por versão;
  - IC95% bootstrap (10.000 reamostragens dos cenários) para as versões com
    run disponível;
  - delta entre versões consecutivas, marcando ruído (|delta| < 1 p.p.);
  - JSON + Markdown em `benchmark/RELATORIO-metricas.{json,md}`.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
random.seed(20261211)

ORDER = ["v0", "v1", "v2", "v3", "v4", "v4b", "v5", "v6", "v7", "v8", "v9", "v10", "v10b"]


def humanidades(run_path: Path) -> list[float]:
    data = json.loads(run_path.read_text(encoding="utf-8"))
    run = data.get("data", data).get("run", data)
    vals = []
    for st in run.get("stages", []):
        cell = (st.get("referenceJudge", {}) or {}).get("jevByContestant", {}).get("original")
        if not cell:
            continue
        probs = cell.get("probabilities") or {}
        vals.append(float(probs.get("resolve", 0)) + 0.5 * float(probs.get("parcial", 0)))
    return vals


def bootstrap_ci(vals: list[float], n: int = 10_000) -> tuple[float, float]:
    if len(vals) < 3:
        return (0.0, 100.0)
    means = []
    for _ in range(n):
        sample = [random.choice(vals) for _ in vals]
        means.append(100 * (1 - sum(sample) / len(sample)))
    means.sort()
    return (round(means[int(0.025 * n)], 2), round(means[int(0.975 * n) - 1], 2))


def main() -> None:
    rows = []
    for label in ORDER:
        mpath = BENCH / f"metrics-{label}.json"
        rpath = BENCH / f"run-{label}.json"
        if not mpath.exists():
            continue
        m = json.loads(mpath.read_text(encoding="utf-8"))
        comp = m["competidores"].get("original", {})
        ci = None
        if rpath.exists():
            vals = humanidades(rpath)
            if vals:
                ci = bootstrap_ci(vals)
        rows.append({
            "versao": label,
            "ia_pct": comp.get("ia_pct"),
            "criterios_pct": comp.get("criterios_pct"),
            "judge_score": comp.get("judge_score_bruto"),
            "ic95": ci,
            "run": m.get("runId"),
        })

    for i, r in enumerate(rows):
        r["delta_ia_pp"] = None if i == 0 else round(r["ia_pct"] - rows[i - 1]["ia_pct"], 2)
        r["ganho_pp"] = None if i == 0 else round(rows[i - 1]["ia_pct"] - r["ia_pct"], 2)
        r["delta_vs_baseline_pp"] = round(r["ia_pct"] - rows[0]["ia_pct"], 2) if rows else None

    out = {"metrica": "ia_pct = 100 * (1 - media(p_resolve + 0.5*p_parcial))",
           "menor_melhor": True, "ciclos": rows}
    (BENCH / "RELATORIO-metricas.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "| Versão | IA% (juiz JEV) | IC95% | Critérios | Judge-score | Δ vs anterior | Δ vs baseline |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        ci = r["ic95"]
        ci_txt = f"[{ci[0]:.1f}; {ci[1]:.1f}]" if ci else "—"
        delta = "" if r["delta_ia_pp"] is None else f"{r['delta_ia_pp']:+.2f}"
        vs_base = "" if r["delta_vs_baseline_pp"] is None else f"{r['delta_vs_baseline_pp']:+.2f}"
        lines.append(
            f"| {r['versao']} | {r['ia_pct']:.2f} | {ci_txt} | {r['criterios_pct']:.1f}% | "
            f"{r['judge_score']:.0f} | {delta} | {vs_base} |"
        )
    table = "\n".join(lines)
    (BENCH / "RELATORIO-metricas.md").write_text(table + "\n", encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()

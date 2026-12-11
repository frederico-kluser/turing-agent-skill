#!/usr/bin/env python3
"""
orcamento.py — orçamento de palavras por seção + verificação de desvio.

Deriva da Seção 4 do material (short 40–140 alvo 90; medium 220–550 alvo 380;
long 800–2.200 alvo 1.400; tolerância ±10%) e do algoritmo de rateio por
maiores restos com travas.

Uso:
  python scripts/orcamento.py --mode long --secoes 6
  python scripts/orcamento.py --mode medium --secoes 4 --rascunho texto.txt
  python scripts/orcamento.py --mode short --alvo 65          # alvo explícito

Saída: JSON no stdout. Sem `--rascunho`, só o plano. Com `--rascunho`, veredito
PASS / MICRO / REESCRITA e exit 2 quando o desvio passa da tolerância.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MODES = {
    "short": {"target": 90, "lo": 40, "hi": 140, "tol": 0.10, "min_sections": 1, "max_sections": 3},
    "medium": {"target": 380, "lo": 220, "hi": 550, "tol": 0.10, "min_sections": 2, "max_sections": 6},
    "long": {"target": 1400, "lo": 800, "hi": 2200, "tol": 0.10, "min_sections": 4, "max_sections": 12},
}


def split_words(text: str) -> list[str]:
    return [w for w in text.replace("\n", " ").split(" ") if w.strip()]


def allocate(total: int, sections: int, weights: list[float] | None = None) -> list[int]:
    """Rateio inteiro por maiores restos, com piso de 1 palavra por seção."""
    sections = max(1, sections)
    if not weights:
        weights = [1.0] * sections
    if len(weights) != sections:
        raise ValueError("weights e secoes têm tamanhos diferentes")
    s = sum(weights) or 1.0
    exact = [total * w / s for w in weights]
    base = [max(1, int(x)) for x in exact]
    remainder = [x - int(x) for x in exact]
    while sum(base) < total:
        order = sorted(range(sections), key=lambda i: remainder[i], reverse=True)
        for i in order:
            if sum(base) >= total:
                break
            base[i] += 1
            remainder[i] -= 1
    while sum(base) > total:
        order = sorted(range(sections), key=lambda i: base[i], reverse=True)
        for i in order:
            if sum(base) <= total:
                break
            if base[i] > 1:
                base[i] -= 1
    return base


def main() -> int:
    ap = argparse.ArgumentParser(description="Orçamento de palavras por seção")
    ap.add_argument("--mode", choices=sorted(MODES), default="medium")
    ap.add_argument("--secoes", type=int, default=0, help="nº de seções (default do modo)")
    ap.add_argument("--alvo", type=int, default=0, help="alvo explícito em palavras")
    ap.add_argument("--rascunho", help="arquivo de texto para medir contra o orçamento")
    ap.add_argument("--pesos", help="pesos por seção, separados por vírgula")
    args = ap.parse_args()

    spec = MODES[args.mode]
    target = args.alvo or spec["target"]
    sections = args.secoes or max(spec["min_sections"], min(4, spec["target"] // 100))
    sections = max(1, min(spec["max_sections"], sections))
    weights = [float(x) for x in args.pesos.split(",")] if args.pesos else None

    plan = allocate(target, sections, weights)
    lo, hi = int(round(target * (1 - spec["tol"]))), int(round(target * (1 + spec["tol"])))
    out = {
        "mode": args.mode,
        "alvo": target,
        "banda": [lo, hi],
        "tolerancia": spec["tol"],
        "secoes": sections,
        "orcamento_por_secao": plan,
        "total_planejado": sum(plan),
    }

    exit_code = 0
    if args.rascunho:
        text = Path(args.rascunho).read_text(encoding="utf-8")
        words = len(split_words(text))
        desvio = (words - target) / target
        verdict = "PASS" if abs(desvio) <= spec["tol"] else ("MICRO" if abs(desvio) <= 0.25 else "REESCRITA")
        out["rascunho"] = {"palavras": words, "alvo": target, "desvio_pct": round(desvio * 100, 1),
                           "veredito": verdict}
        exit_code = 0 if verdict == "PASS" else 2

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

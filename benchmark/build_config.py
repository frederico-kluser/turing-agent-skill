#!/usr/bin/env python3
"""Monta o config `arena-config@1` do prompt-builder a partir dos cenários
pinados em `evals/cenarios-benchmark.json` e de um prompt (arquivo).

Uso:
  python benchmark/build_config.py --prompt references/prompt-core-v1.md \
      --technique constraints --out benchmark/config-v1.json [--stages 10]

O mesmo conjunto de cenários e o mesmo juiz são usados em todos os ciclos: é o
que torna as métricas comparáveis entre versões do prompt.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "evals" / "cenarios-benchmark.json"

RUBRICA = """- O texto cumpre o pedido: gênero, informação pedida e tamanho declarado (tolerância de 10%).
- O ritmo varia: frases curtas e longas alternadas; nenhum parágrafo com cadência uniforme.
- Há detalhe concreto (número, nome, cena, consequência) em vez de generalidade.
- Não há clichês de IA: abertura panorâmica, "é importante notar", "em suma", trio de adjetivos, paralelismo "não é só X, é Y", gerúndio decorativo, fecho moral.
- Soa escrito por uma pessoa específica: tem posição, hesitação ou imperfeição controlada.
- O texto respeita a faixa de palavras pedida (desvio máximo de 10%)."""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--technique", default="constraints")
    ap.add_argument("--out", required=True)
    ap.add_argument("--stages", type=int, default=10)
    ap.add_argument("--scenarios", default="", help="arquivo de cenários (default: evals/cenarios-benchmark.json)")
    ap.add_argument("--iterations", type=int, default=1)
    ap.add_argument("--mode", default="variation", choices=["variation", "training"])
    args = ap.parse_args()

    prompt_text = Path(args.prompt).read_text(encoding="utf-8").strip()
    src = Path(args.scenarios) if args.scenarios else SCENARIOS
    scenarios = json.loads(src.read_text(encoding="utf-8"))
    pinned = []
    for s in scenarios[: args.stages]:
        pinned.append({
            "id": s["id"],
            "question": s["question"],
            "productContext": s["productContext"],
            "rubric": RUBRICA,
            "reference": s["reference"],
            "maxTokens": s.get("maxTokens", 1200),
        })

    config = {
        "format": "arena-config@1",
        "mode": args.mode,
        "theme": "Escrita human-like em português brasileiro",
        "stages": len(pinned),
        "scenarios": pinned,
        "prompt": {"text": prompt_text},
        "finalists": 1,
        "limits": {"maxOutputTokens": max(s.get("maxTokens", 1200) for s in pinned)},
        "models": {
            "datagen": "xiaomi/mimo-v2.6-pro",
            "judges": ["google/gemini-3.8-flash"],
            "reference": "z-ai/glm-5.3-flash",
            "contestant": "xiaomi/mimo-v2.6-pro",
        },
        "variation": {"optimize": True, "techniques": [args.technique]},
    }
    if args.mode == "training":
        config["training"] = {"iterations": args.iterations, "holdoutRatio": 0.3}
    Path(args.out).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"config gravado: {args.out} ({len(pinned)} cenários, técnica {args.technique})")


if __name__ == "__main__":
    main()

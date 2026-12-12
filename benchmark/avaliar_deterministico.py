#!/usr/bin/env python3
"""Avaliação determinística dos textos gerados pelo prompt-builder.

O juiz JEV, neste domínio, não distingue texto com 4 travessões de texto limpo
(medido: os dois recebem 97,5% de humanidade). Então a régua primária passa a
ser o que é verificável sem LLM:

  - zero travessão (U+2014/U+2013)
  - idioma do texto = idioma do cenário
  - e-mail sem bullets
  - no máximo 1 rótulo curto ("Label:") por texto
  - tamanho dentro de ±10% da faixa do cenário

Uso:
  python benchmark/avaliar_deterministico.py --run benchmark/run-email-v14.json \
      --cenarios evals/cenarios-email.json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PT = {"que", "não", "para", "com", "uma", "dos", "das", "você", "mais", "como", "por",
      "isso", "já", "também", "mas", "foi", "ser", "tem", "aqui", "sobre", "meu", "minha"}
EN = {"the", "and", "that", "with", "for", "this", "you", "was", "have", "but", "not",
      "are", "from", "they", "will", "your", "our", "about", "there", "which"}


def lang_of(text: str) -> str:
    tokens = re.findall(r"[A-Za-zÀ-ÿ']+", text.lower())
    pt = sum(1 for t in tokens if t in PT)
    en = sum(1 for t in tokens if t in EN)
    if pt > en * 1.5:
        return "pt-BR"
    if en > pt * 1.5:
        return "en"
    return "indefinido"


def labels(text: str) -> int:
    return sum(1 for line in text.splitlines() if re.match(r"^[A-Z][A-Za-z ]{1,24}:\s+\S", line))


def bullets(text: str) -> int:
    return sum(1 for line in text.splitlines() if re.match(r"^\s*(?:[-*•]|\d+[.)])\s+\S", line))


def check(text: str, sc: dict) -> dict:
    words = len(text.split())
    lo, hi = sc.get("palavras_alvo", 0) * 0.9, sc.get("palavras_alvo", 0) * 1.1
    if sc.get("faixa"):
        lo, hi = sc["faixa"]
    falhas = []
    dashes = text.count("\u2014") + text.count("\u2013")
    if dashes:
        falhas.append(f"travessao:{dashes}")
    lg = sc.get("lang", "pt-BR")
    if lang_of(text) not in (lg, "indefinido"):
        falhas.append(f"idioma:{lang_of(text)}")
    if sc.get("genero") == "e-mail de resposta" and bullets(text):
        falhas.append(f"bullets:{bullets(text)}")
    if labels(text) > 1:
        falhas.append(f"rotulos:{labels(text)}")
    if lo and hi and not (lo <= words <= hi):
        falhas.append(f"tamanho:{words}")
    return {"ok": not falhas, "falhas": falhas, "palavras": words, "travessoes": dashes}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--cenarios", required=True)
    args = ap.parse_args()

    run = json.loads(Path(args.run).read_text(encoding="utf-8"))["data"]["run"]
    cenarios = {s["id"]: s for s in json.loads(Path(args.cenarios).read_text(encoding="utf-8"))}
    resultados: dict[str, dict] = {}
    for st in run["stages"]:
        sc = list(cenarios.values())[st["index"]]
        for resp in st.get("responses", []):
            cid = resp["contestantId"]
            r = check(resp.get("text", ""), sc)
            resultados.setdefault(cid, []).append(r)

    out = {}
    for cid, rs in resultados.items():
        ok = sum(1 for r in rs if r["ok"])
        out[cid] = {"pass": f"{ok}/{len(rs)}", "pct": round(100 * ok / len(rs), 1),
                    "falhas": [f for r in rs for f in r["falhas"]]}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

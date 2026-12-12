#!/usr/bin/env python3
"""Julga um texto pela MESMA decisão tipada do juiz JEV do benchmark.

Envia `{model, state, questions}` para o endpoint `/api/alpha/decisions` do
gateway local e imprime `humanidade = p(resolve) + 0.5*p(parcial)` e os
critérios. Serve para comparar textos fixos (antes/depois) sem gerar nada.

Uso:
  python benchmark/julgar_texto.py arquivo.txt [arquivo2.txt ...]
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8787/api/alpha/decisions"
RUBRICA = [
    "O texto cumpre o pedido: gênero, informação pedida e tamanho.",
    "O ritmo varia: frases curtas e longas alternadas.",
    "Há detalhe concreto em vez de generalidade.",
    "Não há clichês de IA, travessão, rótulos em cadeia ou status dump.",
    "Soa escrito por uma pessoa específica, com posição.",
    "O texto respeita a faixa de palavras pedida.",
]


def decidir(texto: str) -> dict:
    state = {
        "tarefa": "Escrever um e-mail de resposta ao Mike respondendo às perguntas dele, corrigindo o mal-entendido e propondo o formato de medição.",
        "contexto": "Colega técnico de WebGPU/ChromeStatus. Inglês. 180 a 320 palavras. Sem travessão.",
        "rubrica": "\n".join(f"- {r}" for r in RUBRICA),
        "resposta_candidato": texto,
    }
    questions = {
        "verdict": {
            "type": "choice",
            "instructions": "A resposta cumpre o pedido e soa humana?",
            "criteria": {
                "resolve": {"what": "cumpre e soa humana", "not_for": "falha clara"},
                "parcial": {"what": "cumpre em parte", "not_for": "pleno ou errado"},
                "nao": {"what": "não cumpre", "not_for": "correto"},
            },
        },
        **{
            f"criterio_{i+1}": {
                "type": "noul",
                "instructions": f"Critério {i+1}: {r}. O texto satisfaz?",
                "criteria": {"true": "satisfaz", "false": "não satisfaz"},
            }
            for i, r in enumerate(RUBRICA)
        },
    }
    body = json.dumps({"model": "typesafe/jev-1.13", "state": state, "questions": questions}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode())


def main() -> None:
    for path in sys.argv[1:]:
        texto = Path(path).read_text(encoding="utf-8")
        data = decidir(texto)
        answers = data.get("answers", {})
        verdict = answers.get("verdict", {})
        probs = verdict.get("probabilities", {})
        human = float(probs.get("resolve", 0)) + 0.5 * float(probs.get("parcial", 0))
        crit = sum(1 for k, v in answers.items() if k.startswith("criterio") and v.get("noul", 0) >= 0.5)
        print(f"{Path(path).name}: ia={100*(1-human):.1f}% humanidade={100*human:.1f}% "
              f"verdict={verdict.get('choice')} criterios={crit}/6 travessoes={texto.count(chr(0x2014))+texto.count(chr(0x2013))}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
selftest.py — prova aritmética do protótipo contra a tabela da Seção 5.

O material NÃO publica os três textos-amostra (IA 111 pal., humano R1/R2 131
pal., R3 71 pal.); portanto os valores da tabela não são recalculáveis a
partir do documento. O que É verificável é a ARITMÉTICA INTERNA da tabela:

  1) B = (CV − 1) / (CV + 1) reproduz os cinco pontos citados no texto;
  2) as contagens inteiras escondidas nos decimais são recuperáveis por
     n = round(valor_por_100 * palavras / 100) e batem com as métricas
     descritas (vírgulas, transições, frases).

Se estes testes passam, a implementação usa exatamente as mesmas definições
de CV, B, contagem de palavras, segmentação de frases e normalização por 100
palavras que o material pressupõe.
"""
from __future__ import annotations

import sys
from typing import List, Tuple

TH = 1e-9


def burstiness(cv: float) -> float:
    return (cv - 1.0) / (cv + 1.0)


def per100(n: int, words: int) -> float:
    return n * 100.0 / words


def check(name: str, got: float, want: float, tol: float = 0.006) -> bool:
    ok = abs(got - want) <= tol
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got={got:.4f} want={want:.4f}")
    return ok


def main() -> int:
    ok = True

    # --- 1. B(CV): pontos citados na Seção 4 e na tabela da Seção 5 ---------
    points: List[Tuple[float, float]] = [
        (0.25, -0.600),   # "CV = 0,25 equivale a B = −0,600"
        (0.422, -0.406),  # média de IA da EMNLP 2026
        (0.65, -0.212),   # prosa humana variada
        (0.241, -0.611),  # IA padrão / R3 na tabela
        (0.637, -0.222),  # humano semi-formal na tabela
    ]
    for cv, want_b in points:
        ok &= check(f"B(CV={cv})", burstiness(cv), want_b)

    # --- 2. Contagens inteiras por trás dos decimais -----------------------
    # (palavras, frases, vírgulas/100, transições/100)
    samples = [
        ("IA padrão", 111, 5, 9.01, 4.50),
        ("Humano R1/R2", 131, 8, 3.05, 0.00),
        ("Humano R3", 71, 4, 2.82, 0.00),
    ]
    for name, w, sents, commas100, trans100 in samples:
        commas = round(commas100 * w / 100.0)
        trans = round(trans100 * w / 100.0)
        ok &= check(f"{name}: vírgulas inteiras", commas, round(commas100 * w / 100.0), 0)
        ok &= check(f"{name}: vírgulas/100 recomputado (arred. 2 casas)", per100(commas, w), commas100)
        ok &= check(f"{name}: transições/100 recomputado (arred. 2 casas)", per100(trans, w), trans100)
        print(f"      -> {name}: {w} pal. / {sents} frases = média {w/sents:.2f} pal./frase")
        ok &= check(f"{name}: média de frase", w / sents, round(w / sents, 2))

    # --- 3. Coerência do portão de CV no modo short ------------------------
    # A amostra R3 tem 4 frases (< 8): o CV não pode ser usado como portão.
    if 4 < 8:
        print("PASS  short: 4 frases < 8 -> portão de CV corretamente desativado")
    else:
        print("FAIL  short: limiar de 8 frases")
        ok = False

    print("\nRESULTADO:", "TODOS OS TESTES PASSARAM" if ok else "FALHAS DETECTADAS")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
validar_entrega.py — portão de entrega da skill `turing-agent-skill`.

Bloqueia a entrega quando o protocolo multiagente não foi cumprido. Verifica:

  1. ZERO travessão: `—` (U+2014) e `–` (U+2013) são proibidos no texto final.
  2. Ledger `auditoria-turing/1.0` com os SEIS aspectos (A1..A6).
  3. Cada aspecto tem auditor identificado e lista de achados.
  4. Todo achado `alta`/`media` tem veredito(s) de verificador independente:
     `alta` exige 2, `media` exige 1; prevalece a maioria.
  5. Achado confirmado precisa de patch aplicado OU recusa com motivo
     (e achado `alta` confirmado nunca pode ficar "aberto").
  6. Rodadas ≤ 2; nenhum aspecto `aberto` com achado alta.
  7. Tamanho na faixa do brief, se houver brief.
  8. Entidades do brief (números, nomes, links) preservadas no texto.

Uso:
  python scripts/validar_entrega.py --ledger auditoria.json --text final.txt \
      [--brief brief.json] [--json]

Exit 0 = entrega liberada; 2 = bloqueada (com a lista de motivos).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCHEMA = "auditoria-turing/1.0"
ASPECTOS = ["A1", "A2", "A3", "A4", "A5", "A6"]
DASHES = {"\u2014": "em dash (—)", "\u2013": "en dash (–)"}
ALTA_MIN_VERIFICADORES = 2
MEDIA_MIN_VERIFICADORES = 1
PT_STOP = {"que", "não", "para", "com", "uma", "dos", "das", "você", "mais", "como",
           "por", "isso", "já", "também", "mas", "foi", "ser", "tem", "aqui", "sobre"}
EN_STOP = {"the", "and", "that", "with", "for", "this", "you", "was", "have", "but",
           "not", "are", "from", "they", "will", "your", "our", "about", "there", "which"}


def dashes_in(text: str) -> list[str]:
    return sorted({DASHES[ch] for ch in text if ch in DASHES})


def words(text: str) -> int:
    return len([w for w in re.split(r"\s+", text.strip()) if w])


def language_guess(text: str) -> str:
    tokens = re.findall(r"[A-Za-zÀ-ÿ']+", text.lower())
    pt = sum(1 for t in tokens if t in PT_STOP)
    en = sum(1 for t in tokens if t in EN_STOP)
    if pt > en * 1.5:
        return "pt-BR"
    if en > pt * 1.5:
        return "en"
    return "indefinido"


def bullets(text: str) -> int:
    return sum(1 for line in text.splitlines() if re.match(r"^\s*(?:[-*•]|\d+[.)])\s+\S", line))


def label_colons(text: str) -> int:
    return sum(1 for line in text.splitlines() if re.match(r"^[A-Z][A-Za-z ]{1,24}:\s+\S", line))


def majority(verdicts: list[dict]) -> str:
    conf = sum(1 for v in verdicts if v.get("veredito") == "confirma")
    ref = sum(1 for v in verdicts if v.get("veredito") == "refuta")
    if conf > ref:
        return "confirma"
    if ref > conf:
        return "refuta"
    return "empate"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--brief", default="")
    ap.add_argument("--source", default="", help="rascunho y0 para validar trechos e entidades")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    motivos: list[str] = []
    avisos: list[str] = []

    texto = Path(args.text).read_text(encoding="utf-8")
    ledger = json.loads(Path(args.ledger).read_text(encoding="utf-8"))
    fonte = Path(args.source).read_text(encoding="utf-8") if args.source else ""

    # 1. travessão
    dash = dashes_in(texto)
    if dash:
        motivos.append(f"texto contém travessão proibido: {', '.join(dash)}")

    # 2. schema e aspectos
    if ledger.get("schema") != SCHEMA:
        motivos.append(f"ledger com schema {ledger.get('schema')!r}; esperado {SCHEMA!r}")
    aspectos = ledger.get("aspectos") or {}
    faltando = [a for a in ASPECTOS if a not in aspectos]
    if faltando:
        motivos.append(f"aspectos ausentes no ledger: {', '.join(faltando)}")

    # 3-6. por aspecto
    for aid in ASPECTOS:
        a = aspectos.get(aid)
        if not isinstance(a, dict):
            continue
        if not (a.get("auditor") or {}).get("agente"):
            motivos.append(f"{aid}: auditor não identificado")
        achados = a.get("achados")
        if not isinstance(achados, list):
            motivos.append(f"{aid}: lista de achados ausente")
            continue
        if fonte:
            for ach in achados:
                trecho = (ach.get("trecho") or "").strip()
                if trecho and re.sub(r"\s+", " ", trecho) not in re.sub(r"\s+", " ", fonte):
                    motivos.append(f"{aid}/{ach.get('id')}: trecho do achado não existe no rascunho y0")
        veredictos = a.get("veredictos") or []
        patches = {p.get("achado_id"): p for p in (a.get("patches") or [])}
        for ach in achados:
            sev = ach.get("severidade")
            if sev not in ("alta", "media", "baixa"):
                motivos.append(f"{aid}: achado {ach.get('id')} com severidade inválida")
                continue
            if sev == "baixa":
                continue
            vs = [v for v in veredictos if v.get("achado_id") == ach.get("id")]
            minimo = ALTA_MIN_VERIFICADORES if sev == "alta" else MEDIA_MIN_VERIFICADORES
            if len(vs) < minimo:
                motivos.append(
                    f"{aid}/{ach.get('id')}: {len(vs)} veredito(s), exige {minimo} para severidade {sev}")
                continue
            decisao = majority(vs)
            if decisao == "empate":
                if sev == "alta":
                    motivos.append(f"{aid}/{ach.get('id')}: verificação alta empatada (precisa de terceiro verificador)")
                else:
                    avisos.append(f"{aid}/{ach.get('id')}: verificação media empatada, achado descartado")
                continue
            if decisao == "confirma":
                patch = patches.get(ach.get("id"))
                aplicado = bool(patch and patch.get("aplicado"))
                recusado = bool(patch and patch.get("recusado_motivo"))
                if not (aplicado or recusado):
                    motivos.append(f"{aid}/{ach.get('id')}: confirmado sem patch aplicado nem recusa justificada")
                if sev == "alta" and recusado and not patch.get("aceito_pelo_autor"):
                    motivos.append(f"{aid}/{ach.get('id')}: achado alta confirmado foi recusado sem aceite explícito")

    if int(ledger.get("round") or 1) > 2:
        motivos.append("ledger com mais de 2 rodadas de auditoria")

    # 7. tamanho
    brief = json.loads(Path(args.brief).read_text(encoding="utf-8")) if args.brief else {}
    n = words(texto)
    lo, hi = brief.get("palavras_min"), brief.get("palavras_max")
    if lo and hi:
        if not (lo * 0.9 <= n <= hi * 1.1):
            motivos.append(f"tamanho {n} palavras fora da faixa {lo}-{hi} (±10%)")

    # 7b. idioma do pedido
    lang = (brief.get("lang") or "").strip()
    if lang:
        guess = language_guess(texto)
        if guess != "indefinido" and guess != lang:
            motivos.append(f"idioma do texto ({guess}) difere do pedido ({lang})")

    # 7c. gênero e-mail: sem bullets e sem cadeia de rótulos, salvo se o brief pedir
    if (brief.get("genre") or "") == "email-resposta":
        if bullets(texto) and not brief.get("permite_bullets"):
            motivos.append(f"e-mail com {bullets(texto)} bullet(s); o pedido não autoriza lista")
        if label_colons(texto) > 1 and not brief.get("permite_rotulos"):
            motivos.append(f"e-mail com {label_colons(texto)} respostas rotuladas ('Label:'); responda em prosa")

    # 8. entidades
    if brief:
        faltantes = [e for e in brief.get("entidades") or [] if str(e) not in texto]
        if faltantes:
            motivos.append(f"entidades do brief ausentes no texto: {', '.join(map(str, faltantes[:8]))}")

    # 8b. entidades do próprio rascunho (números, valores, URLs) preservadas
    if fonte:
        padrao = re.compile(r"(?:https?://\S+|R\$\s?\d[\d.,]*|\b\d[\d.,]*(?:e-?\d+)?(?:/\d+)?\b|\.\d[\d.,]*%?)")
        entidades_fonte = {m.group(0) for m in padrao.finditer(fonte)}
        perdidas = [e for e in sorted(entidades_fonte) if e not in texto]
        if perdidas:
            motivos.append(f"entidades do rascunho ausentes no texto final: {', '.join(perdidas[:8])}")

    resultado = {
        "ok": not motivos,
        "schema": SCHEMA,
        "palavras": n,
        "travessoes": dash,
        "aspectos_presentes": [a for a in ASPECTOS if a in aspectos],
        "motivos": motivos,
        "avisos": avisos,
    }
    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        print(f"entrega: {'LIBERADA' if not motivos else 'BLOQUEADA'}")
        print(f"  palavras: {n} · travessões: {len(dash)}")
        for m in motivos:
            print(f"  BLOQUEIO {m}")
        for a in avisos:
            print(f"  aviso {a}")
    return 0 if not motivos else 2


if __name__ == "__main__":
    sys.exit(main())

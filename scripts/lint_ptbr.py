"""
lint_ptbr.py — linter determinístico PT-BR da skill `turing-agent-skill`.

Implementa a Seção 5 do material: contagem de palavras e banda de ±10%, CV de
frase, Burstiness de Goh-Barabási (B), MATTR, root_ttr (--deep), pontuação por
100 palavras, léxico Tiers 1–3, gerúndios em cadeia, paralelismo negativo,
travessões, artefatos de chatbot, 33 pares mínimos e preservação de entidades.

Núcleo sem dependências obrigatórias (re, math, statistics, json). O modo
--deep tenta spaCy pt_core_news_sm e degrada graciosamente. Saída: JSON no
stdout; com --gate, exit 2 reprova (contrato de hook) e 0 aprova.

Uso:
    python scripts/lint_ptbr.py texto.txt --mode medium --register R1
    python scripts/lint_ptbr.py y1.txt --gate --baseline y0.txt --mode medium
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SCHEMA = "ptbr-linter/1.0"
VERSION = "1.0.0"

# 1. Contratos de modo e registro (Seção 4 do material)
MODES: Dict[str, Dict[str, Any]] = {
    # alvo padrão, faixa do modo, tolerância, mínimo de frases p/ CV, parágrafos
    "short":  {"target": 90,   "range": (40, 140),   "tol": 0.10, "cv_min_sent": None, "paragraphs": (1, 2)},
    "medium": {"target": 380,  "range": (220, 550),  "tol": 0.10, "cv_min_sent": 8,    "paragraphs": (3, 6)},
    "long":   {"target": 1400, "range": (800, 2200), "tol": 0.10, "cv_min_sent": 8,    "paragraphs": (8, 18)},
}
REGISTERS = ("R0", "R1", "R2", "R3")

# Limiares. [MATERIAL] = declarado no material; [COMPLETADO] = calibração
# inicial proposta aqui porque o material não fixa o número.
TH = {
    "cv_min": 0.48,                     # [MATERIAL §4] alvo CV >= 0.48
    "cv_band": (0.50, 0.75),            # [MATERIAL §4] faixa humana típica
    "b_min": -0.35,                     # [MATERIAL §4] B de Goh-Barabási
    "trigram_repeat_max": 0.05,         # [MATERIAL §4] modo long
    "tier2_cluster_per_par": 2,         # [MATERIAL §2] cluster >= 2/parágrafo
    "short_probe_max_words": 8,         # [MATERIAL §4] >= 1 frase <= 8 palavras
    "max_findings": 12,                 # [MATERIAL §5] Subagent 1: máx. 12
    "tau_deg": 0.5,                     # [MATERIAL §5] tolerância do G_surf
    "commas_per_100w_max": 6.0,         # [COMPLETADO] (amostras: IA 9.01 vs 2.8-3.05)
    "transitions_per_100w_max": 2.0,    # [COMPLETADO]
    "em_dash_max": 0,                   # regra dura: ZERO travessão (—) e meia-risca (–)
    "decorative_markup_max": 3,         # [COMPLETADO] negrito + bullets
    "paragraph_cv_min": 0.15,           # [COMPLETADO] evita blocos simétricos
}

# 2. Léxicos (Seção 2 do material; lista completa em references/ptbr-tells.md)
# Tier 1 — alerta imediato; uma ocorrência já justifica edição.
TIER1 = [
    r"mergulh(?:ar|e|ando)\s+(?:em|no|na|fundo)", 'tape[çc]aria',
    r"cen[áa]rio\s+em\s+constante\s+evolu[çc][ãa]o",
    r"mundo\s+cada\s+vez\s+mais\s+conectado", r"papel\s+crucial", 'meticulos[oa]s?',
    'imprescind[íi]vel', 'inestim[áa]vel', 'desbloque(?:ar|ia|ando)',
    'catalisador(?:a|as)?', r"testemunho\s+(?:de|do|da)",
    r"jornada\s+(?:de|do|da|transformadora)",
]
# Tier 2 — alerta em cluster (>= 2 por parágrafo).
TIER2 = [
    'robust[oa]s?', 'abrangente', 'multifacetad[oa]', 'alavanc(?:ar|ando|ou)',
    'potencializ(?:ar|ando|ou)', 'intrincad[oa]', 'ecossistema', 'hol[íi]stic[oa]',
    'sinergia', 'paradigma',
]
# Tier 3 — densidade de intensificadores vagos e adjetivação inflada.
TIER3 = [
    'extremamente', 'incrivelmente', 'significativamente', 'verdadeiramente',
    'profundamente', 'absolutamente', 'fundamental(?:mente)?', 'essencial(?:mente)?',
    'crucial(?:mente)?', 'relevante(?:mente)?',
]

# Transições formulaicas — "frases clichê / 100 palavras".
TRANSITIONS = [
    r"al[ée]m\s+disso", r"por\s+outro\s+lado", r"em\s+suma", r"vale\s+ressaltar",
    r"cabe\s+destacar", r"[ée]\s+importante\s+notar", r"nesse\s+sentido",
    r"diante\s+do\s+exposto", r"em\s+conclus[ãa]o", 'adicionalmente',
    r"nesse\s+contexto", r"em\s+[úu]ltima\s+an[áa]lise", r"vale\s+lembrar",
    r"[ée]\s+fundamental\s+destacar", r"de\s+forma\s+geral",
]

# Artefatos de chatbot (Dimensão 6).
CHATBOT = [
    r"espero\s+que\s+(?:isso\s+)?ajude", r"[óo]tima\s+pergunta",
    r"com\s+certeza\s*[!.]", r"excelente\s+ponto", r"claro,?\s+aqui\s+est[áa]",
    r"como\s+posso\s+ajudar",
    r"se\s+precisar(?:es)?,?\s+estou\s+[àa]\s+disposi[çc][ãa]o",
    r"minha\s+data\s+de\s+corte", r"como\s+modelo\s+de\s+linguagem",
]

# Paralelismo negativo ("Not X, but Y") e staging.
NEG_PARALLEL = [
    r"n[ãa]o\s+(?:se\s+trata|é)\s+(?:apenas|s[óo]|somente)",
    r"n[ãa]o\s+(?:apenas|s[óo]|somente)\b[^.!?]{0,120}?\bmas\s+(?:tamb[ée]m\b)?",
    r"n[ãa]o\s+estou\s+dizendo\s+que",
]
STAGING = [
    r"o\s+resultado\s*\?", r"e\s+isso\s+muda\s+tudo",
    r"especialistas\s+(?:apontam|dizem|afirmam)", r"apesar\s+dos\s+desafios",
    r"o\s+futuro\s+[ée]\s+promissor", r"em\s+um\s+mundo\s+cada\s+vez",
]

# 3. Política ortográfica (Seção 3 do material)
# 3.1 Perda de ~ ou ç: formas que NÃO existem em português -> erro duro.
TIL_CEDILLA_LOSS = {
    'nao': 'não', 'coracao': 'coração', 'atencao': 'atenção',
    'informacao': 'informação', 'acao': 'ação', 'organizacao': 'organização',
    'solucao': 'solução', 'inovacao': 'inovação', 'educacao': 'educação',
    'comunicacao': 'comunicação', 'comeca': 'começa', 'comecou': 'começou',
    'preco': 'preço', 'servico': 'serviço', 'espaco': 'espaço', 'esforco': 'esforço',
    'forca': 'força', 'crianca': 'criança', 'criancas': 'crianças',
    'mudanca': 'mudança', 'licenca': 'licença', 'consequencia': 'consequência',
    'frequencia': 'frequência', 'urgencia': 'urgência', 'agencia': 'agência',
    'audiencia': 'audiência', 'paciencia': 'paciência', 'inteligencia': 'inteligência',
    'experiencia': 'experiência',
}

# 3.2 As 27 palavras de altíssima frequência relaxáveis (R2 --loose / R3).
SAFE27 = {
    'voce': 'você', 'tambem': 'também', 'ninguem': 'ninguém', 'alguem': 'alguém',
    'alem': 'além', 'atraves': 'através', 'facil': 'fácil', 'dificil': 'difícil',
    'otimo': 'ótimo', 'logico': 'lógico', 'basico': 'básico', 'rapido': 'rápido',
    'proximo': 'próximo', 'ultimo': 'último', 'unico': 'único', 'possivel': 'possível',
    'impossivel': 'impossível', 'necessario': 'necessário', 'horario': 'horário',
    'video': 'vídeo', 'pagina': 'página', 'musica': 'música', 'cafe': 'café',
    'ja': 'já', 'so': 'só', 'saude': 'saúde', 'saida': 'saída',
}
SAFE27_ACCENTED = {v: k for k, v in SAFE27.items()}  # acentuada -> relaxada

# 3.3 Os 33 pares mínimos. O material exige bloqueio da omissão, mas NÃO define
# um algoritmo determinístico de desambiguação (a forma sem acento costuma ser
# palavra válida). O linter emite CENSO de candidatos; o veto é do Subagent 3.
PAIRS33: List[Tuple[str, str]] = [
    ("é", "e"), ("está", "esta"), ("dá", "da"), ("nós", "nos"), ("pôr", "por"),
    ("pôde", "pode"), ("têm", "tem"), ("vêm", "vem"), ("país", "pais"),
    ("público", "publico"), ("dúvida", "duvida"), ("análise", "analise"),
    ("prática", "pratica"), ("prático", "pratico"), ("crítica", "critica"),
    ("cópia", "copia"), ("fábrica", "fabrica"), ("história", "historia"),
    ("secretária", "secretaria"), ("sábia", "sabia"), ("sabiá", "sabia"),
    ("avô", "avo"), ("avó", "avo"), ("negócio", "negocio"),
    ("número", "numero"), ("cálculo", "calculo"), ("trânsito", "transito"),
    ("líquido", "liquido"), ("médico", "medico"), ("amará", "amara"),
    ("falará", "falara"), ("carnê", "carne"), ("cocô", "coco"),
    ("doído", "doido"), ("até", "ate"),
]
# Subconjunto de alto risco mas de baixo ruído: formas cujo par sem acento é
# substantivo/adjetivo comum, não função gramatical onipresente.
PAIRS33_CENSUS = {
    'pais', 'publico', 'duvida', 'analise', 'pratica', 'pratico', 'critica', 'copia',
    'fabrica', 'historia', 'secretaria', 'sabia', 'avo', 'negocio', 'numero', 'calculo',
    'transito', 'liquido', 'medico', 'carne', 'coco', 'doido', 'ate',
}

# 4. Utilidades de texto
WORD_RE = re.compile(r"[0-9]+(?:[.,][0-9]+)*|[^\W\d_]+(?:[-'][^\W\d_]+)*", re.UNICODE)
SENT_SPLIT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
HEADING_RE = re.compile(r"(?m)^#{1,6}\s+.*$")


def words(text: str) -> List[str]:
    return WORD_RE.findall(text)


def style_text(raw: str) -> str:
    """Remove cercas de código e headings: eles não entram nas métricas."""
    t = FENCE_RE.sub(" ", raw)
    t = HEADING_RE.sub(" ", t)
    return t


def sentences(text: str) -> List[str]:
    parts = SENT_SPLIT.split(text)
    out: List[str] = []
    for p in parts:
        for q in re.split(r"\n{2,}", p):
            q = q.strip()
            if len(words(q)) >= 2:
                out.append(q)
    return out


def paragraphs(text: str) -> List[str]:
    out = []
    for block in re.split(r"\n\s*\n", text):
        b = block.strip()
        if b and len(words(b)) >= 8 and not b.startswith(("#", "```", "|")):
            out.append(b)
    return out


def count_patterns(text: str, patterns: Sequence[str]) -> int:
    n = 0
    for pat in patterns:
        n += len(re.findall(r"\b(?:%s)\b" % pat, text, flags=re.IGNORECASE))
    return n


def spans_of(text: str, patterns: Sequence[str], limit: int = 5) -> List[str]:
    found: List[str] = []
    for pat in patterns:
        for m in re.finditer(r"\b(?:%s)\b" % pat, text, flags=re.IGNORECASE):
            s = m.group(0)
            if s not in found:
                found.append(s)
            if len(found) >= limit:
                return found
    return found


def mattr(tokens: Sequence[str], window: int = 50) -> float:
    """MATTR: média da TTR em janelas móveis de `window` tokens."""
    toks = [t.lower() for t in tokens]
    n = len(toks)
    if n == 0:
        return 0.0
    w = min(window, n)
    if n <= w:
        return len(set(toks)) / n
    vals = [len(set(toks[i:i + w])) / w for i in range(n - w + 1)]
    return statistics.mean(vals)


def trigram_repeat(tokens: Sequence[str]) -> float:
    """Proporção de trigramas repetidos sobre o total de trigramas."""
    toks = [t.lower() for t in tokens]
    if len(toks) < 3:
        return 0.0
    tri = list(zip(toks, toks[1:], toks[2:]))
    c = Counter(tri)
    repeated = sum(v - 1 for v in c.values() if v > 1)
    return repeated / len(tri)


def sentence_lengths(text: str) -> List[int]:
    return [len(words(s)) for s in sentences(text)]


def cv_and_burstiness(lengths: Sequence[int]) -> Tuple[float, float, float, float]:
    """Retorna (média, desvio-padrão amostral, CV, B de Goh-Barabási).

    B = (σ − μ) / (σ + μ), equivalente a (CV − 1) / (CV + 1). O material
    exige reportar CV e B explicitamente para impedir calibração invertida.
    """
    if not lengths:
        return 0.0, 0.0, 0.0, 0.0
    mu = statistics.mean(lengths)
    sd = statistics.stdev(lengths) if len(lengths) > 1 else 0.0
    cv = (sd / mu) if mu else 0.0
    b = ((sd - mu) / (sd + mu)) if (sd + mu) else 0.0
    return mu, sd, cv, b


def moving_window_cv(text: str, window: int = 10) -> Tuple[float, int]:
    """Menor CV em janelas móveis de `window` frases (modo long)."""
    lens = sentence_lengths(text)
    if len(lens) < window:
        return (cv_and_burstiness(lens)[2], len(lens))
    worst = 1e9
    for i in range(len(lens) - window + 1):
        cv = cv_and_burstiness(lens[i:i + window])[2]
        worst = min(worst, cv)
    return worst, window


def normalize_for_lookup(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip()


# 5. Verificação de preservação de entidades (--verify)
ENTITY_PATTERNS = {
    "numeros": re.compile(r"\b\d+(?:[.,]\d+)*%?\b"),
    "moeda": re.compile(r"R\$\s?\d[\d.,]*"),
    "datas": re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{4}\b"),
    "urls": re.compile(r"https?://\S+"),
    "emails": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
}
MONTHS = ("janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|"
          "outubro|novembro|dezembro")
MONTH_RE = re.compile(r"\b(?:%s)\b" % MONTHS, re.IGNORECASE)
CAP_RE = re.compile(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ÿ]{2,}\b")
SENT_START_WORDS = {
    "O", "A", "Os", "As", "Um", "Uma", "Uns", "Umas", "Este", "Esta", "Esse",
    "Essa", "Isso", "Ele", "Ela", "Eles", "Elas", "Nós", "Você", "Vocês",
    "Mas", "Porém", "Contudo", "Então", "Assim", "Além", "Também", "Quando",
    "Se", "Como", "Para", "Com", "Sem", "Depois", "Antes", "Hoje", "Agora",
    "No", "Na", "Nos", "Nas", "De", "Do", "Da", "Em", "E", "Ou", "Que",
}


def entities(text: str) -> Dict[str, set]:
    out: Dict[str, set] = {}
    for name, pat in ENTITY_PATTERNS.items():
        out[name] = set(pat.findall(text))
    out["meses"] = set(m.group(0) for m in MONTH_RE.finditer(text))
    proper = set()
    for s in sentences(text):
        toks = words(s)
        for i, tok in enumerate(toks):
            if i == 0 or tok in SENT_START_WORDS:
                continue
            if CAP_RE.fullmatch(tok):
                proper.add(tok)
    out["nomes_proprios"] = proper
    return out


def verify_entities(baseline: str, candidate: str) -> Dict[str, Any]:
    base, cand = entities(baseline), entities(candidate)
    missing, invented = {}, {}
    for key in base:
        miss = sorted(base[key] - cand.get(key, set()))
        new = sorted(cand.get(key, set()) - base[key])
        if miss:
            missing[key] = miss
        if new:
            invented[key] = new
    return {
        "ok": not missing and not invented,
        "missing": missing,
        "invented": invented,
    }


# 6. Achados (contrato de saída: trecho exato, categoria, severidade, sugestão)
def finding(code: str, span: str, severity: str, suggestion: str,
            metric: Optional[str] = None, value: Optional[float] = None) -> Dict[str, Any]:
    return {
        "code": code,
        "span": normalize_for_lookup(span)[:160],
        "severity": severity,
        "suggestion": suggestion,
        "metric": metric,
        "value": value,
    }


def cluster_per_paragraph(text: str, patterns: Sequence[str]) -> Tuple[int, int]:
    """(parágrafos com cluster, maior cluster encontrado)."""
    hit, worst = 0, 0
    for p in paragraphs(text):
        n = count_patterns(p, patterns)
        worst = max(worst, n)
        if n >= TH["tier2_cluster_per_par"]:
            hit += 1
    return hit, worst


def gerund_chains(text: str) -> Tuple[int, List[str]]:
    """Frases com >= 2 gerúndios (cadeia '..., destacando..., garantindo...')."""
    chains, samples = 0, []
    for s in sentences(text):
        g = re.findall(r"\b[^\W\d_]{3,}ndo\b", s, flags=re.IGNORECASE)
        if len(g) >= 2:
            chains += 1
            if len(samples) < 3:
                samples.append(s[:160])
    return chains, samples


def punctuation_counts(text: str) -> Dict[str, int]:
    return {
        "virgulas": text.count(","),
        "pontos": text.count("."),
        "ponto_virgula": text.count(";"),
        "dois_pontos": text.count(":"),
        "travessoes": text.count("—") + text.count("–"),
        "exclamacoes": text.count("!"),
        "interrogacoes": text.count("?"),
    }


def counted(text: str, count: int) -> float:
    w = len(words(text))
    return round(count * 100.0 / w, 2) if w else 0.0


def orthography(text: str, register: str, loose: bool) -> Dict[str, Any]:
    toks = [t.lower() for t in words(text)]
    freq = Counter(toks)
    til_loss = {k: {"count": freq[k], "fix": v}
                for k, v in TIL_CEDILLA_LOSS.items() if freq.get(k)}
    safe_used = {k: {"count": freq[k], "fix": v}
                 for k, v in SAFE27.items() if freq.get(k)}
    # consistência: forma acentuada e relaxada no mesmo texto
    mixed = {}
    for acc, plain in SAFE27_ACCENTED.items():
        if freq.get(acc) and freq.get(plain):
            mixed[acc] = {"acentuada": freq[acc], "relaxada": freq[plain]}
    census = {k: freq[k] for k in PAIRS33_CENSUS if freq.get(k)}
    return {
        "til_cedilha_perdidos": til_loss,
        "safe27_usados": safe_used,
        "safe27_permitido": _safe27_allowed(register, loose),
        "safe27_inconsistencia": mixed,
        "pares33_censo": census,
        "pares33_total": sum(census.values()),
    }


def _safe27_allowed(register: str, loose: bool) -> bool:
    """R0/R1 exigem acentuação padrão; R2 só com --loose; R3 é solto por padrão."""
    if register in ("R0", "R1"):
        return False
    if register == "R2":
        return bool(loose)
    return True  # R3


def paragraph_symmetry(text: str) -> Dict[str, Any]:
    counts = [len(words(p)) for p in paragraphs(text)]
    if len(counts) < 3:
        return {"n": len(counts), "cv": 0.0, "symmetric": False}
    mean = statistics.mean(counts)
    sd = statistics.stdev(counts)
    cv = sd / mean if mean else 0.0
    symmetric = cv < TH["paragraph_cv_min"]
    return {"n": len(counts), "cv": round(cv, 3), "symmetric": symmetric,
            "lengths": counts}


# 7. Modo --deep (spaCy opcional; nunca obrigatório)
def deep_metrics(text: str) -> Dict[str, Any]:
    try:
        import spacy  # type: ignore
        nlp = spacy.load("pt_core_news_sm")
    except Exception as exc:  # pragma: no cover - ambiente sem spaCy
        return {"available": False, "reason": f"{type(exc).__name__}: {exc}"}

    doc = nlp(text)
    depth = 0
    for sent in doc.sents:
        stack = [(sent.root, 1)]
        while stack:
            tok, d = stack.pop()
            depth = max(depth, d)
            stack.extend((c, d + 1) for c in tok.children)
    lemmas = [t.lemma_.lower() for t in doc if t.is_alpha]
    root_ttr = (len(set(lemmas)) / len(lemmas)) if lemmas else 0.0
    pron1 = sum(1 for t in doc if t.pos_ == "PRON" and t.morph.get("Person") == ["1"])
    alpha = sum(1 for t in doc if t.is_alpha) or 1
    return {
        "available": True,
        "root_ttr": round(root_ttr, 3),
        "max_dependency_depth": depth,
        "pronomes_1a_pessoa_por_100p": round(pron1 * 100.0 / alpha, 2),
    }


# 8. Relatório
def build_report(raw: str, mode: str, register: str, loose: bool,
                 gate: bool, baseline: Optional[str], deep: bool) -> Dict[str, Any]:
    cfg = MODES[mode]
    text = style_text(raw)
    toks = words(text)
    n_words = len(toks)
    target = cfg["target"]
    delta = (n_words - target) / target if target else 0.0
    within = abs(delta) <= cfg["tol"]
    sents = sentences(text)
    lengths = [len(words(s)) for s in sents]
    mu, sd, cv, b = cv_and_burstiness(lengths)
    cv_active = cfg["cv_min_sent"] is not None and len(lengths) >= cfg["cv_min_sent"]
    punct = punctuation_counts(text)
    tier1 = count_patterns(text, TIER1)
    tier2 = count_patterns(text, TIER2)
    tier3 = count_patterns(text, TIER3)
    transitions = count_patterns(text, TRANSITIONS)
    chatbot = count_patterns(text, CHATBOT)
    neg = count_patterns(text, NEG_PARALLEL)
    staging = count_patterns(text, STAGING)
    chains, chain_samples = gerund_chains(text)
    tier2_par, tier2_worst = cluster_per_paragraph(text, TIER2)
    tri_rep = trigram_repeat(toks)
    para = paragraph_symmetry(text)
    orth = orthography(text, register, loose)
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", text))
    bullets = len(re.findall(r"(?m)^\s*[-*•]\s+", text))
    numbered = len(re.findall(r"(?m)^\s*\d+[.)]\s+", text))

    findings: List[Dict[str, Any]] = []

    # --- Portão de tamanho -------------------------------------------------
    if not within:
        findings.append(finding(
            "SIZE_OUT_OF_BAND",
            f"{n_words} palavras (alvo {target}, banda {int(target*0.9)}–{int(target*1.1)})",
            "alta", "Reescrever para a banda de ±10% antes de qualquer edição.",
            "palavras", float(n_words)))

    # --- Portão de cadência ------------------------------------------------
    if mode == "short":
        short_probe = [l for l in lengths if l <= TH["short_probe_max_words"]]
        if not short_probe:
            findings.append(finding(
                "SHORT_NO_CONTRAST",
                "nenhuma frase ≤ 8 palavras",
                "media",
                "Criar ao menos uma frase curta (contraste mínimo no modo short).",
                "short_probe", 0.0))
        if tier1 > 0:
            findings.append(finding(
                "TIER1_IN_SHORT", f"{tier1} ocorrência(s) Tier 1",
                "alta", "Modo short não admite clichê Tier 1: substituir.",
                "tier1", float(tier1)))
    elif cv_active:
        if cv < TH["cv_min"]:
            findings.append(finding(
                "CV_LOW", f"CV={cv:.3f} (B={b:.3f})",
                "alta", "Variar comprimento de frase: quebrar bloco metronômico.",
                "cv", round(cv, 3)))
        elif cv > TH["cv_band"][1]:
            findings.append(finding(
                "CV_HIGH", f"CV={cv:.3f}",
                "baixa", "Variação excessiva: verificar se há fragmentos empilhados.",
                "cv", round(cv, 3)))

    # --- Léxico e retórica -------------------------------------------------
    if tier1:
        findings.append(finding(
            "TIER1_LEXICON", "; ".join(spans_of(text, TIER1, 4)),
            "alta", "Substituir por verbo ou substantivo concreto.",
            "tier1", float(tier1)))
    if tier2_par:
        findings.append(finding(
            "TIER2_CLUSTER", f"{tier2_par} parágrafo(s), cluster máx. {tier2_worst}",
            "media", "Dispersar ou trocar o jargão inflado do parágrafo.",
            "tier2", float(tier2)))
    if transitions > 0 and counted(text, transitions) > TH["transitions_per_100w_max"]:
        findings.append(finding(
            "TRANSITIONS_DENSE",
            "; ".join(spans_of(text, TRANSITIONS, 4)),
            "media", "Cortar transições formulaicas: justapor as ideias.",
            "transicoes_100p", counted(text, transitions)))
    if neg >= 2:
        findings.append(finding(
            "NEGATIVE_PARALLELISM", f"{neg} ocorrência(s)",
            "alta", "Trocar 'não é X, mas Y' por afirmação direta.",
            "neg_parallel", float(neg)))
    if staging:
        findings.append(finding(
            "STAGING", "; ".join(spans_of(text, STAGING, 3)),
            "alta", "Encenar menos, afirmar mais: remover o palco retórico.",
            "staging", float(staging)))

    # --- Sintaxe -----------------------------------------------------------
    if chains >= 2:
        findings.append(finding(
            "GERUND_CHAIN", chain_samples[0] if chain_samples else f"{chains} frases",
            "alta", "Substituir o gerúndio decorativo por oração finita.",
            "gerund_chains", float(chains)))
    elif chains == 1:
        findings.append(finding(
            "GERUND_CHAIN_SOFT", chain_samples[0] if chain_samples else "1 frase",
            "baixa", "Avaliar se o gerúndio acrescenta causa ou só decora.",
            "gerund_chains", 1.0))

    # --- Formatação --------------------------------------------------------
    if punct["travessoes"] > TH["em_dash_max"]:
        findings.append(finding(
            "EM_DASH", f"{punct['travessoes']} travessão(ões) — proibido: use vírgula, parêntese ou ponto",
            "alta", "Reescrever a frase sem travessão: vírgula, parêntese, dois-pontos ou ponto.",
            "travessoes", float(punct["travessoes"])))
    if bold + bullets + numbered >= TH["decorative_markup_max"]:
        findings.append(finding(
            "DECORATIVE_MARKUP", f"{bold} negritos, {bullets} bullets, {numbered} numerados",
            "media", "Converter listas decorativas em prosa quando o fluxo permitir.",
            "markup", float(bold + bullets + numbered)))
    if counted(text, punct["virgulas"]) > TH["commas_per_100w_max"]:
        findings.append(finding(
            "COMMA_DENSITY", f"{counted(text, punct['virgulas'])} vírgulas/100p",
            "media", "Eliminar vírgulas que só segmentam respiração artificial.",
            "virgulas_100p", counted(text, punct["virgulas"])))
    if chatbot:
        findings.append(finding(
            "CHATBOT_ARTIFACT", "; ".join(spans_of(text, CHATBOT, 3)),
            "alta", "Remover resíduo de assistente: não é fala humana.",
            "chatbot", float(chatbot)))

    # --- Estrutura ---------------------------------------------------------
    if mode in ("medium", "long") and para["symmetric"]:
        findings.append(finding(
            "PARAGRAPH_SYMMETRY", f"CV de parágrafos={para['cv']:.3f} em {para['n']} blocos",
            "media", "Assimetrizar: um bloco curto de 1–2 frases + blocos densos.",
            "paragraph_cv", para["cv"]))
    if mode == "long":
        if tri_rep >= TH["trigram_repeat_max"]:
            findings.append(finding(
                "TRIGRAM_REPEAT", f"{tri_rep:.3f} de trigramas repetidos",
                "media", "Reescrever repetições e checar redundância entre seções.",
                "trigram_repeat", round(tri_rep, 3)))
        worst_cv, win = moving_window_cv(text)
        if win == 10 and worst_cv < TH["cv_min"]:
            findings.append(finding(
                "WINDOW_CV_LOW", f"janela de 10 frases com CV={worst_cv:.3f}",
                "media", "Ritmar a seção: a janela local colapsou em cadência uniforme.",
                "window_cv", round(worst_cv, 3)))

    # --- Ortografia --------------------------------------------------------
    if orth["til_cedilha_perdidos"]:
        sample = ", ".join(f"{k}→{v['fix']}" for k, v in
                           list(orth["til_cedilha_perdidos"].items())[:5])
        findings.append(finding(
            "TIL_CEDILLA_LOSS", sample, "alta",
            "Restaurar ~ e ç: proteção absoluta em todos os registros (salvo ASCII explícito).",
            "til_cedilha", float(sum(v["count"] for v in orth["til_cedilha_perdidos"].values()))))
    if orth["safe27_usados"] and not orth["safe27_permitido"]:
        sample = ", ".join(f"{k}→{v['fix']}" for k, v in
                           list(orth["safe27_usados"].items())[:5])
        findings.append(finding(
            "ACCENT_RELAX_FORBIDDEN", sample, "alta",
            f"Registro {register} exige acentuação padrão: restaurar acentos.",
            "safe27", float(sum(v["count"] for v in orth["safe27_usados"].values()))))
    if orth["safe27_inconsistencia"]:
        findings.append(finding(
            "ACCENT_RELAX_INCONSISTENT",
            ", ".join(list(orth["safe27_inconsistencia"])[:4]), "media",
            "Manter consistência lexical: não alternar acentuada e relaxada.",
            "safe27_mixed", float(len(orth["safe27_inconsistencia"]))))
    if orth["pares33_total"]:
        findings.append(finding(
            "PAIRS33_CENSUS",
            ", ".join(f"{k}×{v}" for k, v in list(orth["pares33_censo"].items())[:6]),
            "baixa",
            "Censo para o Subagent 3 decidir: o linter não desambigua par mínimo.",
            "pares33", float(orth["pares33_total"])))

    # --- Verificação de preservação (y0 -> y1) -----------------------------
    verification = None
    if baseline is not None:
        verification = verify_entities(baseline, raw)
        if not verification["ok"]:
            findings.append(finding(
                "ENTITY_DRIFT",
                f"faltando={list(verification['missing'])[:3]} novos={list(verification['invented'])[:3]}",
                "alta", "Rollback do trecho: número, data, valor ou nome foi alterado.",
                "entidades", 1.0))

    order = {"alta": 0, "media": 1, "baixa": 2}
    findings.sort(key=lambda f: order.get(f["severity"], 3))
    counts = Counter(f["severity"] for f in findings)

    gate_reasons: List[str] = []
    if gate:
        if not within:
            gate_reasons.append(f"palavras {n_words} fora da banda ±10% de {target}")
        if tier1 > 0:
            gate_reasons.append(f"{tier1} clichê(s) Tier 1")
        if chatbot:
            gate_reasons.append(f"{chatbot} artefato(s) de chatbot")
        if orth["til_cedilha_perdidos"]:
            gate_reasons.append("perda de ~ ou ç")
        if cv_active and cv < TH["cv_min"]:
            gate_reasons.append(f"CV {cv:.3f} < {TH['cv_min']}")
        if verification is not None and not verification["ok"]:
            gate_reasons.append("deriva de entidades vs. baseline")

    report: Dict[str, Any] = {
        "schema": SCHEMA,
        "linter_version": VERSION,
        "meta": {
            "mode": mode,
            "register": register,
            "loose": loose,
            "target_words": target,
            "band": [int(target * (1 - cfg["tol"])), int(target * (1 + cfg["tol"]))],
            "mode_range": list(cfg["range"]),
            "words": n_words,
            "delta_pct": round(delta * 100, 2),
            "within_band": within,
            "sentences": len(lengths),
            "paragraphs": len(paragraphs(text)),
            "cv_active": cv_active,
        },
        "metrics": {
            "mean_sentence_words": round(mu, 2),
            "sd_sentence_words": round(sd, 2),
            "cv": round(cv, 3),
            "burstiness_b": round(b, 3),
            "cv_band": list(TH["cv_band"]),
            "b_min": TH["b_min"],
            "mattr": round(mattr(toks), 3),
            "root_ttr": None,
            "trigram_repeat": round(tri_rep, 3),
            "punctuation": {k: {"count": v, "per_100w": counted(text, v)}
                            for k, v in punct.items()},
            "tier1": tier1,
            "tier2": tier2,
            "tier3": tier3,
            "tier2_paragraphs": tier2_par,
            "transitions": {"count": transitions,
                            "per_100w": counted(text, transitions)},
            "chatbot_artifacts": chatbot,
            "negative_parallelism": neg,
            "staging": staging,
            "gerund_chains": chains,
            "bold": bold,
            "bullets": bullets,
            "numbered": numbered,
            "paragraphs": para,
            "orthography": orth,
        },
        "findings": findings[: TH["max_findings"] * 3],
        "counts": {
            "alta": counts.get("alta", 0),
            "media": counts.get("media", 0),
            "baixa": counts.get("baixa", 0),
        },
        "gate": {"active": gate, "pass": not gate_reasons, "reasons": gate_reasons},
    }
    if deep:
        report["deep"] = deep_metrics(text)
        if report["deep"].get("available"):
            report["metrics"]["root_ttr"] = report["deep"]["root_ttr"]
    if verification is not None:
        report["verify"] = verification

    # Contrato de parada: o editor só roda com ao menos uma flag alta/média.
    report["edit_required"] = counts.get("alta", 0) + counts.get("media", 0) > 0
    return report


# 9. CLI
def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Linter determinístico PT-BR (0 tokens de LLM).")
    ap.add_argument("path", help="arquivo de texto a auditar ('-' para stdin)")
    ap.add_argument("--mode", choices=sorted(MODES), default="medium")
    ap.add_argument("--register", choices=REGISTERS, default="R1")
    ap.add_argument("--loose", action="store_true",
                    help="permite os 27 relaxamentos em R2 (R3 já é solto)")
    ap.add_argument("--gate", action="store_true",
                    help="contrato de hook: exit 2 quando o portão reprova")
    ap.add_argument("--baseline", help="arquivo y0 para --verify de entidades")
    ap.add_argument("--deep", action="store_true",
                    help="tenta spaCy pt_core_news_sm (opcional)")
    ap.add_argument("--pretty", action="store_true", help="JSON indentado")
    args = ap.parse_args(argv)

    if args.path == "-":
        raw = sys.stdin.read()
    else:
        with open(args.path, encoding="utf-8") as fh:
            raw = fh.read()
    baseline = None
    if args.baseline:
        with open(args.baseline, encoding="utf-8") as fh:
            baseline = fh.read()

    report = build_report(raw, args.mode, args.register, args.loose,
                          args.gate, baseline, args.deep)
    print(json.dumps(report, ensure_ascii=False,
                     indent=2 if args.pretty else None))
    if args.gate and not report["gate"]["pass"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())


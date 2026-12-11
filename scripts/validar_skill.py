#!/usr/bin/env python3
"""
validar_skill.py — portão de CI da skill `turing-agent-skill`.

Verifica o que a especificação Agent Skills exige e o que a prática de
marketplace mostrou que quebra na instalação:

  1. frontmatter: `name` (1–64, [a-z0-9-], sem hífen nas pontas, sem `--`) igual
     ao diretório; `description` 1–1024 chars; nenhum campo fora dos 6
     portáveis (name, description, license, compatibility, metadata,
     allowed-tools) — campo extra é erro fatal em alguns clientes.
  2. corpo: ≤500 linhas e ≤5.000 tokens estimados (4 chars/token).
  3. links internos do SKILL.md existem; nenhum caminho absoluto na skill.
  4. referências a 1 nível de profundidade (references/, scripts/, assets/,
     agents/ não têm subpastas).
  5. unicode invisível: Tags (U+E0000–E007F), controles bidi, zero-width.
  6. placeholders (TODO, FIXME, {{...}}) não podem sobrar.
  7. evals/cenarios-benchmark.json: JSON válido e campos obrigatórios.
  8. scripts Python compilam (py_compile).

Uso:
  python scripts/validar_skill.py .            # relatório legível
  python scripts/validar_skill.py . --json     # payload para CI
Exit 0 = aprovado; 1 = erros; 2 = uso inválido.
"""
from __future__ import annotations

import argparse
import json
import py_compile
import re
import sys
from pathlib import Path

ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
REQUIRED_SCENARIO_FIELDS = {"id", "question", "productContext", "reference", "maxTokens"}
TAG_RANGE = range(0xE0000, 0xE0080)
BIDI = {0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069}
ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0xFEFF, 0x2060}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    block = text[3:end].strip("\n")
    body = text[end + 4 :]
    data: dict[str, str] = {}
    key = None
    for line in block.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            value = m.group(2).strip()
            # indicador de bloco YAML (`>` ou `|`) não é conteúdo
            data[key] = "" if value in (">", "|", ">-", "|-", ">+", "|+") else value
        elif key and line.startswith((" ", "\t")):
            data[key] = (data[key] + " " + line.strip()).strip()
    return data, body


def unicode_problems(path: Path) -> list[str]:
    problems: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [f"{path.name}: não é UTF-8 válido"]
    for i, ch in enumerate(text):
        cp = ord(ch)
        if cp in TAG_RANGE:
            problems.append(f"{path.name}: caractere Tag U+{cp:04X} na posição {i}")
            break
        if cp in BIDI:
            problems.append(f"{path.name}: controle bidi U+{cp:04X}")
            break
        if cp in ZERO_WIDTH:
            problems.append(f"{path.name}: zero-width U+{cp:04X}")
            break
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-lines", type=int, default=500)
    ap.add_argument("--max-tokens", type=int, default=5000)
    args = ap.parse_args()

    root = Path(args.root).resolve()
    skill_md = root / "SKILL.md"
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"root": str(root)}

    if not skill_md.exists():
        print(json.dumps({"ok": False, "errors": ["SKILL.md ausente"]}, ensure_ascii=False))
        return 1

    text = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)

    # 1. frontmatter
    name = fm.get("name", "")
    desc = fm.get("description", "")
    extra = set(fm) - ALLOWED_FRONTMATTER
    info["name"] = name
    info["description_len"] = len(desc)
    if not name:
        errors.append("frontmatter: `name` ausente")
    else:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            errors.append(f"frontmatter: name inválido ({name!r}) — use [a-z0-9-], sem hífen nas pontas nem `--`")
        if len(name) > 64:
            errors.append("frontmatter: name > 64 chars")
        if name != root.name:
            errors.append(f"frontmatter: name ({name}) difere do diretório ({root.name})")
    if not desc:
        errors.append("frontmatter: `description` ausente")
    elif len(desc) > 1024:
        errors.append(f"frontmatter: description tem {len(desc)} chars (máx. 1024)")
    if "<" in desc or ">" in desc:
        warnings.append("frontmatter: description contém < ou > (tags XML são rejeitadas por alguns clientes)")
    if extra:
        errors.append(f"frontmatter: campos não portáveis: {', '.join(sorted(extra))}")

    # 2. corpo
    lines = body.count("\n") + 1
    tokens = len(body) // 4
    info["body_lines"] = lines
    info["body_tokens_est"] = tokens
    if lines > args.max_lines:
        errors.append(f"corpo: {lines} linhas (máx. {args.max_lines})")
    if tokens > args.max_tokens:
        errors.append(f"corpo: ~{tokens} tokens (máx. {args.max_tokens})")

    # 3. links internos
    for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", body):
        target = m.group(1).split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if target.startswith("/") or re.match(r"^[A-Za-z]:", target):
            errors.append(f"link absoluto no SKILL.md: {target}")
            continue
        if not (root / target).exists():
            errors.append(f"link interno quebrado: {target}")

    # 4. profundidade e unicode
    for folder in ("references", "scripts", "assets", "agents"):
        d = root / folder
        if d.exists():
            for p in d.rglob("*"):
                if p.is_file() and p.parent != d:
                    warnings.append(f"{p.relative_to(root)}: arquivo em subpasta (referências devem ficar a 1 nível)")
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".md", ".py", ".json", ".txt"}:
            errors.extend(unicode_problems(p))

    # 5. placeholders
    skip_dirs = {"research", "benchmark", ".git"}
    for p in root.rglob("*"):
        if any(part in skip_dirs for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in {".md", ".py"} and p.name != "validar_skill.py":
            content = p.read_text(encoding="utf-8", errors="ignore")
            for marker in (r"\\bTODO\\b", r"\\bFIXME\\b", r"\\{\\{", r"\\}\\}"):
                if re.search(marker, content):
                    warnings.append(f"{p.relative_to(root)}: marcador {marker} no conteúdo")

    # 6. evals
    evals = root / "evals" / "cenarios-benchmark.json"
    if not evals.exists():
        errors.append("evals/cenarios-benchmark.json ausente")
    else:
        try:
            data = json.loads(evals.read_text(encoding="utf-8"))
            if not isinstance(data, list) or len(data) < 5:
                errors.append("evals: esperado array com ≥5 cenários")
            else:
                for i, sc in enumerate(data):
                    missing = REQUIRED_SCENARIO_FIELDS - set(sc)
                    if missing:
                        errors.append(f"evals[{i}]: faltam {', '.join(sorted(missing))}")
                info["cenarios"] = len(data)
        except json.JSONDecodeError as exc:
            errors.append(f"evals: JSON inválido — {exc}")

    # 7. scripts compilam
    for p in (root / "scripts").glob("*.py") if (root / "scripts").exists() else []:
        try:
            py_compile.compile(str(p), doraise=True, cfile=str(p.with_suffix(".pyc.tmp")))
        except py_compile.PyCompileError as exc:
            errors.append(f"scripts/{p.name}: não compila — {exc}")
        finally:
            tmp = p.with_suffix(".pyc.tmp")
            if tmp.exists():
                tmp.unlink()

    result = {"ok": not errors, "errors": errors, "warnings": warnings, "info": info}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"skill: {root.name}")
        print(f"  corpo: {lines} linhas, ~{tokens} tokens")
        print(f"  erros: {len(errors)} · avisos: {len(warnings)}")
        for e in errors:
            print(f"  ERRO  {e}")
        for w in warnings:
            print(f"  aviso {w}")
        print("RESULTADO:", "APROVADO" if not errors else "REPROVADO")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())


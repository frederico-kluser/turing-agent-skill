from pathlib import Path

p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\scripts\lint_ptbr.py")
t = p.read_text(encoding="utf-8")

old = '"em_dash_max": 1,                   # [COMPLETADO] (humanos PT-BR: 0 travessões)'
new = '"em_dash_max": 0,                   # regra dura: ZERO travessão (—) e meia-risca (–)'
assert old in t, "constante em_dash_max não encontrada"
t = t.replace(old, new)

old2 = '''            "EM_DASH", f"{punct['travessoes']} travessões",'''
new2 = '''            "EM_DASH", f"{punct['travessoes']} travessão(ões) — proibido: use vírgula, parêntese ou ponto",'''
assert old2 in t, "finding EM_DASH não encontrado"
t = t.replace(old2, new2)

old3 = '''            "media", "Trocar travessão duplo por vírgula, parêntese ou ponto.",'''
new3 = '''            "alta", "Reescrever a frase sem travessão: vírgula, parêntese, dois-pontos ou ponto.",'''
assert old3 in t, "severidade do EM_DASH não encontrada"
t = t.replace(old3, new3)

p.write_text(t, encoding="utf-8")
print("linter atualizado: em_dash_max=0, severidade alta")

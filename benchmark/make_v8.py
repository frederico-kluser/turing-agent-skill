from pathlib import Path

src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v6.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v8.md")
t = src.read_text(encoding="utf-8")

old = ("2. Varie o ritmo de verdade. Cada parágrafo tem uma frase curta (3 a 8 palavras) com sujeito e verbo — não um fragmento nominal. "
       "Se duas frases seguidas passarem de 20 palavras, quebre uma delas. Alterne três escalas: 3–8, 10–18 e 25–35 palavras. "
       "Parágrafos com tamanhos diferentes entre si.")
new = ("2. Varie o ritmo de verdade. Cada parágrafo tem uma frase curta (3 a 8 palavras) com sujeito e verbo — não um fragmento nominal. "
       "Se duas frases seguidas passarem de 20 palavras, quebre uma delas. Não emende três frases do mesmo tamanho: "
       "alterne curta, média e longa, sem escala fixa. Parágrafos com tamanhos diferentes entre si.")
assert old in t
t = t.replace(old, new)
dst.write_text(t, encoding="utf-8")
print("v8 gravado:", len(t), "chars")

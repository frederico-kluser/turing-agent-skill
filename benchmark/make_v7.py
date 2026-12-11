import re
from pathlib import Path

src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v6.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v7.md")
t = src.read_text(encoding="utf-8")

old = ("2. Varie o ritmo de verdade. Cada parágrafo tem uma frase curta (3 a 8 palavras) com sujeito e verbo — não um fragmento nominal. "
       "Se duas frases seguidas passarem de 20 palavras, quebre uma delas. Alterne três escalas: 3–8, 10–18 e 25–35 palavras. "
       "Parágrafos com tamanhos diferentes entre si.")
new = ("2. Varie o ritmo de verdade. Cada parágrafo tem uma frase curta (3 a 8 palavras) com sujeito e verbo — não um fragmento nominal. "
       "Se duas frases seguidas passarem de 20 palavras, quebre uma delas. Mas não escreva em staccato: nunca emende três frases curtas seguidas — "
       "depois de duas curtas, escreva uma de 25 a 35 palavras ligando as ideias com \"porque\", \"mas\", \"que\" ou \"quando\". "
       "Alterne três escalas: 3–8, 10–18 e 25–35 palavras. Parágrafos com tamanhos diferentes entre si.")
assert old in t, "regra 2 não encontrada"
t = t.replace(old, new)

old2 = "(c) sobrou algum fragmento nominal empilhado para dar ênfase?"
new2 = "(c) sobrou algum fragmento nominal empilhado para dar ênfase? há três frases curtas seguidas, sem nenhuma longa entre elas?"
assert old2 in t, "autochecagem c não encontrada"
t = t.replace(old2, new2)

dst.write_text(t, encoding="utf-8")
print("v7 gravado:", len(t), "chars")

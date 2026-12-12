from pathlib import Path
src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v14.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v15.md")
t = src.read_text(encoding="utf-8")
anchor = "8. Corte o que sobra. Adjetivo sem perda factual sai. Frase que só prepara a próxima sai. Advérbio em -mente quase sempre sai."
add = anchor + "\n9. Cumpra a faixa de palavras como requisito. Se o pedido pede de 230 a 320, escreva pelo menos 230. Desenvolva cada resposta em duas ou três frases e inclua um parágrafo com o contexto do teste. Se o texto ficar abaixo do mínimo, acrescente evidência ou contexto que já esteja no pedido, sem inventar dado."
assert anchor in t
t = t.replace(anchor, add)
dst.write_text(t, encoding="utf-8")
print("v15 ok", len(t))

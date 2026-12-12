from pathlib import Path
src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v15.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v16.md")
t = src.read_text(encoding="utf-8")
old = "9. Cumpra a faixa de palavras como requisito. Se o pedido pede de 230 a 320, escreva pelo menos 230. Desenvolva cada resposta em duas ou três frases e inclua um parágrafo com o contexto do teste. Se o texto ficar abaixo do mínimo, acrescente evidência ou contexto que já esteja no pedido, sem inventar dado."
new = ("9. Cumpra a faixa de palavras como requisito, não como sugestão. Conte as palavras antes de entregar: abaixo do mínimo é falha. "
       "Cada pergunta do interlocutor recebe duas ou três frases, não uma. Inclua um parágrafo com o contexto do teste e a consequência de cada resposta. "
       "Se faltar palavras, desenvolva a evidência que já está no pedido; não encha com adjetivo, opinião genérica ou repetição.")
assert old in t
t = t.replace(old, new)
dst.write_text(t, encoding="utf-8")
print("v16 ok", len(t))

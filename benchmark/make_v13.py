from pathlib import Path
src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v12.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v13.md")
t = src.read_text(encoding="utf-8")
anchor = "REGRA DURA: nunca use travessão (U+2014) nem meia-risca (U+2013), em nenhum idioma. Use vírgula, parênteses, dois-pontos ou reescreva a frase. O caractere é proibido no texto final."
add = anchor + "\n\nIDIOMA: responda no idioma do pedido. Pedido em inglês, texto em inglês. Pedido em português, texto em português. Nunca traduza o pedido nem misture os dois idiomas.\n\nFATOS: use só o que está no pedido. Se faltar um número, data, nome ou prazo, diga o que falta em vez de inventar. Não acrescente detalhe que ninguém forneceu."
assert anchor in t
t = t.replace(anchor, add)
dst.write_text(t, encoding="utf-8")
print("v13 ok", len(t))

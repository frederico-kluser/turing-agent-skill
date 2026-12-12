from pathlib import Path
src = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v13.md")
dst = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\references\prompt-core-v14.md")
t = src.read_text(encoding="utf-8")
old = "IDIOMA: responda no idioma do pedido. Pedido em inglês, texto em inglês. Pedido em português, texto em português. Nunca traduza o pedido nem misture os dois idiomas."
new = ("IDIOMA DO TEXTO = IDIOMA DA PERGUNTA DO USUÁRIO. Estas instruções estão em português, mas isso não define o idioma da resposta. "
       "Se a pergunta do usuário estiver em inglês, escreva TODO o texto em inglês, sem uma palavra em português. "
       "Se estiver em português, escreva em português. Nunca misture os dois idiomas e nunca traduza a pergunta.")
assert old in t
t = t.replace(old, new)
old2 = "FATOS: use só o que está no pedido. Se faltar um número, data, nome ou prazo, diga o que falta em vez de inventar. Não acrescente detalhe que ninguém forneceu."
new2 = ("FATOS: use só o que está no pedido. Se faltar um número, data, nome ou prazo, diga o que falta em vez de inventar. "
        "Não acrescente detalhe, prazo, valor ou consequência que ninguém forneceu. Se o pedido diz que o prazo continua, não escreva que mudou.")
assert old2 in t
t = t.replace(old2, new2)
dst.write_text(t, encoding="utf-8")
print("v14 ok", len(t))

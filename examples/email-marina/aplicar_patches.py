from pathlib import Path

root = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina")
src = (root / "original.txt").read_text(encoding="utf-8")

patches = [
    # A2 resolve a contradição do prazo e a condição; A1-1 fica coberto por ele.
    ("P-A2-1",
     "O prazo de 15 de março continua mantido para a migração, mas o cenário de banco lento falhou nos testes de homologação e precisa de mais duas semanas.",
     "O prazo de 15 de março continua mantido para a migração se a Carla aprovar o orçamento até sexta. Sem essa aprovação, a migração fica para 29 de março. O cenário de banco lento falhou nos testes de homologação e o ajuste pede mais duas semanas."),
    ("P-A2-2",
     "O orçamento extra de 12 mil reais é aprovado pela diretora Carla.",
     "O orçamento extra de 12 mil reais ainda não foi aprovado: a decisão é da diretora Carla."),
    # Corta a repetição (e, com ela, a justificativa abstrata de A4-3).
    ("P-A1-2",
     " A falha nesse cenário específico exige o prazo adicional para garantir a estabilidade da operação.",
     ""),
    ("P-A4-4", "A minha decisão é focar", "Decidi focar"),
    ("P-A1-4",
     "Eu sigo monitorando os registros de erro até amanhã cedo para fechar o relatório técnico.",
     "Na sexta eu trago a resposta da Carla. O prazo de 15 de março só se mantém com a aprovação dela."),
    # Formato de e-mail (portão): vocativo e assinatura.
    ("G1", "O prazo de 15 de março continua", "Marina,\n\nO prazo de 15 de março continua"),
    ("G2", "O prazo de 15 de março só se mantém com a aprovação dela.",
     "O prazo de 15 de março só se mantém com a aprovação dela.\n\nAbraço, Frederico"),
]

out = src
for pid, old, new in patches:
    assert old in out, f"trecho de {pid} não encontrado"
    out = out.replace(old, new)

for ch in ("\u2014", "\u2013"):
    assert ch not in out, f"ainda há {ch!r} no texto"

(root / "y1.txt").write_text(out, encoding="utf-8")
print("y1 PT gravado:", len(out.split()), "palavras · travessões:", out.count("\u2014") + out.count("\u2013"))
print("patches:", ", ".join(p[0] for p in patches))

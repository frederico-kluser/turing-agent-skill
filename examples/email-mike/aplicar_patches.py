from pathlib import Path

root = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike")
src = (root / "original.txt").read_text(encoding="utf-8")

# Ordem importa: A4-2 altera o trecho que A1-1 usa.
patches = [
    ("A4-1", "Good — that answers both.", "Good: that answers both."),
    ("A4-2", "One question before they land — is there a shape you want independent measurements in?",
     "One question before they land. Is there a shape you want independent measurements in?"),
    ("A4-3", "choice 2–26, score 2–11", "choice 2-26, score 2-11"),
    ("A2-5", "because longer queues hang WebKit", "because longer queues seem to hang WebKit"),
    ("A2-6", "That ledger is the only number anyone can publish.",
     "That ledger is the only number I can publish."),
    ("A2-7", "The 4× gap", "The roughly 4× gap"),
    ("A1-1", "One question before they land. Is there a shape you want independent measurements in?",
     "One note before they land. I'll put independent measurements in the shared benchmark shape, unless you want a different one."),
    # patches do portão (formato): removem a cadeia de rótulos e a linha de avaliador
    ("G6", "Good: that answers both.\n\n", ""),
    ("G1", "Confidence: mine already returns the raw top probability, so nothing changes here.",
     "The confidence value already returns the raw top probability, so nothing changes here."),
    ("G2", "Memory: 644 MB of F16 weights land at",
     "On memory, 644 MB of F16 weights land at"),
    ("G3", "Report and raw JSON: https://", "The report and raw JSON are at https://"),
    ("G4", "Three issues coming: mobile, limits on #5, the confidence text.",
     "I will open three issues next: mobile, limits in #5, the confidence text."),
    ("G5", "One correction: I think you read my last mail as parity measured on iOS. It wasn't.",
     "On the iOS point, I think you read my last mail as parity measured on iOS. It wasn't."),
]

out = src
for pid, old, new in patches:
    assert old in out, f"trecho de {pid} não encontrado"
    out = out.replace(old, new)

for ch in ("\u2014", "\u2013"):
    assert ch not in out, f"ainda há {ch!r} no texto"

(root / "y1.txt").write_text(out, encoding="utf-8")
print("y1 gravado:", len(out.split()), "palavras · travessões:", out.count("\u2014") + out.count("\u2013"))
print("patches aplicados:", ", ".join(p[0] for p in patches))

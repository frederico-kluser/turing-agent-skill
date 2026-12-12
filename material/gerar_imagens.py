from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUT = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\material\imagens")
OUT.mkdir(parents=True, exist_ok=True)

FONT = r"C:\Windows\Fonts\arial.ttf"
FONTB = r"C:\Windows\Fonts\arialbd.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def center(draw, box, text, font, fill="#111827"):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text(((x0 + x1 - (bb[2] - bb[0])) / 2, (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]),
              text, font=font, fill=fill)


def box(draw, xy, text, fill="#ffffff", outline="#94a3b8", font=None, radius=14, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    center(draw, xy, text, font or f(22))


def arrow(draw, p1, p2, color="#64748b", width=3):
    draw.line([p1, p2], fill=color, width=width)
    # ponta
    import math
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    d = 12
    for s in (-0.45, 0.45):
        draw.line([p2, (p2[0] - d * math.cos(ang + s), p2[1] - d * math.sin(ang + s))], fill=color, width=width)


# ---------------------------------------------------------------- diagrama 1
img = Image.new("RGB", (1400, 1120), "#f8fafc")
d = ImageDraw.Draw(img)
d.text((60, 40), "Turing v2: o laço obrigatório", font=f(38, True), fill="#0f172a")
d.text((60, 92), "Seis auditores, verificação adversarial e um portão que bloqueia a entrega.", font=f(22), fill="#475569")

cx = 700
y = 150
box(d, (cx - 250, y, cx + 250, y + 62), "F0  brief: perguntas, fatos, idioma, faixa", fill="#e0f2fe", font=f(21))
y += 92
box(d, (cx - 250, y, cx + 250, y + 62), "F1  rascunho y0", font=f(21))
y += 92
box(d, (cx - 250, y, cx + 250, y + 62), "F2  linter determinístico (0 token)", fill="#ecfdf5", font=f(21))

# auditores
y += 100
d.rounded_rectangle((80, y, 1320, y + 190), radius=18, fill="#eef2ff", outline="#818cf8", width=2)
d.text((100, y + 12), "F3  seis auditores em paralelo, um aspecto cada", font=f(22, True), fill="#3730a3")
labels = ["A1 pedido", "A2 fatos", "A3 voz", "A4 estilo", "A5 língua", "A6 formato"]
bw, gap = 190, 16
total = len(labels) * bw + (len(labels) - 1) * gap
x = (1400 - total) // 2
for i, lab in enumerate(labels):
    bx = x + i * (bw + gap)
    box(d, (bx, y + 62, bx + bw, y + 150), lab, fill="#ffffff", outline="#6366f1", font=f(21))
y += 230
box(d, (cx - 330, y, cx + 330, y + 62), "F4  verificador adversarial: alta exige 2, maioria decide", fill="#fef3c7", outline="#f59e0b", font=f(20))
y += 92
box(d, (cx - 330, y, cx + 330, y + 62), "F5  corretores por aspecto propõem patches cirúrgicos", fill="#fce7f3", outline="#ec4899", font=f(20))
y += 92
box(d, (cx - 280, y, cx + 280, y + 62), "editor aplica só o que foi confirmado", font=f(21))
y += 92
box(d, (cx - 330, y, cx + 330, y + 62), "F6  reauditoria (máx. 2 ciclos)", fill="#f1f5f9", font=f(21))
y += 92
box(d, (cx - 360, y, cx + 360, y + 80), "F7  portão: ledger + zero travessão + idioma + faixa", fill="#dcfce7", outline="#22c55e", font=f(21, True))
y += 110
box(d, (cx - 200, y, cx + 200, y + 60), "entrega liberada", fill="#166534", outline="#166534", font=f(22, True))
d.text((cx - 190, y + 14), "entrega liberada", font=f(22, True), fill="#ffffff")

# bloqueio
d.rounded_rectangle((1030, 860, 1330, 1030), radius=16, fill="#fee2e2", outline="#ef4444", width=2)
d.text((1050, 882), "Sem ledger,", font=f(22, True), fill="#991b1b")
d.text((1050, 914), "sem veredito ou", font=f(22, True), fill="#991b1b")
d.text((1050, 946), "com travessão:", font=f(22, True), fill="#991b1b")
d.text((1050, 982), "exit 2", font=f(26, True), fill="#991b1b")
arrow(d, (1030, 930), (940, 1000), color="#ef4444")

img.save(OUT / "01-arquitetura.png")

# ---------------------------------------------------------------- diagrama 2
img2 = Image.new("RGB", (1400, 760), "#f8fafc")
d2 = ImageDraw.Draw(img2)
d2.text((60, 40), "Validação: o juiz sozinho não basta", font=f(36, True), fill="#0f172a")
d2.text((60, 90), "Conformidade determinística do e-mail técnico por versão do prompt (0 a 100%).", font=f(21), fill="#475569")

base_y = 620
left, top = 110, 220
w, h = 1000, 380
d2.line([(left, base_y), (left + w, base_y)], fill="#334155", width=3)
vals = [("v11", 0), ("v12", 0), ("v13", 50), ("v14", 50), ("v15", 100)]
colors = ["#fca5a5", "#fca5a5", "#fdba74", "#fdba74", "#22c55e"]
step = w / len(vals)
for i, ((lab, val), col) in enumerate(zip(vals, colors)):
    x = left + i * step + step * 0.2
    bw = step * 0.6
    bh = (val / 100) * h
    d2.rectangle((x, base_y - bh, x + bw, base_y), fill=col)
    d2.text((x + 10, base_y - bh - 34), f"{val}%", font=f(22, True), fill="#0f172a")
    d2.text((x + bw / 2 - 18, base_y + 14), lab, font=f(20, True), fill="#334155")

d2.text((120, 680), "v15 passa idioma, travessão, bullets, rótulos e faixa nos dois cenários.", font=f(20), fill="#475569")
img2.save(OUT / "02-validacao.png")

print("imagens geradas:", [p.name for p in OUT.glob("*.png")])

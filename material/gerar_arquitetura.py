from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

OUT = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\material\imagens")
FONT = r"C:\Windows\Fonts\arial.ttf"
FONTB = r"C:\Windows\Fonts\arialbd.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def center(draw, box, text, font, fill="#111827"):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text(((x0 + x1 - (bb[2] - bb[0])) / 2, (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=font, fill=fill)


def box(draw, xy, text, fill="#ffffff", outline="#94a3b8", font=None, radius=14, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    center(draw, xy, text, font or f(21))


def arrow(draw, p1, p2, color="#64748b", width=3):
    draw.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    d = 13
    for s in (-0.45, 0.45):
        draw.line([p2, (p2[0] - d * math.cos(ang + s), p2[1] - d * math.sin(ang + s))], fill=color, width=width)


W, H = 1400, 1280
img = Image.new("RGB", (W, H), "#f8fafc")
d = ImageDraw.Draw(img)
d.text((60, 34), "Turing v2: o laço obrigatório", font=f(38, True), fill="#0f172a")
d.text((60, 86), "Seis auditores, verificação adversarial e um portão que bloqueia a entrega.", font=f(21), fill="#475569")

cx = 700
y = 140


def step(y, text, fill="#ffffff", outline="#94a3b8", font=None, h=60, half=250):
    global d
    box(d, (cx - half, y, cx + half, y + h), text, fill=fill, outline=outline, font=font or f(21))
    return y + h


top = step(y, "F0  brief: perguntas, fatos, idioma, faixa", fill="#e0f2fe")
y2 = step(top + 44, "F1  rascunho y0")
y3 = step(y2 + 44, "F2  linter determinístico (0 token)", fill="#ecfdf5")
arrow(d, (cx, top), (cx, top + 44))
arrow(d, (cx, y2), (cx, y2 + 44))

# F3
y4 = y3 + 48
d.rounded_rectangle((70, y4, 1330, y4 + 190), radius=18, fill="#eef2ff", outline="#818cf8", width=2)
d.text((92, y4 + 12), "F3  seis auditores em paralelo, um aspecto cada", font=f(22, True), fill="#3730a3")
labels = ["A1 pedido", "A2 fatos", "A3 voz", "A4 estilo", "A5 língua", "A6 formato"]
bw, gap = 188, 14
total = len(labels) * bw + (len(labels) - 1) * gap
x = (W - total) // 2
for i, lab in enumerate(labels):
    bx = x + i * (bw + gap)
    box(d, (bx, y4 + 62, bx + bw, y4 + 150), lab, fill="#ffffff", outline="#6366f1")
arrow(d, (cx, y3), (cx, y4))

y5 = y4 + 232
box(d, (cx - 330, y5, cx + 330, y5 + 60), "F4  verificação adversarial: alta exige 2, maioria decide", fill="#fef3c7", outline="#f59e0b", font=f(20))
y6 = step(y5 + 98, "F5  corretores por aspecto propõem patches cirúrgicos", fill="#fce7f3", outline="#ec4899", font=f(20), half=330)
y7 = step(y6 + 44, "editor aplica só o que foi confirmado", half=280)
y8 = step(y7 + 44, "F6  reauditoria (máx. 2 ciclos)", fill="#f1f5f9", half=330)
arrow(d, (cx, y5 + 60), (cx, y5 + 98))
arrow(d, (cx, y6), (cx, y6 + 44))
arrow(d, (cx, y7), (cx, y7 + 44))

y9 = y8 + 52
box(d, (cx - 360, y9, cx + 360, y9 + 76), "F7  portão: ledger + zero travessão + idioma + faixa", fill="#dcfce7", outline="#22c55e", font=f(21, True))
arrow(d, (cx, y8), (cx, y9))

y10 = y9 + 100
box(d, (cx - 190, y10, cx + 190, y10 + 58), "entrega", fill="#166534", outline="#166534", font=f(22, True))
d.text((cx - 46, y10 + 14), "entrega", font=f(22, True), fill="#ffffff")
arrow(d, (cx, y9 + 76), (cx, y10))

# loop de reauditoria
xr = 1330
yloop = y8 + 30
arrow(d, (cx + 330, yloop), (xr + 20, yloop), color="#f59e0b")
d.line([(xr + 20, yloop), (xr + 20, y4 + 95)], fill="#f59e0b", width=3)
arrow(d, (xr + 20, y4 + 95), (x + total - 20, y4 + 95), color="#f59e0b")
d.text((xr - 210, yloop - 30), "se sobrar alta", font=f(17), fill="#b45309")

# bloqueio
bx0, by0 = 60, 980
d.rounded_rectangle((bx0, by0, bx0 + 300, by0 + 150), radius=16, fill="#fee2e2", outline="#ef4444", width=2)
d.text((bx0 + 18, by0 + 18), "Sem ledger,", font=f(21, True), fill="#991b1b")
d.text((bx0 + 18, by0 + 50), "sem veredito ou", font=f(21, True), fill="#991b1b")
d.text((bx0 + 18, by0 + 82), "com travessão:", font=f(21, True), fill="#991b1b")
d.text((bx0 + 18, by0 + 114), "exit 2", font=f(24, True), fill="#991b1b")
arrow(d, (bx0 + 300, by0 + 75), (cx - 360, y9 + 40), color="#ef4444")

img.save(OUT / "01-arquitetura.png")
print("ok")


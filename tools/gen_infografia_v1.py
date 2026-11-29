"""Genera la infografia de mezcla armonica (rueda Camelot) en SVG y PNG.

Uso:  python3 gen_infografia.py
Requisitos: rsvg-convert (brew install librsvg)
Datos: las notas compartidas se calculan sobre las 7 notas de cada escala,
derivando cada relacion del circulo de quintas (numeracion Camelot).
"""
import math
import os
import subprocess

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 2400, 1500
BG, PANEL, INK, MUT, LIME, RULE = "#0B0B0C", "#151517", "#F2F2EF", "#8A8A8F", "#D4FF3A", "#2A2A2E"

C = {"ref": "#D4FF3A", "adj": "#7CD44A", "rel": "#2EC8B0", "adj2": "#F0B429",
     "diag": "#F2762E", "par": "#E0453E", "trit": "#9B2230", "base": "#26262A"}
TN = {"ref": "#0B0B0C", "adj": "#0B0B0C", "rel": "#0B0B0C", "adj2": "#0B0B0C", "diag": "#0B0B0C",
      "par": "#FFF1EF", "trit": "#FFE9EC", "base": "#7E7E86"}

# Relacion de cada codigo Camelot con la referencia 8A (La menor)
REL = {"8A": "ref", "7A": "adj", "9A": "adj", "8B": "rel", "6A": "adj2", "10A": "adj2",
       "7B": "diag", "9B": "diag", "3A": "par", "2A": "trit"}

MAJ = {1: "Si", 2: "Sol♭", 3: "Re♭", 4: "La♭", 5: "Mi♭", 6: "Si♭",
       7: "Fa", 8: "Do", 9: "Sol", 10: "Re", 11: "La", 12: "Mi"}
MIN = {1: "Sol♯m", 2: "Re♯m", 3: "Si♭m", 4: "Fa m", 5: "Do m", 6: "Sol m",
       7: "Re m", 8: "La m", 9: "Mi m", 10: "Si m", 11: "Fa♯m", 12: "Do♯m"}


def pol(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def wedge(cx, cy, r1, r2, a0, a1):
    x0, y0 = pol(cx, cy, r2, a0)
    x1, y1 = pol(cx, cy, r2, a1)
    x2, y2 = pol(cx, cy, r1, a1)
    x3, y3 = pol(cx, cy, r1, a0)
    lg = 1 if a1 - a0 > 180 else 0
    return (f"M{x0:.2f},{y0:.2f} A{r2},{r2} 0 {lg} 1 {x1:.2f},{y1:.2f} "
            f"L{x2:.2f},{y2:.2f} A{r1},{r1} 0 {lg} 0 {x3:.2f},{y3:.2f} Z")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;")


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur + " " + w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" fill="{BG}"/>',
     '<style>text{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}'
     '.h{font-weight:700}.lbl{letter-spacing:2.5px;font-weight:700}</style>']

# ---------- cabecera ----------
s.append(f'<text x="80" y="98" fill="{LIME}" font-size="19" class="lbl">MEZCLA ARMÓNICA · M4 · RUTA DJ HÍBRIDO</text>')
s.append(f'<text x="80" y="176" fill="{INK}" font-size="60" class="h">La rueda Camelot, sus reglas y sus trampas</text>')
s.append(f'<text x="80" y="218" fill="{MUT}" font-size="23">Qué cambia de verdad al cambiar de tonalidad: notas compartidas, no símbolos.</text>')

# ---------- leyenda de colores ----------
legend = [("ref", "misma"), ("adj", "±1"), ("rel", "relativa"), ("adj2", "±2"),
          ("diag", "diagonal"), ("par", "±7"), ("trit", "tritono")]
lx = 82
for col, name in legend:
    s.append(f'<rect x="{lx}" y="252" width="14" height="14" rx="3" fill="{C[col]}"/>')
    s.append(f'<text x="{lx+22}" y="265" fill="{MUT}" font-size="17">{name}</text>')
    lx += 22 + len(name) * 9 + 26

# ---------- rueda ----------
CX, CY = 610, 826
R_OUT, R_B, R_A, R_IN = 372, 290, 208, 142
for n in range(1, 13):
    a0 = -90 + (n - 1) * 30
    a1 = a0 + 30
    mid = a0 + 15
    for ring, (r1, r2) in (("B", (R_B + 5, R_OUT)), ("A", (R_A, R_B - 5))):
        k = f"{n}{ring}"
        rl = REL.get(k, "base")
        op = 0.95 if rl != "base" else 0.42
        s.append(f'<path d="{wedge(CX, CY, r1, r2, a0 + 0.7, a1 - 0.7)}" fill="{C[rl]}" fill-opacity="{op}"/>')
        x, y = pol(CX, CY, (r1 + r2) / 2, mid)
        s.append(f'<text x="{x:.1f}" y="{y+9:.1f}" fill="{TN[rl]}" font-size="26" '
                 f'text-anchor="middle" class="h">{k}</text>')
    x, y = pol(CX, CY, R_OUT + 32, mid)
    s.append(f'<text x="{x:.1f}" y="{y+6:.1f}" fill="{MUT}" font-size="17" text-anchor="middle">{MAJ[n]}/{MIN[n]}</text>')

s.append(f'<circle cx="{CX}" cy="{CY}" r="{R_IN}" fill="{PANEL}" stroke="{RULE}" stroke-width="2"/>')
s.append(f'<text x="{CX}" y="{CY-46}" fill="{MUT}" font-size="15" text-anchor="middle" class="lbl">REFERENCIA</text>')
s.append(f'<text x="{CX}" y="{CY+22}" fill="{LIME}" font-size="76" text-anchor="middle" class="h">8A</text>')
s.append(f'<text x="{CX}" y="{CY+54}" fill="{INK}" font-size="21" text-anchor="middle">La menor · 7/7</text>')
s.append(f'<text x="{CX}" y="{CY+R_OUT+72}" fill="{MUT}" font-size="18" text-anchor="middle">'
         '↻  un paso = una quinta (7 semitonos)   ·   A = menor   ·   B = mayor</text>')
s.append(f'<text x="{CX}" y="{CY+R_OUT+100}" fill="#87878F" font-size="17" text-anchor="middle">'
         'anillo externo: mayor  ·  anillo interno: menor</text>')

# ---------- tabla ----------
TX, TW = 1120, 2320
TY, RH = 300, 92
s.append(f'<text x="{TX}" y="266" fill="{LIME}" font-size="19" class="lbl">LAS SIETE RELACIONES</text>')
s.append(f'<text x="{TX}" y="{TY-18}" fill="{MUT}" font-size="17">relación · uso</text>')
s.append(f'<text x="{TX+330}" y="{TY-18}" fill="{MUT}" font-size="17">comparte</text>')
s.append(f'<text x="{TX+440}" y="{TY-18}" fill="{MUT}" font-size="17">qué cambia</text>')
rows = [
    ("ref", "Misma tonalidad", "continuidad larga", "7/7", "nada: la escala es idéntica"),
    ("adj", "+1 / −1", "la transición segura", "6/7", "una nota: la 7ª o la 4ª"),
    ("rel", "Relativa · A↔B", "cambio de color sin fricción", "7/7", "misma escala; cambia la tónica y el modo"),
    ("adj2", "+2 / −2", "sin melodías encima", "5/7", "dos notas; +2 brillante, −2 oscuro"),
    ("diag", "Diagonal · +1 A→B", "lift perceptible", "6/7", "una nota + cambio de modo"),
    ("par", "+7 / −7 · paralela", "solo con el bajo fuera", "2/7", "todo el material; bajo a un semitono"),
    ("trit", "Tritono · +6", "evitar", "2/7", "choque de todo"),
]
for i, (col, name, when, notes, what) in enumerate(rows):
    y = TY + i * RH
    s.append(f'<line x1="{TX}" y1="{y+RH-16}" x2="{TW}" y2="{y+RH-16}" stroke="{RULE}"/>')
    s.append(f'<rect x="{TX}" y="{y+6}" width="9" height="48" rx="4.5" fill="{C[col]}"/>')
    s.append(f'<text x="{TX+26}" y="{y+30}" fill="{INK}" font-size="25" class="h">{esc(name)}</text>')
    s.append(f'<text x="{TX+26}" y="{y+56}" fill="{MUT}" font-size="17">{esc(when)}</text>')
    s.append(f'<text x="{TX+330}" y="{y+32}" fill="{C[col]}" font-size="25" class="h">{notes}</text>')
    s.append(f'<text x="{TX+440}" y="{y+32}" fill="#D6D6D0" font-size="21">{esc(what)}</text>')

# ---------- cajas 2x2 ----------
BX, BY, BW, BH = [TX, TX + 595], [1010, 1210], 575, 182
s.append(f'<text x="{TX}" y="{BY[0]-26}" fill="{LIME}" font-size="19" class="lbl">LO QUE LA RUEDA NO TE DICE</text>')
boxes = [
    ("FRASEO", "El cambio se oye solo en el límite de frase: cada 8 o 16 compases.", "adj"),
    ("KEY LOCK", "Sin Key Lock, 5,95 % de tempo es un semitono: dos temas estirados distinto dejan de ser compatibles.", "rel"),
    ("DETECCIÓN", "Un 3A mal detectado es peor que ningún dato. Verificá de oído antes de confiar.", "adj2"),
    ("ENERGÍA", "La rueda es tonalidad, no intensidad. Densidad, brillo y arreglo van por otro eje.", "diag"),
]
for i, (t, d, col) in enumerate(boxes):
    x, y = BX[i % 2], BY[i // 2]
    s.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="14" fill="{PANEL}" stroke="{RULE}"/>')
    s.append(f'<text x="{x+26}" y="{y+42}" fill="{C[col]}" font-size="19" class="lbl">{t}</text>')
    for j, ln in enumerate(wrap(d, 44)[:3]):
        s.append(f'<text x="{x+26}" y="{y+82+j*27}" fill="#D6D6D0" font-size="19">{esc(ln)}</text>')

# ---------- pie ----------
s.append(f'<line x1="80" y1="1318" x2="1010" y2="1318" stroke="{RULE}"/>')
s.append(f'<text x="80" y="1356" fill="{MUT}" font-size="18">Notas compartidas calculadas sobre las 7 notas de cada escala, partiendo de La menor y</text>')
s.append(f'<text x="80" y="1382" fill="{MUT}" font-size="18">derivando cada relación del círculo de quintas.</text>')
s.append(f'<text x="80" y="1430" fill="#87878F" font-size="17">Los choques se oyen en el bajo y en las melodías sostenidas. Bajo filtrado = 4–8 compases de libertad.</text>')
s.append(f'<text x="{TW}" y="1400" fill="#87878F" font-size="17" text-anchor="end">Milton · Traktor + Kontrol S3</text>')

svg = "\n".join(s) + "</svg>"
svg_path = os.path.join(OUT, "mezcla-armonica-camelot.svg")
open(svg_path, "w").write(svg)
png_path = os.path.join(OUT, "mezcla-armonica-camelot.png")
subprocess.run(["rsvg-convert", "-w", "3000", svg_path, "-o", png_path], check=True)
print("ok:", png_path)

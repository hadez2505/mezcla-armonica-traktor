"""Infografia v2: que mezclas convienen y cuales no (rueda Camelot).

Todo se calcula: las notas compartidas salen de las escalas, y el veredicto
(4 niveles) sale de dos datos: notas compartidas + distancia del bajo.
Uso: python3 gen_infografia_v2.py   (requiere rsvg-convert)
"""
import math
import os
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
# Las imágenes viven en docs/ del repo; si el script se usa suelto, escribe al lado.
OUT = os.path.join(_REPO, "docs") if os.path.isdir(os.path.join(_REPO, "docs")) else _HERE
W, H = 2400, 1700
BG, PANEL, INK, MUT, LIME, RULE = "#0B0B0C", "#151517", "#F2F2EF", "#8A8A8F", "#D4FF3A", "#2A2A2E"

# ---------- teoria ----------
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
PC = {n: i for i, n in enumerate(NAMES)}
MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]
NMJ = {1: "Si", 2: "Fa♯", 3: "Re♭", 4: "La♭", 5: "Mi♭", 6: "Si♭",
       7: "Fa", 8: "Do", 9: "Sol", 10: "Re", 11: "La", 12: "Mi"}
NMN = {1: "Sol♯m", 2: "Re♯m", 3: "Si♭m", 4: "Fa m", 5: "Do m", 6: "Sol m",
       7: "Re m", 8: "La m", 9: "Mi m", 10: "Si m", 11: "Fa♯m", 12: "Do♯m"}

TIER_COL = {1: "#7CD44A", 2: "#F0B429", 3: "#F2762E", 4: "#E0453E", 0: "#D4FF3A"}
TIER_TXT = {1: "#0B0B0C", 2: "#0B0B0C", 3: "#0B0B0C", 4: "#FFF1EF", 0: "#0B0B0C"}
BASE = "#232326"


def tonic(n, l):
    base = PC['C'] if l == 'B' else PC['A']
    return (base + 7 * (n - 8)) % 12


def scale(n, l):
    t = tonic(n, l)
    return set((t + s) % 12 for s in (MAJ if l == 'B' else MIN))


# Referencia: por defecto 8A. Uso: python3 gen_infografia_v2.py 4A
_argv = sys.argv[1].strip().upper() if len(sys.argv) > 1 else "8A"
REF_NUM = int(_argv[:-1])
REF_LET = _argv[-1]
if REF_LET not in ("A", "B") or not 1 <= REF_NUM <= 12:
    raise SystemExit("Referencia invalida. Ejemplos: 8A, 4B, 12A")
REF = (REF_NUM, REF_LET)
REF_CODE = f"{REF_NUM}{REF_LET}"
REF_NAME = NMN[REF_NUM] if REF_LET == "A" else NMJ[REF_NUM]
RA = scale(*REF)


def tier(shared, semi):
    s = min(abs(semi), 12 - abs(semi))
    if shared >= 6:
        return 1
    if shared == 5:
        return 2
    if shared == 4 and s == 0:
        return 2
    if shared in (4, 3):
        return 3
    return 4


INFO = {}
for n in range(1, 13):
    for l in ('A', 'B'):
        if (n, l) == REF:
            INFO[f"{n}{l}"] = dict(key=REF_NAME.replace(" ", ""), shared=7, semi=0, tier=0)
            continue
        s = len(RA & scale(n, l))
        semi = (tonic(n, l) - tonic(*REF)) % 12
        semi = semi if semi <= 6 else semi - 12
        INFO[f"{n}{l}"] = dict(key=(NMN if l == 'A' else NMJ)[n], shared=s, semi=semi, tier=tier(s, semi))

# ---------- svg helpers ----------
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
     '.h{font-weight:700}.lbl{letter-spacing:2.2px;font-weight:700}</style>']

# ---------- cabecera ----------
s.append(f'<text x="80" y="92" fill="{LIME}" font-size="18" class="lbl">CÍRCULO DE QUINTAS APLICADO A LA RUEDA CAMELOT</text>')
s.append(f'<text x="80" y="166" fill="{INK}" font-size="58" class="h">Qué mezclas convienen y cuáles no</text>')
s.append(f'<text x="80" y="208" fill="{MUT}" font-size="22">23 destinos desde {REF_CODE} ({REF_NAME}). Todo lo decide la matemática: notas compartidas y distancia del bajo.</text>')

# leyenda
legend = [(1, "conviene siempre"), (2, "conviene con intención"), (3, "sólo sin el bajo"), (4, "no conviene"), (0, "referencia")]
lx = 82
for col, name in legend:
    s.append(f'<rect x="{lx}" y="240" width="13" height="13" rx="3" fill="{TIER_COL[col]}"/>')
    s.append(f'<text x="{lx+20}" y="252" fill="{MUT}" font-size="16">{name}</text>')
    lx += 20 + len(name) * 8.4 + 24

# ---------- rueda ----------
CX, CY = 596, 800
R_OUT, R_B, R_A, R_IN = 352, 274, 196, 134
for n in range(1, 13):
    a0 = -90 + (n - 1) * 30
    a1 = a0 + 30
    mid = a0 + 15
    for ring, (r1, r2) in (("B", (R_B + 5, R_OUT)), ("A", (R_A, R_B - 5))):
        code = f"{n}{ring}"
        t = INFO[code]["tier"]
        col = TIER_COL[t] if t else TIER_COL[0]
        s.append(f'<path d="{wedge(CX, CY, r1, r2, a0 + 0.7, a1 - 0.7)}" fill="{col}"'
                 f' fill-opacity="{1 if t else 1}" stroke="{BG}" stroke-width="1"/>')
        x, y = pol(CX, CY, (r1 + r2) / 2, mid)
        s.append(f'<text x="{x:.1f}" y="{y+8:.1f}" fill="{TIER_TXT[t]}" font-size="21"'
                 f' text-anchor="middle" class="h">{code}</text>')
    x, y = pol(CX, CY, R_OUT + 28, mid)
    s.append(f'<text x="{x:.1f}" y="{y+5:.1f}" fill="{MUT}" font-size="15" text-anchor="middle">'
             f'{NMJ[n]}/{NMN[n]}</text>')

s.append(f'<circle cx="{CX}" cy="{CY}" r="{R_IN}" fill="{PANEL}" stroke="{LIME}" stroke-width="2"/>')
s.append(f'<text x="{CX}" y="{CY-40}" fill="{MUT}" font-size="13" text-anchor="middle" class="lbl">SALÍS DE ACÁ</text>')
s.append(f'<text x="{CX}" y="{CY+24}" fill="{LIME}" font-size="58" text-anchor="middle" class="h">{REF_CODE}</text>')
s.append(f'<text x="{CX}" y="{CY+50}" fill="{INK}" font-size="17" text-anchor="middle">{REF_NAME}</text>')
s.append(f'<text x="{CX}" y="{CY+R_OUT+58}" fill="{MUT}" font-size="16" text-anchor="middle">'
         'un paso = una quinta (7 semitonos) · anillo externo mayor · interno menor</text>')

# ---------- tarjetas ----------
cards = [
    (1, "CONVIENE SIEMPRE", "6 de 7 notas o más · el bajo se mueve una quinta o una cuarta",
     ["8B Do · relativa, 7/7", "9A Mi m · +1", "7A Re m · −1", "9B Sol · diagonal", "7B Fa · diagonal"],
     "Aguanta 32 compases de solapamiento. Acá vive el 80 % de un set."),
    (2, "CONVIENE CON INTENCIÓN", "5 de 7 notas, o 4/7 con el bajo quieto",
     ["11B La · mismo tono, otro modo", "10A Si m · +2 (Energy Boost)", "6A Sol m · −2",
      "10B Re · diagonal +2", "6B Si♭ · diagonal −2"],
     "Lift o cambio de ánimo. Melodías cortas: 8 compases o menos."),
    (3, "SÓLO SIN EL BAJO", "3 o 4 de 7, con el bajo yéndose lejos",
     ["5A Do m · +3", "11A Fa♯m · +3", "5B Mi♭ · tritono del bajo", "12A Do♯m · +4",
      "4A Fa m · −4", "12B Mi · −5", "4B La♭ · −1"],
     "Break de batería, corte en frase o graves filtrados. Nunca dos melodías."),
    (4, "NO CONVIENE", "2 de 7: choque de todo el material",
     ["3A Si♭m · −5 ≡ +7, el semitono", "2A Re♯m · tritono", "1A Sol♯m · −5", "1B Si · +2",
      "2B Fa♯ · −3", "3B Re♭ · +4"],
     "Sólo como sorpresa deliberada, sobre percusión o en un corte seco."),
]
cw, ch = 1258, 198
for i, (t_, title, sub, items, note) in enumerate(cards):
    x = 1062
    y = 286 + i * (ch + 16)
    s.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="{PANEL}" stroke="{RULE}"/>')
    s.append(f'<rect x="{x}" y="{y}" width="{cw}" height="6" rx="3" fill="{TIER_COL[t_]}"/>')
    s.append(f'<text x="{x+26}" y="{y+44}" fill="{TIER_COL[t_]}" font-size="17" class="lbl">{title}</text>')
    s.append(f'<text x="{x+26}" y="{y+70}" fill="#9E9EA5" font-size="16">{sub}</text>')
    for j, it in enumerate(items):
        cx_ = x + 26 + (j % 3) * 410
        cy_ = y + 102 + (j // 3) * 30
        s.append(f'<circle cx="{cx_+4}" cy="{cy_-5}" r="3.5" fill="{TIER_COL[t_]}"/>')
        s.append(f'<text x="{cx_+16}" y="{cy_}" fill="#D6D6D0" font-size="17">{it}</text>')
    for k, ln in enumerate(wrap(note, 96)[:2]):
        s.append(f'<text x="{x+26}" y="{y+ch-38+k*22}" fill="{MUT}" font-size="16">{ln}</text>')

# ---------- escalera de notas compartidas ----------
BX, BY = 80, 1290
s.append(f'<text x="{BX}" y="{BY-24}" fill="{LIME}" font-size="17" class="lbl">LA MATEMÁTICA: CADA PASO DE QUINTA QUITA UNA NOTA</text>')
steps = [(0, 7), (1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 2), (7, 2), (8, 3), (9, 4), (10, 5), (11, 6)]
step_tier = {0: 0, 1: 1, 2: 2, 3: 3, 4: 3, 5: 4, 6: 4, 7: 4, 8: 3, 9: 3, 10: 2, 11: 1}
pitch = 86
for i, (k, shared) in enumerate(steps):
    x = BX + 18 + i * pitch
    t = step_tier[k]
    for d in range(7):
        yy = BY + 150 - d * 20
        filled = d < shared
        s.append(f'<circle cx="{x}" cy="{yy}" r="7" fill="{TIER_COL[t] if filled else "#2A2A2E"}"/>')
    s.append(f'<text x="{x}" y="{BY-2}" fill="#C9C9C3" font-size="17" text-anchor="middle" class="h">{shared}</text>')
    lab = "0" if k == 0 else f"+{k}"
    s.append(f'<text x="{x}" y="{BY+180}" fill="{MUT}" font-size="15" text-anchor="middle">{lab}</text>')
s.append(f'<text x="{BX}" y="{BY+214}" fill="#87878F" font-size="16">'
         f'Puntos = notas compartidas con {REF_NAME} · +7 es el mismo punto que −5 (el "Jaws" de Mixed In Key)</text>')

# ---------- reglas ----------
RX = 1230
rules = [
    ("EL BAJO DECIDE", "El choque vive en el bajo y en las melodías sostenidas. Graves filtrados = 4–8 compases de libertad, en cualquier key."),
    ("LA DURACIÓN", "Tier 1 aguanta 32 compases. Tier 2, 8 o menos. Tier 3, un break. Tier 4, un corte."),
    ("EL FRASEO", "El cambio se percibe en el límite de frase: cada 8 o 16 compases. Fuera de ahí suena a error aunque la rueda diga que sí."),
    ("LA DETECCIÓN", "Traktor acierta la key ~69 % de las veces (Mixed In Key 77 %). Un dato malo te da permiso para un choque: verificá de oído."),
]
s.append(f'<text x="{RX}" y="{BY-24}" fill="{LIME}" font-size="17" class="lbl">CUATRO REGLAS QUE CAMBIAN EL VEREDICTO</text>')
for i, (title, body) in enumerate(rules):
    x = RX + (i % 2) * 556
    y = BY + 12 + (i // 2) * 152
    s.append(f'<text x="{x}" y="{y}" fill="{INK}" font-size="18" class="h">{title}</text>')
    for k, ln in enumerate(wrap(body, 46)[:4]):
        s.append(f'<text x="{x}" y="{y+24+k*20}" fill="#B9B9B4" font-size="15">{ln}</text>')

s.append(f'<line x1="80" y1="1610" x2="2320" y2="1610" stroke="{RULE}"/>')
s.append(f'<text x="80" y="1648" fill="#87878F" font-size="15">Veredicto calculado sobre las 7 notas de cada escala + distancia de la tónica. Vocabulario de movimientos: Mixed In Key; métricas de detección: GiantSteps+.</text>')
s.append(f'<text x="2320" y="1648" fill="#87878F" font-size="15" text-anchor="end">Milton · Traktor + Kontrol S3</text>')

svg = "\n".join(s) + "</svg>"
slug = REF_CODE.lower()
p_svg = os.path.join(OUT, f"mezclas-desde-{slug}.svg")
open(p_svg, "w").write(svg)
p_png = os.path.join(OUT, f"mezclas-desde-{slug}.png")
subprocess.run(["rsvg-convert", "-w", "3000", p_svg, "-o", p_png], check=True)
print("ok:", p_png)

#!/usr/bin/env python3
"""Pruebas iniciales (baseline) de mezcla-live.

Verifica, sin tocar nada más que archivos temporales:
  S1  motor de la rueda: notas compartidas + distancia de tónica + veredicto
  S2  reglas del veredicto en cuatro niveles
  S3  el generador produce imágenes por tonalidad
  S4  la página publicada calcula exactamente lo mismo que esta referencia
  S5  (cubierto por la existencia de docs/investigacion.md)

Uso:  python3 tests/baseline.py
Sale con código 0 si todo pasa, 1 si algo falla.

La implementación de referencia de acá es independiente: si la página y esto
coinciden, las dos implementaciones están de acuerdo. Si divergen, una de las dos
cambió las reglas y el número de no regresión se rompió.
"""
import json
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "src", "rueda-interactiva.html")
GEN = os.path.join(ROOT, "tools", "gen_infografia_v2.py")
DOCS = os.path.join(ROOT, "docs")

NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
PC = {n: i for i, n in enumerate(NAMES)}
MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]
NMJ = {1: "Si", 2: "Fa#", 3: "Reb", 4: "Lab", 5: "Mib", 6: "Sib", 7: "Fa",
       8: "Do", 9: "Sol", 10: "Re", 11: "La", 12: "Mi"}
NMN = {1: "Sol#m", 2: "Re#m", 3: "Sibm", 4: "Fa m", 5: "Do m", 6: "Sol m",
       7: "Re m", 8: "La m", 9: "Mi m", 10: "Si m", 11: "Fa#m", 12: "Do#m"}

fails = []


def check(name, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FALLA'}  {name}: {got!r}" + ("" if ok else f" (esperado {want!r})"))
    if not ok:
        fails.append(name)


def tonic(n, l):
    base = PC["C"] if l == "B" else PC["A"]
    return (base + 7 * (n - 8)) % 12


def scale(n, l):
    t = tonic(n, l)
    return set((t + s) % 12 for s in (MAJ if l == "B" else MIN))


def signed(d):
    d = ((d % 12) + 12) % 12
    return d - 12 if d > 6 else d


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


def open_key(n, l):
    return f"{((n - 8) % 12) + 1}" + ("m" if l == "A" else "d")


def reference_table(ref_code):
    rn, rl = int(ref_code[:-1]), ref_code[-1]
    RA = scale(rn, rl)
    rows = {}
    for n in range(1, 13):
        for l in ("A", "B"):
            if (n, l) == (rn, rl):
                continue
            shared = len(RA & scale(n, l))
            semi = signed(tonic(n, l) - tonic(rn, rl))
            rows[f"{n}{l}"] = dict(shared=shared, semi=semi, tier=tier(shared, semi))
    return rows


print("S1 · motor de la rueda (desde 8A = La menor)")
ref = reference_table("8A")
check("destinos calculados", len(ref), 23)
check("8B relativa comparte", ref["8B"]["shared"], 7)
check("8B cambio de bajo", ref["8B"]["semi"], 3)
check("9A (+1 quinta) comparte", ref["9A"]["shared"], 6)
check("7A (−1 quinta) comparte", ref["7A"]["shared"], 6)
check("9B diagonal comparte", ref["9B"]["shared"], 6)
check("7B diagonal comparte", ref["7B"]["shared"], 6)
check("10A (+2) comparte", ref["10A"]["shared"], 5)
check("6A (−2) comparte", ref["6A"]["shared"], 5)
check("11B mismo tono, otro modo", (ref["11B"]["shared"], ref["11B"]["semi"]), (4, 0))
check("3A (+7 ≡ −5) comparte", ref["3A"]["shared"], 2)
check("2A tritono comparte", ref["2A"]["shared"], 2)

print("\nS2 · reglas del veredicto")
counts = {t: sum(1 for v in ref.values() if v["tier"] == t) for t in (1, 2, 3, 4)}
check("reparto por nivel (1/2/3/4)", counts, {1: 5, 2: 5, 3: 7, 4: 6})
check("7 notas -> conviene siempre", tier(7, 0), 1)
check("6 notas -> conviene siempre", tier(6, -5), 1)
check("5 notas -> con intención", tier(5, 2), 2)
check("4 notas con bajo quieto -> con intención", tier(4, 0), 2)
check("4 notas con bajo lejos -> sólo sin el bajo", tier(4, 3), 3)
check("3 notas -> sólo sin el bajo", tier(3, -4), 3)
check("2 notas -> no conviene", tier(2, 6), 4)

print("\nS1b · notaciones")
check("8A en Open Key", open_key(8, "A"), "1m")
check("8B en Open Key", open_key(8, "B"), "1d")
check("1A en Open Key", open_key(1, "A"), "6m")
check("4B en Open Key", open_key(4, "B"), "9d")

print("\nKey Lock (5,95 % de tempo = un semitono)")
cents = 1200 * math.log2(135 / 128)
check("128 -> 135 BPM en cents (redondeado)", round(cents), 92)
check("un semitono en porcentaje (redondeado)", round((2 ** (1 / 12) - 1) * 100, 2), 5.95)

print("\nS4 · la página publicada coincide con la referencia")
try:
    out = subprocess.run(["node", os.path.join(ROOT, "tests", "page_engine.mjs"), "8A"],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        fails.append("page_engine")
        print("  FALLA  node:", (out.stderr or "").strip()[:200])
    else:
        page = {r["code"]: r for r in json.loads(out.stdout)}
        diffs = [c for c in ref
                 if (ref[c]["shared"], ref[c]["semi"], ref[c]["tier"])
                 != (page[c]["shared"], page[c]["semi"], page[c]["tier"])]
        check("23 destinos idénticos a la página", len(diffs), 0)
        if diffs:
            for c in diffs[:5]:
                print("     ", c, "ref", ref[c], "página", page[c])
        check("página: 8A->8B en Open Key", page["8B"]["open"], "1d")
except FileNotFoundError:
    fails.append("node")
    print("  FALLA  node no está en PATH: no se pudo verificar la página")

print("\nS3 · el generador produce imágenes por tonalidad")
for code in ("8A", "4A"):
    try:
        png = os.path.join(DOCS, f"mezclas-desde-{code.lower()}.png")
        svg = os.path.join(DOCS, f"mezclas-desde-{code.lower()}.svg")
        before = os.path.getmtime(png) if os.path.exists(png) else 0
        r = subprocess.run([sys.executable, GEN, code], capture_output=True, text=True, timeout=300, cwd=ROOT)
        fresco = os.path.exists(png) and os.path.getmtime(png) > before
        tam = os.path.getsize(png) if os.path.exists(png) else 0
        # el generador no debe dejar salidas sueltas en tools/
        sueltos = [f for f in os.listdir(os.path.join(ROOT, "tools")) if f.startswith("mezclas-desde-")]
        check(f"generar {code}", (r.returncode, os.path.exists(svg), fresco, tam > 100_000, len(sueltos)),
              (0, True, True, True, 0))
    except Exception as e:
        fails.append(f"generar {code}")
        print(f"  FALLA  generar {code}: {e}")

print("\nS5 · la investigación está en el repo")
check("docs/investigacion.md existe", os.path.exists(os.path.join(DOCS, "investigacion.md")), True)
check("la página no hace peticiones de red",
      all(x not in open(PAGE, encoding="utf-8").read() for x in ("http://", "https://", "fetch(", "XMLHttpRequest")), True)

print()
if fails:
    print(f"RESULTADO: {len(fails)} falla(s): {', '.join(fails)}")
    sys.exit(1)
print("RESULTADO: todo pasa")
sys.exit(0)

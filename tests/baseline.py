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

Node: la verificación de la página (S4) lo necesita. Sin node, esas verificaciones se
omiten y la última línea lo dice; con MEZCLA_REQUIRE_NODE=1 la omisión es una falla
(lo que corresponde en CI). MEZCLA_NODE apunta a otro binario.

La implementación de referencia de acá es independiente: si la página y esto
coinciden, las dos implementaciones están de acuerdo. Si divergen, una de las dos
cambió las reglas y el número de no regresión se rompió.
"""
import json
import math
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "src", "rueda-interactiva.html")
GEN = os.path.join(ROOT, "tools", "gen_infografia_v2.py")
DOCS = os.path.join(ROOT, "docs")

# node es necesario para verificar la página (S4). MEZCLA_NODE permite apuntar a
# otro binario, que es como las pruebas simulan que node no está.
NODE = shutil.which(os.environ.get("MEZCLA_NODE") or "node")
# En CI un node faltante tiene que ser una falla; en la máquina del DJ puede faltar
# y la corrida tiene que decirlo en pantalla sin romperse.
REQUIRE_NODE = os.environ.get("MEZCLA_REQUIRE_NODE") == "1"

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
payload = None
try:
    if NODE is None:
        # medio explícito para que el aviso de abajo sea el único camino:
        # sin binario no se puede verificar la página
        raise FileNotFoundError("node")
    out = subprocess.run([NODE, os.path.join(ROOT, "tests", "page_engine.mjs"), "8A"],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        fails.append("page_engine")
        print("  FALLA  node:", (out.stderr or "").strip()[:200])
    else:
        payload = json.loads(out.stdout)
        page = {r["code"]: r for r in payload["rows"]}
        diffs = [c for c in ref
                 if (ref[c]["shared"], ref[c]["semi"], ref[c]["tier"])
                 != (page[c]["shared"], page[c]["semi"], page[c]["tier"])]
        check("23 destinos idénticos a la página", len(diffs), 0)
        if diffs:
            for c in diffs[:5]:
                print("     ", c, "ref", ref[c], "página", page[c])
        check("página: 8A->8B en Open Key", page["8B"]["open"], "1d")

        print("\nS4b · lógica en vivo de la página (tonalidad, BPM)")
        lv = payload["live"]
        check("parseCamelot 10A", lv["cam"][0], {"n": 10, "l": "A", "aprox": False})
        check("parseCamelot ' 4a '", lv["cam"][1], {"n": 4, "l": "A", "aprox": False})
        check("parseCamelot 8b", lv["cam"][2], {"n": 8, "l": "B", "aprox": False})
        check("parseCamelot 13C -> nulo", lv["cam"][3], None)
        check("parseCamelot vacío -> nulo", lv["cam"][4], None)
        check("parseCamelot '~ 8A' (aprox)", lv["cam"][6], {"n": 8, "l": "A", "aprox": True})
        check("parseCamelot '~1m' no es Camelot", lv["cam"][7], None)
        check("openKey 9m -> 4A", lv["open"][0], {"n": 4, "l": "A", "aprox": False})
        check("openKey 1d -> 8B", lv["open"][1], {"n": 8, "l": "B", "aprox": False})
        check("openKey 10M -> 5A", lv["open"][2], {"n": 5, "l": "A", "aprox": False})
        check("openKey 0m -> nulo", lv["open"][3], None)
        check("openKey '~ 1m' -> 8A aprox", lv["open"][5], {"n": 8, "l": "A", "aprox": True})
        check("openKey '~ 11m' -> 6A aprox", lv["open"][6], {"n": 6, "l": "A", "aprox": True})
        check("openKey '~ 6m' -> 1A aprox", lv["open"][7], {"n": 1, "l": "A", "aprox": True})
        check("evento: keyText sin resultingKey", lv["fromEvent"][0], {"n": 10, "l": "A", "aprox": False, "from": "keyText"})
        check("evento: Open Key si no hay keyText", lv["fromEvent"][1], {"n": 10, "l": "A", "aprox": False, "from": "openKey"})
        check("evento: comentario como último recurso", lv["fromEvent"][2], {"n": 5, "l": "A", "aprox": False, "from": "comment"})
        check("evento vacío -> nulo", lv["fromEvent"][3], None)
        check("resultingKey '~ 1m' gana al keyText", lv["fromEvent"][4], {"n": 8, "l": "A", "aprox": True, "from": "resultingKey"})
        check("BPM plegado a 70-180", lv["bpm"], [168, 99, 129, 174, 85, 130, 170])
        check("tempoGap tolera el doble", lv["gap"][0], 0)
        check("tempoGap 128->135", lv["gap"][1], 0.055)
        print("\nS4c · distinción entre carga real y aviso repetido, y tiempo")
        check("primera carga cuenta", lv["newLoad"][0], True)
        check("aviso repetido NO cuenta", lv["newLoad"][1], False)
        check("cambio de tema SÍ cuenta", lv["newLoad"][2], True)
        check("aviso sin título no cuenta", lv["newLoad"][3], False)
        check("evento vacío no cuenta", lv["newLoad"][4], False)
        check("tiempo tal cual (m:ss)", lv["tiempo"], ["0:00", "0:05", "0:59", "1:00", "1:23", "62:05"])
except FileNotFoundError:
    if REQUIRE_NODE:
        print("  FALLA  node no está en PATH y MEZCLA_REQUIRE_NODE=1")
        print("         la página es donde vive la lógica armónica: sin node no se verifica nada")
        print("         instalá Node 18+ o quitá MEZCLA_REQUIRE_NODE")
        sys.exit(1)
    print("  OMITIDO  node no está en PATH: la página NO se verifica")
    print("           quedan sin probar S4, S4b, S4c, el puerto y el mini")
    print("           (MEZCLA_REQUIRE_NODE=1 convierte esta omisión en una falla, como en CI)")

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

if payload is None:
    print("\npuerto del receptor y mini: OMITIDOS (dependen de la página)")
else:
    check("puerto del receptor: 8080 por defecto y ?port= cuando se usa otro",
          payload["live"]["puerto"], [8080, 8090, 9000, 8080, 8080])

    print("\nS11 · el mini elige los destinos por la regla clásica, no por notas compartidas")
    mini = payload["mini"]
    check("desde 8A: primero ±1 quinta, después la relativa", mini["desde8A"], ["7A", "9A", "8B"])
    check("desde 5A (Do menor): Fa m, Sol m, Mib M", mini["desde5A"], ["4A", "6A", "5B"])
    check("desde 1A", mini["desde1A"], ["2A", "12A", "1B"])
    check("nivel 2 desde 8A (±2 quintas y la paralela)", mini["nivel2_8A"], ["6A", "10A", "11B"])
    check("nivel 2 desde 5A", mini["nivel2_5A"], ["3A", "7A", "8B"])
    check("reglas: misma, ±1, relativa, ±2, paralela, diagonal, semitono, tritono",
          mini["reglas"], [1, 2, 3, 4, 5, 6, 7, 7])

print("\nS5 · la investigación está en el repo")
check("docs/investigacion.md existe", os.path.exists(os.path.join(DOCS, "investigacion.md")), True)
pagina = open(PAGE, encoding="utf-8").read()
# La página puede nombrar URLs externas en un enlace de crédito (no descarga nada),
# pero no puede CARGAR nada de afuera: ni src, ni url(), ni fetch, ni EventSource, ni import.
externas = sorted(set(__import__("re").findall(
    r"(?:src=|url\(|fetch\(\s*['\"]|EventSource\(\s*['\"]|from\s+['\"])['\"]?(https?://[^\s'\"`)]+)",
    pagina)))
check("la página no carga recursos externos", [u for u in externas if "127.0.0.1" not in u], [])
enlaces = sorted(set(__import__("re").findall(r"<a[^>]+href=\"(https?://[^\"]+)", pagina)))
check("los créditos citan la fuente del mod",
      any("github.com/abuzucom" in u for u in enlaces), True)

print()
if fails:
    print(f"RESULTADO: {len(fails)} falla(s): {', '.join(fails)}")
    sys.exit(1)
if payload is None:
    print("RESULTADO: todo pasa, con la página SIN verificar (no hay node)")
    sys.exit(0)
print("RESULTADO: todo pasa")
sys.exit(0)

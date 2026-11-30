"""Pruebas del código vendorizado (vendor/1a2n-track-id).

El mod QML es lo único de este repo que no está escrito acá: corre dentro de
Traktor con los privilegios de la app. Se copia byte a byte de un commit fijo y
lo único que garantiza que nadie lo tocó es MANIFEST.sha256.

Esta prueba es esa garantía: si alguien edita o agrega un archivo en vendor/
sin regenerar el manifiesto, falla antes de que el instalador copie nada.

Uso:  python3 -m unittest tests.test_vendor_manifest
"""
import hashlib
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "vendor", "1a2n-track-id")
MANIFEST = os.path.join(VENDOR, "MANIFEST.sha256")
MOD = os.path.join(VENDOR, "traktor-mod", "D2")

# Lo que tiene que haber: 7 archivos de código + 2 de licencia.
ESPERADOS = {
    "traktor-mod/D2/D2.qml",
    "traktor-mod/D2/Api/ApiClient.js",
    "traktor-mod/D2/Api/ApiDeck.qml",
    "traktor-mod/D2/Api/ApiChannel.qml",
    "traktor-mod/D2/Api/ApiMixer.qml",
    "traktor-mod/D2/Api/ApiMasterClock.qml",
    "traktor-mod/D2/Api/ApiModule.qml",
    "traktor-mod/D2/LICENSE",
    "traktor-mod/D2/Api/LICENSE",
}

LINEA = re.compile(r"^([0-9a-f]{64})  \.?/?(.+)$")


def leer_manifiesto():
    entradas = {}
    with open(MANIFEST, encoding="utf-8") as fh:
        for linea in fh:
            m = LINEA.match(linea.strip())
            if m:
                entradas[m.group(2)] = m.group(1)
    return entradas


class VendorTest(unittest.TestCase):
    def test_el_manifiesto_lista_los_nueve_archivos(self):
        self.assertEqual(set(leer_manifiesto()), ESPERADOS)

    def test_cada_archivo_coincide_con_su_hash(self):
        distintos = []
        for rel, esperado in leer_manifiesto().items():
            ruta = os.path.join(VENDOR, rel)
            if not os.path.isfile(ruta):
                distintos.append(f"{rel}: falta")
                continue
            with open(ruta, "rb") as fh:
                real = hashlib.sha256(fh.read()).hexdigest()
            if real != esperado:
                distintos.append(f"{rel}: hash distinto")
        self.assertEqual(distintos, [], "vendor/ fue modificado:\n" + "\n".join(distintos))

    def test_no_hay_archivos_sueltos_fuera_del_manifiesto(self):
        listados = set(leer_manifiesto())
        encontrados = set()
        for base, _, nombres in os.walk(MOD):
            for nombre in nombres:
                ruta = os.path.join(base, nombre)
                encontrados.add(os.path.relpath(ruta, VENDOR).replace(os.sep, "/"))
        self.assertEqual(encontrados - listados, set(), "archivos sin declarar en el mod")

    def test_el_manifiesto_verifica_con_la_herramienta_del_sistema(self):
        """El instalador usa `shasum -c`: tiene que dar 0 con el manifiesto actual."""
        r = subprocess.run(["shasum", "-c", "MANIFEST.sha256"], cwd=VENDOR,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

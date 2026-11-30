"""Pruebas de tools/verificar-respaldo.sh.

El desinstalador restaura el D2 desde el respaldo externo. Su argumento de
seguridad es manifest-CSI.sha256, así que ese manifiesto tiene que poder
comprobarse antes de tocar el bundle: si el respaldo está corrupto, restaurar
"y verificar con cmp" sólo prueba que la copia salió igual a la corrupción.

Cubre los dos caminos del verificador: respaldo íntegro (0) y respaldo que no
coincide o le faltan archivos (1), más un manifiesto ilegible (2). Acepta rutas
absolutas del bundle y relativas, porque las dos formas existen en la práctica.

Uso:  python3 -m unittest discover -s tests -p 'test_*.py'
"""
import hashlib
import os
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFICAR = os.path.join(ROOT, "tools", "verificar-respaldo.sh")

CSI = "/Applications/Native Instruments/Traktor Pro 4/Traktor Pro 4.app/Contents/Resources/qml/CSI"


class VerificarRespaldoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="respaldo-test-")
        self.csi = os.path.join(self.tmp, "qml-CSI")
        self.files = {
            "D2/D2.qml": "Item { id: deck }\n",
            "S5/S5.qml": "Item { id: mixer }\n",
            "S8/S8.qml": "Item { id: fx }\n",
        }
        for rel, body in self.files.items():
            path = os.path.join(self.csi, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        self.manifest = os.path.join(self.tmp, "manifest-CSI.sha256")

    def escribir_manifiesto(self, forma="absoluta"):
        with open(self.manifest, "w", encoding="utf-8") as fh:
            for rel, body in self.files.items():
                h = hashlib.sha256(body.encode()).hexdigest()
                ruta = f"{CSI}/{rel}" if forma == "absoluta" else f"./{rel}"
                fh.write(f"{h}  {ruta}\n")

    def correr(self, manifest=None):
        return subprocess.run(["bash", VERIFICAR, manifest or self.manifest, self.csi],
                              capture_output=True, text=True, timeout=60)

    def test_respaldo_integro_con_rutas_absolutas(self):
        self.escribir_manifiesto("absoluta")
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("3", r.stdout)

    def test_respaldo_integro_con_rutas_relativas(self):
        self.escribir_manifiesto("relativa")
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_archivo_alterado_falla_y_lo_nombra(self):
        self.escribir_manifiesto()
        with open(os.path.join(self.csi, "S5/S5.qml"), "w", encoding="utf-8") as fh:
            fh.write("Item { id: corrompido }\n")
        r = self.correr()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("S5/S5.qml", r.stdout + r.stderr)

    def test_archivo_faltante_falla(self):
        self.escribir_manifiesto()
        os.remove(os.path.join(self.csi, "S8/S8.qml"))
        r = self.correr()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("S8/S8.qml", r.stdout + r.stderr)

    def test_manifiesto_inexistente_sale_2(self):
        r = self.correr(os.path.join(self.tmp, "no-existe.sha256"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Contrato de tests/baseline.py cuando falta Node.

La verificación de la página (S4) necesita Node. Estos casos fijan las dos
conductas que el README promete y que hoy no se cumplen:

  · sin Node y sin MEZCLA_REQUIRE_NODE: se omite la página y la corrida pasa,
    avisando en pantalla qué quedó sin verificar (la máquina del DJ puede no
    tener Node).
  · sin Node y con MEZCLA_REQUIRE_NODE=1: la corrida falla con un mensaje que
    nombra la variable, nunca con un NameError (lo que corresponde en CI).

Se apunta MEZCLA_NODE a una ruta inexistente para simular la ausencia de Node
sin tocar PATH ni depender de lo que haya instalado.

Uso:  python3 -m unittest discover -s tests -p 'test_*.py'
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE = os.path.join(ROOT, "tests", "baseline.py")
SIN_NODE = os.path.join(ROOT, ".cache", "no-existe-node")


class BaselineSinNodeTest(unittest.TestCase):
    def correr(self, **extra):
        env = dict(os.environ)
        env["MEZCLA_NODE"] = SIN_NODE
        env.pop("MEZCLA_REQUIRE_NODE", None)
        env.update(extra)
        return subprocess.run([sys.executable, BASELINE], capture_output=True,
                              text=True, timeout=300, cwd=ROOT, env=env)

    def test_sin_node_omite_la_pagina_y_la_corrida_pasa(self):
        r = self.correr()
        self.assertEqual(r.returncode, 0, f"stdout:\n{r.stdout[-1500:]}\nstderr:\n{r.stderr[-800:]}")
        self.assertIn("OMITIDO", r.stdout)
        self.assertNotIn("NameError", r.stderr)

    def test_con_MEZCLA_REQUIRE_NODE_falla_con_mensaje(self):
        r = self.correr(MEZCLA_REQUIRE_NODE="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("MEZCLA_REQUIRE_NODE", r.stdout)
        self.assertNotIn("NameError", r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

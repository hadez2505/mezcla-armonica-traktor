"""Pruebas del validador estructural en Python (tools/check_qml.py).

Cubre las fallas que el validador debe atrapar y los casos que NO debe marcar
(regex con corchetes, divisiones, llaves dentro de strings o comentarios).

Uso:  python3 -m unittest discover -s tests -p 'test_*.py'
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_qml  # noqa: E402  # pyright: ignore[reportMissingImports]


class CheckQmlTest(unittest.TestCase):
    def ok(self, src):
        self.assertEqual(check_qml.check(src), [], f"debía pasar: {src!r}")

    def bad(self, src, fragmento):
        errs = check_qml.check(src)
        self.assertTrue(errs, f"debía fallar: {src!r}")
        self.assertTrue(any(fragmento in m for _, m in errs),
                        f"mensaje esperado {fragmento!r} en {errs}")

    # --- casos válidos ---
    def test_qml_normal(self):
        self.ok("Item {\n  Rectangle { width: 10 }\n}\n")

    def test_string_con_llaves(self):
        self.ok('var s = "}{";')

    def test_comentario_con_llaves(self):
        self.ok("// } { en comentario\nvar a = 1;")

    def test_comentario_de_bloque(self):
        self.ok("/* { sin cerrar dentro */\nvar a = 1;")

    def test_division(self):
        self.ok("var x = ancho / 2;")

    def test_regex_con_corchetes_y_llaves(self):
        self.ok(r"var r = /[\]]{|/;")

    def test_string_escapado(self):
        self.ok(r'var s = "a\"b";')

    def test_template_literal(self):
        self.ok("var s = `linea\n}`;")

    # --- fallas ---
    def test_llave_sin_cerrar(self):
        self.bad("Item {\n  Rectangle { }\n", "sin cerrar")

    def test_cierre_sin_apertura(self):
        self.bad("var a = 1;\n}", "sin apertura")

    def test_par_desbalanceado(self):
        self.bad("Item {\n  [ }\n", "cerrado con")

    def test_string_sin_cerrar(self):
        self.bad('var s = "abc\n', "string sin cerrar")

    def test_comentario_sin_cerrar(self):
        self.bad("/* queda abierto\n", "comentario sin cerrar")

    def test_regex_sin_cerrar(self):
        self.bad("var r = /abc\n", "regex sin cerrar")


if __name__ == "__main__":
    unittest.main(verbosity=2)

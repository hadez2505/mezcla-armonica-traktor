"""Guardia de privacidad: que un correo o una ruta personal no vuelvan a entrar.

El repo es público. Un correo personal y las rutas `/Users/<usuario>` se filtraron
una vez (y el correo quedó recuperable en el historial hasta que se purgó), así que
esto no puede depender de acordarse: esta prueba falla si vuelven a aparecer.

Dos capas:
  1. Contenido de los archivos versionados — ningún correo que no sea de GitHub ni
     una ruta de usuario que no esté en la lista de permitidos.
  2. Metadatos de git — el correo personal no puede figurar como autor ni committer,
     que es como se filtró la primera vez.

Para agregar una excepción legítima (por ejemplo, el correo de un autor citado en
`docs/`), sumala a PERMITIDOS con el motivo en el comentario. La lista es corta a
propósito: cada entrada es una decisión, no un barrido.

Uso:  python3 -m unittest tests.test_privacidad
"""
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Correo personal que se filtró una vez. No tiene que volver a aparecer nunca.
DENEGADOS = (
    "hadez2505@gmail.com",
)

# Correos que sí pueden estar: el de los commits (GitHub lo entrega sin exponer
# la casilla real) y el que usa Actions cuando commitea por vos.
CORREOS_PERMITIDOS = re.compile(r"@(users\.noreply\.github\.com|github\.com)$", re.I)

# Usuarios de sistema que pueden aparecer en una ruta absoluta. `dj` es el
# marcador neutro que reemplazó al usuario real en los ejemplos y fixtures.
USUARIOS_PERMITIDOS = {"dj", "runner", "example", "you", "_"}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
RUTA_USUARIO = re.compile(r"/(?:Users|home)/([A-Za-z0-9._-]+)")


def detectar(texto):
    """Devuelve la lista de problemas de privacidad encontrados en el texto."""
    problemas = []

    for correo in EMAIL.findall(texto):
        if not CORREOS_PERMITIDOS.search(correo):
            problemas.append(f"correo no permitido: {correo}")

    for usuario in RUTA_USUARIO.findall(texto):
        if usuario not in USUARIOS_PERMITIDOS:
            problemas.append(f"ruta de usuario no permitida: /Users/{usuario}")

    for denegado in DENEGADOS:
        if denegado in texto:
            problemas.append(f"dato denegado: {denegado}")

    return problemas


# Archivos donde los patrones son el contenido, no una fuga: esta misma prueba
# los declara como fixtures para verificar que el detector atrapa.
IGNORADOS = {"tests/test_privacidad.py"}


def versionados():
    """Los archivos que git publica (no los locales como events.jsonl)."""
    salida = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT,
                            capture_output=True, check=True).stdout
    return [p.decode() for p in salida.split(b"\0") if p and p.decode() not in IGNORADOS]


class DetectorTest(unittest.TestCase):
    """La detección en sí: que marque lo que debe y no marque lo que no."""

    def test_marca_un_correo_personal(self):
        self.assertTrue(detectar("contacto: alguien@gmail.com"))

    def test_no_marca_el_correo_de_github(self):
        self.assertEqual(detectar("autor: hadez@users.noreply.github.com"), [])

    def test_marca_una_ruta_de_usuario_real(self):
        self.assertTrue(any("/Users/hadez" in p for p in detectar("ruta /Users/hadez/Music")))

    def test_no_marca_el_usuario_neutro(self):
        self.assertEqual(detectar("ruta /Users/dj/Music"), [])

    def test_no_marca_el_home_del_runner(self):
        self.assertEqual(detectar("/home/runner/work/repo"), [])

    def test_marca_el_dato_denegado_aunque_este_en_medio_de_texto(self):
        self.assertTrue(detectar("el correo era hadez2505@gmail.com y se purgó"))


class RepositorioTest(unittest.TestCase):
    """El repo de verdad: lo que está versionado hoy."""

    def test_ningun_archivo_versionado_filtra_datos(self):
        problemas = []
        for rel in versionados():
            with open(os.path.join(ROOT, rel), "rb") as fh:
                crudo = fh.read()
            try:
                texto = crudo.decode("utf-8")
            except UnicodeDecodeError:
                continue        # binario (png): no se revisa
            for p in detectar(texto):
                problemas.append(f"{rel}: {p}")
        self.assertEqual(problemas, [], "archivos con datos personales:\n" + "\n".join(problemas))

    def test_los_metadatos_de_git_no_tienen_el_correo_personal(self):
        salida = subprocess.run(["git", "log", "--all", "--format=%ae%n%ce"],
                                cwd=ROOT, capture_output=True, text=True, check=True).stdout
        filtrados = [c for c in salida.split() if c in DENEGADOS]
        self.assertEqual(filtrados, [], f"commits con el correo personal: {set(filtrados)}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

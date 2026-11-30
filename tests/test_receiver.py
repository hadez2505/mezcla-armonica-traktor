"""Pruebas del receptor local (T2). Sólo biblioteca estándar.

Cubre lo que promete el diseño:
  · responde 204 rápido y cuenta los eventos
  · rechaza JSON inválido sin caerse
  · el stream SSE entrega los eventos
  · una conexión SSE abierta NO bloquea los POST (la trampa del hilo único)
  · escribe el JSONL a disco

Uso:  python3 -m unittest discover -s tests -p 'test_*.py' -v
"""
import http.client
import json
import os
import socket
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import receiver  # noqa: E402  # pyright: ignore[reportMissingImports]


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class ReceiverTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="mezcla-live-test-")
        cls.log_path = os.path.join(cls.tmp, "events.jsonl")
        cls.port = free_port()
        cls.srv = receiver.make_server(cls.port, cls.log_path)
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.15)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.srv.store.close()

    # ---------- utilidades ----------
    def post(self, path, payload, expect=204, raw=None):
        data = raw if raw is not None else json.dumps(payload).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", data=data,
            headers={"Content-Type": "application/json"}, method="POST")
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                code, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            code, body = e.code, e.read()
        return code, body, (time.perf_counter() - t0) * 1000

    def get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=10) as r:
            return r.status, r.read().decode()

    def stats(self):
        return json.loads(self.get("/stats")[1])

    # ---------- casos ----------
    def test_01_deck_loaded_responde_204(self):
        code, body, ms = self.post("/deckLoaded/A", {
            "filePath": "/Users/dj/Music/Musica/merengues/x.mp3",
            "title": "Tema", "artist": "Artista",
            "legacyKey": "8A", "musicalKey": 21, "bpm": 128.0})
        self.assertEqual(code, 204)
        self.assertEqual(body, b"")
        self.assertLess(ms, 200, f"tardó {ms:.1f} ms")

    def test_02_todos_los_endpoints_del_mod(self):
        for path, payload in [
            ("/updateDeck/B", {"tempo": 130.5}),
            ("/updateMasterClock", {"bpm": 129.0}),
            ("/updateChannel/1", {"volume": 0.8}),
        ]:
            self.assertEqual(self.post(path, payload)[0], 204, path)

    def test_03_json_invalido_no_rompe(self):
        code, _, _ = self.post("/updateDeck/C", None, raw=b"{no es json")
        self.assertEqual(code, 400)
        self.assertGreaterEqual(self.stats()["errors"], 1)
        # el servidor sigue vivo
        self.assertEqual(self.post("/updateDeck/C", {"tempo": 120})[0], 204)

    def test_04_rutas_desconocidas(self):
        self.assertEqual(self.post("/basura", {"a": 1})[0], 204)  # se registra igual
        try:
            self.get("/no-existe")
            self.fail("debía dar 404")
        except urllib.error.HTTPError as e:
            self.assertEqual(e.code, 404)

    def test_05_health_y_contadores(self):
        before = self.stats()["total"]
        self.post("/updateDeck/D", {"tempo": 100})
        self.assertEqual(self.get("/health"), (200, "ok"))
        s = self.stats()
        self.assertEqual(s["total"], before + 1)
        self.assertIn("recent", s)

    def test_06_sse_entrega_eventos(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request("GET", "/events")
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        self.assertIn("text/event-stream", resp.getheader("Content-Type") or "")
        # leer el saludo inicial
        self.assertIn("receptor listo", resp.fp.readline().decode())

        got = []
        def reader():
            while True:
                line = resp.fp.readline().decode(errors="replace")
                if line.startswith("data: "):
                    got.append(json.loads(line[6:]))
                    return

        th = threading.Thread(target=reader, daemon=True)
        th.start()
        self.post("/deckLoaded/A", {"title": "Por SSE", "legacyKey": "8A"})
        th.join(timeout=5)
        self.assertTrue(got, "el SSE no entregó nada")
        self.assertEqual(got[0]["body"]["title"], "Por SSE")
        conn.close()

    def test_07_sse_no_bloquea_los_post(self):
        """La trampa del hilo único: con el stream abierto, los POST deben seguir rápidos."""
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request("GET", "/events")
        resp = conn.getresponse()
        resp.fp.readline()   # saludo, y dejamos la conexión abierta

        tiempos = []
        for i in range(20):
            code, _, ms = self.post("/updateDeck/A", {"tempo": 120 + i})
            self.assertEqual(code, 204)
            tiempos.append(ms)
        conn.close()

        peor = max(tiempos)
        self.assertLess(peor, 150, f"un POST tardó {peor:.1f} ms con el SSE abierto")
        self.assertLess(sum(tiempos), 2000, "20 POST superaron 2 s en total")

    def test_08_escribe_el_jsonl(self):
        self.post("/deckLoaded/B", {"title": "Para el archivo", "legacyKey": "5B"})
        deadline = time.time() + 3
        contenido = ""
        while time.time() < deadline:
            if os.path.exists(self.log_path):
                with open(self.log_path, encoding="utf-8") as fh:
                    contenido = fh.read()
                if "Para el archivo" in contenido:
                    break
            time.sleep(0.1)
        self.assertIn("Para el archivo", contenido)
        primera = json.loads(contenido.splitlines()[0])
        for campo in ("t", "path", "deck", "us", "body"):
            self.assertIn(campo, primera)

    def test_10_origin_local_recibe_cabecera_cors(self):
        for origin in ("null", "http://localhost:3000", "http://127.0.0.1:8099"):
            req = urllib.request.Request(f"http://127.0.0.1:{self.port}/stats",
                                         headers={"Origin": origin})
            with urllib.request.urlopen(req, timeout=10) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(r.headers.get("Access-Control-Allow-Origin"), origin)

    def test_11_origin_externo_rechazado(self):
        for origin in ("https://evil.example", "http://notlocalhost.com", "https://localhost.evil.com"):
            for path in ("/stats", "/events"):
                req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}",
                                             headers={"Origin": origin})
                try:
                    urllib.request.urlopen(req, timeout=10)
                    self.fail(f"debía rechazar {origin}{path}")
                except urllib.error.HTTPError as e:
                    self.assertEqual(e.code, 403, f"{origin}{path}")

    def test_12_post_cross_origin_no_se_registra(self):
        before = self.stats()["total"]
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/deckLoaded/A",
                                     data=json.dumps({"title": "falso"}).encode(),
                                     headers={"Content-Type": "application/json",
                                              "Origin": "https://evil.example"}, method="POST")
        try:
            urllib.request.urlopen(req, timeout=10)
            self.fail("debía rechazar el POST externo")
        except urllib.error.HTTPError as e:
            self.assertEqual(e.code, 403)
        self.assertEqual(self.stats()["total"], before, "el evento falso no debe contarse")

    def test_13_post_sin_origin_se_acepta(self):
        # Traktor y curl no mandan Origin: ese camino tiene que seguir funcionando
        self.assertEqual(self.post("/updateDeck/A", {"tempo": 121})[0], 204)

    def test_14_options_responde_cors(self):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/events", method="OPTIONS",
                                     headers={"Origin": "null"})
        with urllib.request.urlopen(req, timeout=10) as r:
            self.assertEqual(r.status, 204)
            self.assertEqual(r.headers.get("Access-Control-Allow-Origin"), "null")

    def test_09_cuerpo_demasiado_grande(self):
        code, _, _ = self.post("/updateDeck/A", None, raw=b"x" * (receiver.MAX_BODY + 10))
        self.assertEqual(code, 413)

    def test_15_413_cierra_la_conexion(self):
        """Un 413 no puede dejar el socket reutilizable.

        El cuerpo se drena hasta MAX_BODY*10, así que un cuerpo declarado más grande
        queda con bytes sin leer: con keep-alive el siguiente request de ese socket se
        parsearía a mitad del cuerpo. Cerrar siempre elimina la clase entera.
        """
        s = socket.create_connection(("127.0.0.1", self.port), timeout=10)
        try:
            cuerpo = b"x" * (receiver.MAX_BODY * 2)
            cabecera = (b"POST /updateDeck/A HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                        b"Content-Type: application/json\r\n"
                        b"Content-Length: " + str(len(cuerpo)).encode() + b"\r\n\r\n")
            s.sendall(cabecera + cuerpo)
            # leer cabeceras y después exactamente el cuerpo declarado: en Linux las
            # dos escrituras del servidor llegan en segmentos distintos, así que no se
            # puede asumir que el cuerpo viene pegado a las cabeceras
            respuesta = b""
            while b"\r\n\r\n" not in respuesta:
                trozo = s.recv(4096)
                if not trozo:
                    break
                respuesta += trozo
            cabeceras, _, cuerpo_resp = respuesta.partition(b"\r\n\r\n")
            self.assertIn(b"413", cabeceras.split(b"\r\n")[0], cabeceras[:200])
            largo = 0
            for linea in cabeceras.split(b"\r\n"):
                if linea.lower().startswith(b"content-length:"):
                    largo = int(linea.split(b":")[1])
            while len(cuerpo_resp) < largo:
                trozo = s.recv(4096)
                self.assertTrue(trozo, "el servidor cerró antes de terminar el cuerpo")
                cuerpo_resp += trozo
            self.assertEqual(len(cuerpo_resp), largo)
            s.settimeout(5)
            try:
                resto = s.recv(65536)
            except socket.timeout:
                self.fail("el servidor dejó la conexión abierta después del 413")
            self.assertEqual(resto, b"", "se esperaba el cierre del socket tras el 413")
        finally:
            s.close()

    def test_16_400_cierra_la_conexion(self):
        """Un 400 tampoco puede dejar el socket reutilizable.

        Mismo razonamiento que el 413: si la respuesta es un rechazo, la conexión
        no se reusa, porque no hay garantía de que el cuerpo se haya consumido.
        """
        s = socket.create_connection(("127.0.0.1", self.port), timeout=10)
        try:
            cuerpo = b"{esto no es json"
            cabecera = (b"POST /deckLoaded/A HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                        b"Content-Type: application/json\r\n"
                        b"Content-Length: " + str(len(cuerpo)).encode() + b"\r\n\r\n")
            s.sendall(cabecera + cuerpo)
            respuesta = b""
            while b"\r\n\r\n" not in respuesta:
                trozo = s.recv(4096)
                if not trozo:
                    break
                respuesta += trozo
            cabeceras, _, cuerpo_resp = respuesta.partition(b"\r\n\r\n")
            self.assertIn(b"400", cabeceras.split(b"\r\n")[0], cabeceras[:200])
            largo = 0
            for linea in cabeceras.split(b"\r\n"):
                if linea.lower().startswith(b"content-length:"):
                    largo = int(linea.split(b":")[1])
            while len(cuerpo_resp) < largo:
                trozo = s.recv(4096)
                self.assertTrue(trozo, "el servidor cerró antes de terminar el cuerpo")
                cuerpo_resp += trozo
            s.settimeout(5)
            try:
                resto = s.recv(65536)
            except socket.timeout:
                self.fail("el servidor dejó la conexión abierta después del 400")
            self.assertEqual(resto, b"", "se esperaba el cierre del socket tras el 400")
        finally:
            s.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Receptor local de los eventos del mod QML de Traktor (T2).

Escucha en 127.0.0.1 y registra lo que Traktor publica por POST:
  /deckLoaded/<deck>      /updateDeck/<deck>
  /updateMasterClock      /updateChannel/<channel>

Reglas de diseño (para no agregarle carga a Traktor):
  · responde 204 antes de cualquier trabajo: el dato va a un buffer y sale
  · un hilo por conexión (ThreadingHTTPServer), así el stream SSE no bloquea los POST
  · escritura a disco en un hilo aparte, sin fsync por evento
  · como máximo MAX_CLIENTS suscriptores SSE; el que se atrasa se descarta

Uso:
  python3 tools/receiver.py --port 8080 --log events.jsonl
  curl -s localhost:8080/stats
  curl -sN localhost:8080/events
"""
import argparse
import collections
import json
import os
import queue
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_BODY = 1_048_576          # 1 MB: los eventos de Traktor son de pocos KB
MAX_CLIENTS = 4               # suscriptores SSE simultáneos (pestañas abiertas)
CLIENT_QUEUE = 100            # eventos en cola por cliente antes de descartarlo
RING = 500                    # eventos que quedan en memoria para /stats y /recent
HEARTBEAT = 15.0              # segundos entre comentarios SSE

# Orígenes que pueden leer el stream: la página abierta desde file:// (Origin "null")
# y cualquier servidor local. Un sitio web cualquiera queda afuera.
LOCAL_ORIGIN = re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$")


def origin_allowed(origin):
    """Traktor y curl no mandan Origin. Un navegador manda uno: se permite sólo local."""
    if not origin:
        return True
    return origin == "null" or bool(LOCAL_ORIGIN.match(origin))


class Store:
    """Buffer en memoria + escritor en segundo plano."""

    def __init__(self, log_path=None):
        self.lock = threading.Lock()
        self.ring = collections.deque(maxlen=RING)
        self.latencies = collections.deque(maxlen=2000)
        self.total = 0
        self.errors = 0
        self.started = time.time()
        self.recent_times = collections.deque(maxlen=500)
        self.clients = []
        self.log_path = log_path
        self.q = queue.Queue(maxsize=10000)
        self.stop = threading.Event()
        self.writer = threading.Thread(target=self._write_loop, daemon=True)
        self.writer.start()

    # --- escritura a disco, fuera del handler ---
    def _write_loop(self):
        if not self.log_path:
            while not self.stop.is_set():
                try:
                    self.q.get(timeout=0.2)
                except queue.Empty:
                    pass
            return
        with open(self.log_path, "a", encoding="utf-8", buffering=8192) as fh:
            while not self.stop.is_set():
                try:
                    line = self.q.get(timeout=0.2)
                except queue.Empty:
                    fh.flush()
                    continue
                fh.write(line + "\n")
            while True:
                try:
                    fh.write(self.q.get_nowait() + "\n")
                except queue.Empty:
                    break
            fh.flush()

    def record(self, path, deck, body, elapsed_us):
        ev = {
            "t": round(time.time(), 4),
            "path": path,
            "deck": deck,
            "us": elapsed_us,
            "bytes": len(body),
            "body": body,
        }
        line = json.dumps(ev, ensure_ascii=False)
        with self.lock:
            self.total += 1
            self.latencies.append(elapsed_us)
            self.ring.append(ev)
            self.recent_times.append(time.time())
            clients = list(self.clients)
        try:
            self.q.put_nowait(line)
        except queue.Full:
            pass
        for c in clients:
            c.push(line)

    def error(self):
        with self.lock:
            self.errors += 1

    def subscribe(self):
        """Devuelve una cola de suscripción. Si el cupo está lleno, desaloja al más viejo.

        Devolver 503 hacía que el navegador cerrara el stream para siempre: una pestaña
        olvidada dejaba la página sin datos hasta recargarla. El más viejo es el que
        menos se usa, así que se lo echa.
        """
        with self.lock:
            while len(self.clients) >= MAX_CLIENTS:
                viejo = self.clients.pop(0)
                viejo.dead.set()
            sub = Subscriber()
            self.clients.append(sub)
            return sub

    def unsubscribe(self, sub):
        with self.lock:
            if sub in self.clients:
                self.clients.remove(sub)

    def stats(self):
        with self.lock:
            lat = sorted(self.latencies)
            n = len(lat)
            p50 = lat[int(n * 0.50)] if n else 0
            p99 = lat[min(n - 1, int(n * 0.99))] if n else 0
            now = time.time()
            while self.recent_times and now - self.recent_times[0] > 5:
                self.recent_times.popleft()
            return {
                "total": self.total,
                "errors": self.errors,
                "clients": len(self.clients),
                "events_last_5s": len(self.recent_times),
                "us_p50": p50,
                "us_p99": p99,
                "us_max": lat[-1] if lat else 0,
                "uptime_s": round(now - self.started, 1),
                "log": self.log_path,
                "recent": list(self.ring)[-5:],
            }

    def close(self):
        self.stop.set()
        self.writer.join(timeout=2)


class Subscriber:
    def __init__(self):
        self.q = queue.Queue(maxsize=CLIENT_QUEUE)
        self.dead = threading.Event()

    def push(self, line):
        try:
            self.q.put_nowait(line)
        except queue.Full:
            # el cliente se atrasó: se descarta para no frenar a nadie
            self.dead.set()


class ReceiverServer(ThreadingHTTPServer):
    """Servidor con el store adjunto, para que el handler lo alcance."""
    daemon_threads = True
    store: Store

    def handle_error(self, request, client_address):
        """Un cliente que corta (navegador cerrado) no es un error del servidor."""
        exc = sys.exc_info()[1]
        if isinstance(exc, (ConnectionResetError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    store: Store                   # se inyecta al crear el servidor
    quiet = False
    cors_origin = None             # se rellena por request si el origen es válido

    def log_message(self, format, *args):   # silencia el log por defecto
        if not self.quiet:
            sys.stderr.write("%s %s\n" % (self.address_string(), format % args))

    # ---------- POST ----------
    def do_POST(self):
        t0 = time.perf_counter()
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        origin = self.headers.get("Origin")
        if not origin_allowed(origin):
            # un POST cross-origin inyectaría eventos falsos: se descarta y no se registra
            self.store.error()
            self.close_connection = True
            left = min(n, MAX_BODY * 10)
            while left > 0:
                chunk = self.rfile.read(min(65536, left))
                if not chunk:
                    break
                left -= len(chunk)
            self._send(403, b"origin not allowed")
            return
        if n > MAX_BODY:
            # drenar antes de responder: si cerramos con el cuerpo a medio enviar,
            # el cliente ve un broken pipe en vez del 413
            self.store.error()
            # el drenado se corta en MAX_BODY * 10: si el cuerpo declarado es mayor,
            # quedan bytes sin leer y con keep-alive el request siguiente de ese socket
            # se parsearía a mitad del cuerpo. Un 413 nunca reusa la conexión.
            self.close_connection = True
            left = min(n, MAX_BODY * 10)
            while left > 0:
                chunk = self.rfile.read(min(65536, left))
                if not chunk:
                    break
                left -= len(chunk)
            self._send(413, b"too large")
            return
        raw = self.rfile.read(n) if n else b""
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except Exception:
            self.store.error()
            # igual que el 403 y el 413: un rechazo no reusa la conexión, porque no
            # hay garantía de que el cuerpo se haya consumido entero
            self.close_connection = True
            self._send(400, b"bad json")
            return

        parts = [p for p in self.path.split("?")[0].split("/") if p]
        # /deckLoaded/A  /updateDeck/B  /updateMasterClock  /updateChannel/1
        deck = parts[1] if len(parts) > 1 else None
        elapsed_us = int((time.perf_counter() - t0) * 1_000_000)

        # El store se actualiza antes de responder: son microsegundos y evita
        # que una respuesta salga mientras el evento todavía no existe.
        self.store.record("/" + "/".join(parts), deck, body, elapsed_us)
        self._send(204)

    # ---------- GET ----------
    def do_OPTIONS(self):
        origin = self.headers.get("Origin")
        if not origin_allowed(origin):
            self._send(403, b"origin not allowed")
            return
        self.cors_origin = origin
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", origin or "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        origin = self.headers.get("Origin")
        if not origin_allowed(origin):
            self.store.error()
            self._send(403, b"origin not allowed")
            return
        self.cors_origin = origin
        path = self.path.split("?")[0]
        if path == "/health":
            self._send(200, b"ok")
        elif path == "/stats":
            self._send(200, json.dumps(self.store.stats(), ensure_ascii=False).encode())
        elif path == "/recent":
            with self.store.lock:
                data = list(self.store.ring)
            self._send(200, json.dumps(data, ensure_ascii=False).encode())
        elif path == "/events":
            self._sse()
        else:
            self._send(404, b"not found")

    def _sse(self):
        # subscribe() nunca devuelve None: si el cupo está lleno desaloja al más viejo
        sub = self.store.subscribe()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            if self.cors_origin:
                self.send_header("Access-Control-Allow-Origin", self.cors_origin)
                self.send_header("Vary", "Origin")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            self.wfile.write(b": receptor listo\n\n")
            self.wfile.flush()
            last = time.time()
            while not sub.dead.is_set():
                try:
                    line = sub.q.get(timeout=1.0)
                except queue.Empty:
                    if time.time() - last > HEARTBEAT:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
                        last = time.time()
                    continue
                self.wfile.write(b"data: " + line.encode("utf-8") + b"\n\n")
                self.wfile.flush()
                last = time.time()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            self.store.unsubscribe(sub)

    def _send(self, code, body=b""):
        self.send_response(code)
        if self.cors_origin:
            self.send_header("Access-Control-Allow-Origin", self.cors_origin)
            self.send_header("Vary", "Origin")
        if body:
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
        else:
            self.send_header("Content-Length", "0")
        self.end_headers()
        if body:
            self.wfile.write(body)


def make_server(port=8080, log_path=None, host="127.0.0.1", quiet=True):
    store = Store(log_path)
    handler = type("BoundHandler", (Handler,), {"store": store, "quiet": quiet})
    srv = ReceiverServer((host, port), handler)
    srv.store = store
    return srv


def main(argv=None):
    ap = argparse.ArgumentParser(description="Receptor local de eventos del mod QML de Traktor")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--log", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "events.jsonl"))
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)

    log_path = None if a.no_log else os.path.abspath(a.log)
    srv = make_server(a.port, log_path, a.host, quiet=not a.verbose)
    print(f"escuchando en http://{a.host}:{a.port}")
    print(f"  POST  /deckLoaded/<deck> /updateDeck/<deck> /updateMasterClock /updateChannel/<n>")
    print(f"  GET   /stats  /recent  /events (SSE)  /health")
    print(f"  log   {log_path or '(sin log a disco)'}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\ncerrando")
    finally:
        srv.server_close()
        srv.store.close()


if __name__ == "__main__":
    main()

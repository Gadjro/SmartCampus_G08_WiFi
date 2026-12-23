#!/usr/bin/env python3
"""Serveur Web local autonome (Windows & Linux) pour le Studio 3D & Motion Groupe 08.

Choisit automatiquement un port libre (18095 par défaut) pour ne jamais entrer en conflit
avec un service déjà ouvert sur le poste de présentation.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import socket
import sys

STUDIO_DIR = Path(__file__).resolve().parent
URL_FILE = STUDIO_DIR / ".studio_url.txt"


def find_free_port(preferred: int = 18095) -> int:
    for port in range(preferred, preferred + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class StudioHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "application/javascript; charset=utf-8",
        ".mjs": "application/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".svg": "image/svg+xml",
        ".vtt": "text/vtt; charset=utf-8",
    }

    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        if ".env" in self.path:
            self.send_error(403, "Forbidden")
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] == "/api/coach":
            self.send_response(503)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"fallback": True}).encode("utf-8"))
            return
        self.send_error(404, "Not Found")


def main():
    preferred = int(os.environ.get("STUDIO_PORT", "18095"))
    port = find_free_port(preferred)
    url = f"http://127.0.0.1:{port}/"
    URL_FILE.write_text(url, encoding="utf-8")
    print(f"[Studio 3D] Actif sur : {url}", flush=True)
    handler = partial(StudioHandler, directory=str(STUDIO_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()

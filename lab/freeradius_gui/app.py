#!/usr/bin/env python3
"""Interface Web Graphique FreeRADIUS — Smart Campus UPL (Groupe 08)."""

import hashlib
import html
import os
import socket
import struct
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

_ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"
if _ENV_FILE.exists():
    for _line in _ENV_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
        _s = _line.strip()
        if _s and not _s.startswith("#") and "=" in _s:
            _k, _v = _s.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

RADIUS_HOST = os.environ.get("RADIUS_HOST", "127.0.0.1")
RADIUS_PORT = int(os.environ.get("RADIUS_PORT", "1812"))
RADIUS2_HOST = os.environ.get("RADIUS2_HOST", "127.0.0.1")
RADIUS2_PORT = int(os.environ.get("RADIUS2_PORT", "1814"))
RADIUS_SECRET = os.environ.get("RADIUS_SHARED_SECRET", "UPL-G08-ChangeMe-Secret-2026")

USERS = [
    ("etudiant.tracy@campus.test", "VLAN 30 (Étudiants)", "10.10.32.0/20"),
    ("etudiant.ruth@campus.test", "VLAN 30 (Étudiants)", "10.10.32.0/20"),
    ("etudiant.koffi@campus.test", "VLAN 30 (Étudiants)", "10.10.32.0/20"),
    ("prof.reseaux@campus.test", "VLAN 20 (Enseignants)", "10.10.20.0/24"),
    ("admin.upl@campus.test", "VLAN 10 (Administration)", "10.10.10.0/24"),
]


def rad_auth(host: str, port: int, secret: str, username: str, password: str) -> str:
    sec = secret.encode()
    req_auth = os.urandom(16)
    ident = int.from_bytes(os.urandom(1), "big")
    pwd = password.encode()
    pad = (16 - len(pwd) % 16) % 16 or (16 if len(pwd) == 0 else 0)
    padded = pwd + b"\x00" * pad
    enc = bytearray()
    prev = req_auth
    for i in range(0, len(padded), 16):
        h = hashlib.md5(sec + prev).digest()
        c = bytes(b ^ p for b, p in zip(padded[i : i + 16], h))
        enc.extend(c)
        prev = c
    u = username.encode()
    attrs = struct.pack("!BB", 1, 2 + len(u)) + u + struct.pack("!BB", 2, 2 + len(enc)) + bytes(enc)
    pkt = struct.pack("!BBH16s", 1, ident, 20 + len(attrs), req_auth) + attrs
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(2.0)
        s.sendto(pkt, (host, port))
        resp, _ = s.recvfrom(4096)
    code = resp[0]
    status = "Access-Accept (Autorisé)" if code == 2 else "Access-Reject (Refusé)"
    idx, vlan, msg = 20, "—", ""
    while idx + 2 <= len(resp):
        t, l = resp[idx], resp[idx + 1]
        v = resp[idx + 2 : idx + l]
        if t == 81:
            vlan = v.decode(errors="replace")
        elif t == 18:
            msg = v.decode(errors="replace")
        idx += l
    return f"{status} | VLAN attribué : {vlan} | {msg}"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.render_page()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = parse_qs(self.rfile.read(length).decode())
        user = body.get("username", [""])[0]
        pwd = body.get("password", [""])[0]
        srv = body.get("server", [f"{RADIUS_HOST}:{RADIUS_PORT}"])[0]
        shost, sport = srv.split(":")
        try:
            result = rad_auth(shost, int(sport), RADIUS_SECRET, user, pwd)
        except Exception as e:
            result = f"Erreur de connexion RADIUS : {e}"
        self.render_page(test_result=result, last_user=user, last_srv=srv)

    def render_page(self, test_result: str = "", last_user: str = "etudiant.tracy@campus.test", last_srv: str = "127.0.0.1:1812"):
        rows = "".join(
            f"<tr><td><code>{u}</code></td><td><strong>{v}</strong></td><td><code>{net}</code></td></tr>"
            for u, v, net in USERS
        )
        res_box = f'<div class="result">{html.escape(test_result)}</div>' if test_result else ""
        page = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><title>FreeRADIUS Web Admin — UPL Groupe 08</title>
<style>
  body {{ font-family: Arial, sans-serif; background: #f8fafc; color: #1f2937; margin: 0; padding: 28px; }}
  .wrap {{ max-width: 920px; margin: 0 auto; background: #fff; border: 1px solid #a7f3d0; border-radius: 8px; padding: 24px 28px; }}
  h1 {{ color: #065f46; border-bottom: 2px solid #065f46; padding-bottom: 8px; margin-top: 0; }}
  h2 {{ color: #065f46; font-size: 13pt; margin-top: 22px; }}
  .badge {{ display: inline-block; background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; padding: 4px 10px; border-radius: 14px; font-size: 9pt; font-weight: bold; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
  th {{ background: #065f46; color: #fff; text-align: left; padding: 9px; }}
  td {{ padding: 8px 9px; border-bottom: 1px solid #d1fae5; }}
  tr:nth-child(even) td {{ background: #ecfdf5; }}
  .form-box {{ background: #ecfdf5; border-left: 4px solid #065f46; padding: 16px; border-radius: 4px; margin-top: 12px; }}
  input, select {{ padding: 7px 10px; border: 1px solid #065f46; border-radius: 4px; margin-right: 8px; }}
  button {{ background: #065f46; color: #fff; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; font-weight: bold; }}
  .result {{ margin-top: 12px; padding: 10px 14px; background: #ffffff; border: 1.5px solid #065f46; border-radius: 4px; font-weight: bold; color: #065f46; }}
</style></head><body><div class="wrap">
  <span class="badge">FreeRADIUS 3.x · Smart Campus UPL (Groupe 08)</span>
  <h1>Administration Graphique FreeRADIUS (802.1X / VLAN)</h1>
  <p>Serveurs actifs : <strong>RADIUS-01</strong> (<code>172.28.56.41:1812</code>) &amp; <strong>RADIUS-02</strong> (<code>172.28.56.42:1812</code>)</p>
  <h2>1. Comptes enregistrés et attribution dynamique de VLAN</h2>
  <table><thead><tr><th>Identifiant</th><th>VLAN attribué</th><th>Sous-réseau</th></tr></thead><tbody>{rows}</tbody></table>
  <h2>2. Test d'authentification en direct (radtest)</h2>
  <div class="form-box"><form method="POST">
    <select name="server">
      <option value="{RADIUS_HOST}:{RADIUS_PORT}" {"selected" if last_srv==f"{RADIUS_HOST}:{RADIUS_PORT}" else ""}>RADIUS-01 (Primaire)</option>
      <option value="{RADIUS2_HOST}:{RADIUS2_PORT}" {"selected" if last_srv==f"{RADIUS2_HOST}:{RADIUS2_PORT}" else ""}>RADIUS-02 (Secours)</option>
    </select>
    <input type="text" name="username" value="{html.escape(last_user)}" placeholder="Identifiant" size="26" required>
    <input type="password" name="password" placeholder="Mot de passe" required>
    <button type="submit">Tester l'accès</button>
  </form>{res_box}</div>
</div></body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))


if __name__ == "__main__":
    port = int(os.environ.get("GUI_PORT", "18090"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

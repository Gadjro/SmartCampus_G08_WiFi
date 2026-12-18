#!/usr/bin/env python3
"""
Serveur et Client RADIUS RFC 2865 / RFC 3580 (Dynamic VLAN Assignment)
Smart Campus UPL — Groupe 08
Permet de tester en direct l'authentification 802.1X/RADIUS, le refus d'accès,
l'attribution dynamique de VLAN (10/20/30) et le failover RADIUS-01 -> RADIUS-02.
"""

import hashlib
import os
import socket
import struct
import threading
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

ACCESS_REQUEST = 1
ACCESS_ACCEPT = 2
ACCESS_REJECT = 3

ATTR_USER_NAME = 1
ATTR_USER_PASSWORD = 2
ATTR_REPLY_MESSAGE = 18
ATTR_NAS_IDENTIFIER = 32
ATTR_TUNNEL_TYPE = 64
ATTR_TUNNEL_MEDIUM_TYPE = 65
ATTR_TUNNEL_PRIVATE_GROUP_ID = 81

TUNNEL_TYPE_VLAN = 13
TUNNEL_MEDIUM_IEEE_802 = 6


@dataclass
class RadiusUser:
    username: str
    password: str
    vlan_id: str
    role: str


def decode_pap_password(encrypted: bytes, secret: bytes, req_auth: bytes) -> str:
    """Déchiffre User-Password selon RFC 2865 Section 5.2."""
    out = bytearray()
    prev = req_auth
    for i in range(0, len(encrypted), 16):
        block = encrypted[i : i + 16]
        pad = hashlib.md5(secret + prev).digest()
        out.extend(b ^ p for b, p in zip(block, pad))
        prev = block
    return out.rstrip(b"\x00").decode("utf-8", errors="replace")


def encode_pap_password(password: str, secret: bytes, req_auth: bytes) -> bytes:
    """Chiffre User-Password selon RFC 2865 Section 5.2."""
    pwd_bytes = password.encode("utf-8")
    pad_len = (16 - (len(pwd_bytes) % 16)) % 16
    if len(pwd_bytes) == 0:
        pad_len = 16
    padded = pwd_bytes + b"\x00" * pad_len
    out = bytearray()
    prev = req_auth
    for i in range(0, len(padded), 16):
        block = padded[i : i + 16]
        h = hashlib.md5(secret + prev).digest()
        c = bytes(b ^ p for b, p in zip(block, h))
        out.extend(c)
        prev = c
    return bytes(out)


def parse_attributes(payload: bytes) -> Dict[int, bytes]:
    attrs: Dict[int, bytes] = {}
    idx = 0
    while idx + 2 <= len(payload):
        atype, alen = payload[idx], payload[idx + 1]
        if alen < 2 or idx + alen > len(payload):
            break
        attrs[atype] = payload[idx + 2 : idx + alen]
        idx += alen
    return attrs


def build_packet(code: int, identifier: int, authenticator: bytes, attrs: bytes, secret: bytes) -> bytes:
    length = 20 + len(attrs)
    header = struct.pack("!BBH16s", code, identifier, length, authenticator)
    if code in (ACCESS_ACCEPT, ACCESS_REJECT):
        resp_auth = hashlib.md5(header + attrs + secret).digest()
        header = struct.pack("!BBH16s", code, identifier, length, resp_auth)
    return header + attrs


def pack_attr(atype: int, val: bytes) -> bytes:
    return struct.pack("!BB", atype, 2 + len(val)) + val


def pack_tunnel_int(atype: int, tag: int, val: int) -> bytes:
    # RFC 2868 : 1 octet tag + 3 octets valeur (total 4 octets)
    packed_val = struct.pack("!I", (tag << 24) | (val & 0xFFFFFF))
    return pack_attr(atype, packed_val)


class RadiusServer:
    def __init__(self, host: str, port: int, secret: str, users: Dict[str, RadiusUser], name: str = "RADIUS-01"):
        self.host = host
        self.port = port
        self.secret = secret.encode("utf-8")
        self.users = users
        self.name = name
        self._sock: Optional[socket.socket] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> int:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.bind((self.host, self.port))
        self._sock.settimeout(0.2)
        self.port = self._sock.getsockname()[1]
        self._running = True
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()
        return self.port

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.5)
        if self._sock:
            self._sock.close()
            self._sock = None

    def _serve(self) -> None:
        assert self._sock is not None
        while self._running:
            try:
                data, addr = self._sock.recvfrom(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if len(data) < 20:
                continue
            code, ident, length, req_auth = struct.unpack("!BBH16s", data[:20])
            if code != ACCESS_REQUEST:
                continue
            attrs = parse_attributes(data[20:length])
            username = attrs.get(ATTR_USER_NAME, b"").decode("utf-8", errors="replace")
            enc_pwd = attrs.get(ATTR_USER_PASSWORD, b"")
            password = decode_pap_password(enc_pwd, self.secret, req_auth)

            user = self.users.get(username)
            if user and user.password == password:
                resp_attrs = (
                    pack_tunnel_int(ATTR_TUNNEL_TYPE, 0, TUNNEL_TYPE_VLAN)
                    + pack_tunnel_int(ATTR_TUNNEL_MEDIUM_TYPE, 0, TUNNEL_MEDIUM_IEEE_802)
                    + pack_attr(ATTR_TUNNEL_PRIVATE_GROUP_ID, user.vlan_id.encode("utf-8"))
                    + pack_attr(
                        ATTR_REPLY_MESSAGE,
                        f"[{self.name}] Access-Accept: {user.role} -> VLAN {user.vlan_id}".encode("utf-8"),
                    )
                )
                pkt = build_packet(ACCESS_ACCEPT, ident, req_auth, resp_attrs, self.secret)
            else:
                resp_attrs = pack_attr(
                    ATTR_REPLY_MESSAGE,
                    f"[{self.name}] Access-Reject: Identifiants invalides pour {username}".encode("utf-8"),
                )
                pkt = build_packet(ACCESS_REJECT, ident, req_auth, resp_attrs, self.secret)
            self._sock.sendto(pkt, addr)


def send_access_request(
    host: str, port: int, secret: str, username: str, password: str, nas_id: str = "AP-01-UPL", timeout: float = 1.5
) -> Tuple[int, Dict[int, bytes]]:
    sec = secret.encode("utf-8")
    req_auth = os.urandom(16)
    ident = int.from_bytes(os.urandom(1), "big")
    enc_pwd = encode_pap_password(password, sec, req_auth)
    attrs = (
        pack_attr(ATTR_USER_NAME, username.encode("utf-8"))
        + pack_attr(ATTR_USER_PASSWORD, enc_pwd)
        + pack_attr(ATTR_NAS_IDENTIFIER, nas_id.encode("utf-8"))
    )
    pkt = build_packet(ACCESS_REQUEST, ident, req_auth, attrs, sec)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        s.sendto(pkt, (host, port))
        resp, _ = s.recvfrom(4096)
    rcode, _, rlen, _ = struct.unpack("!BBH16s", resp[:20])
    return rcode, parse_attributes(resp[20:rlen])

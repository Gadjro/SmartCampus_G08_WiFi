#!/usr/bin/env python3
"""Configure la VM OpenWrt 23.05.5 via sa console série (127.0.0.1:4321) et vérifie UCI."""
import socket
import time

HOST, PORT = "127.0.0.1", 4321


def run_serial_cmds(cmds: list[str]) -> str:
    with socket.create_connection((HOST, PORT), timeout=5) as s:
        s.settimeout(0.5)
        s.sendall(b"\n")
        time.sleep(0.4)
        try:
            s.recv(4096)
        except socket.timeout:
            pass
        out = []
        for cmd in cmds:
            s.sendall((cmd + "\n").encode())
            time.sleep(0.45)
            while True:
                try:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    out.append(chunk.decode("utf-8", errors="replace"))
                except socket.timeout:
                    break
        return "".join(out)


if __name__ == "__main__":
    commands = [
        "uci set system.@system[0].hostname='UPL-AP-01'",
        "uci set network.vlan30=interface",
        "uci set network.vlan30.proto='none'",
        "uci set network.vlan30.device='br-lan.30'",
        "uci set network.vlan100=interface",
        "uci set network.vlan100.proto='none'",
        "uci set network.vlan100.device='br-lan.100'",
        "uci set firewall.invites=zone",
        "uci set firewall.invites.name='invites'",
        "uci set firewall.invites.network='vlan100'",
        "uci set firewall.invites.input='REJECT'",
        "uci set firewall.invites.output='ACCEPT'",
        "uci set firewall.invites.forward='REJECT'",
        "uci set firewall.block_invites=rule",
        "uci set firewall.block_invites.name='Block-Invites-To-Internal-Campus'",
        "uci set firewall.block_invites.src='invites'",
        "uci set firewall.block_invites.dest='*'",
        "uci set firewall.block_invites.dest_ip='10.10.0.0/16'",
        "uci set firewall.block_invites.proto='all'",
        "uci set firewall.block_invites.target='DROP'",
        "uci commit",
        "cat /etc/openwrt_release | head -n 2",
        "uci show firewall.invites",
        "uci show firewall.block_invites",
    ]
    print(run_serial_cmds(commands))

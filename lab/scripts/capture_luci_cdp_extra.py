#!/usr/bin/env python3
"""Capture des onglets graphiques OpenWrt LuCI : Sécurité 802.1X, Roaming 802.11k/v/r, UPL-Invites et Interfaces."""
import asyncio
import base64
import json
import subprocess
import time
import urllib.request
from pathlib import Path
import websockets

SHOTS = Path(__file__).resolve().parent.parent.parent / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


async def cdp_capture():
    targets = json.loads(urllib.request.urlopen("http://127.0.0.1:9230/json").read())
    ws_url = targets[0]["webSocketDebuggerUrl"]

    async with websockets.connect(ws_url, max_size=20 * 1024 * 1024) as ws:
        msg_id = 0

        async def call(method, params=None):
            nonlocal msg_id
            msg_id += 1
            await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
            while True:
                resp = json.loads(await ws.recv())
                if resp.get("id") == msg_id:
                    return resp.get("result", {})

        await call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        await call("Page.enable")

        # Login LuCI
        await call("Page.navigate", {"url": "http://127.0.0.1:18088/cgi-bin/luci/"})
        await asyncio.sleep(2.0)
        await call("Runtime.evaluate", {"expression": "document.querySelector('button[type=submit], input[type=submit], .cbi-button-positive').click()"})
        await asyncio.sleep(2.5)

        # 1. Network -> Interfaces (VLAN 30, VLAN 100, LAN)
        await call("Page.navigate", {"url": "http://127.0.0.1:18088/cgi-bin/luci/admin/network/network"})
        await asyncio.sleep(3.5)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07g_openwrt_luci_interfaces.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07g_openwrt_luci_interfaces.png")

        # 2. Network -> Wireless -> Edit UPL-Campus -> onglet Wireless Security
        await call("Page.navigate", {"url": "http://127.0.0.1:18088/cgi-bin/luci/admin/network/wireless"})
        await asyncio.sleep(3.5)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const btns = Array.from(document.querySelectorAll('button')).filter(b => b.textContent.trim() === 'Edit');
                if (btns[0]) btns[0].click();
            })()
        """})
        await asyncio.sleep(2.5)
        # Cliquer sur le 2e onglet de Interface Configuration (Wireless Security)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const tabs = Array.from(document.querySelectorAll('.cbi-tabmenu li a, ul.cbi-tabmenu li'));
                const sec = tabs.find(el => el.textContent.includes('Wireless Security'));
                if (sec) sec.click();
            })()
        """})
        await asyncio.sleep(2.0)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07e_openwrt_luci_encryption.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07e_openwrt_luci_encryption.png")

        # 3. Onglet WLAN roaming (802.11k/v/r)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const tabs = Array.from(document.querySelectorAll('.cbi-tabmenu li a, ul.cbi-tabmenu li'));
                const roam = tabs.find(el => el.textContent.includes('WLAN roaming'));
                if (roam) roam.click();
            })()
        """})
        await asyncio.sleep(2.0)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07d_openwrt_luci_wlan_roaming.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07d_openwrt_luci_wlan_roaming.png")

        # 4. Fermer modal puis Edit sur UPL-Invites (2e bouton Edit)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const dis = Array.from(document.querySelectorAll('button')).find(b => b.textContent.trim() === 'Dismiss');
                if (dis) dis.click();
            })()
        """})
        await asyncio.sleep(1.5)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const btns = Array.from(document.querySelectorAll('button')).filter(b => b.textContent.trim() === 'Edit');
                if (btns[1]) btns[1].click();
            })()
        """})
        await asyncio.sleep(2.5)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const tabs = Array.from(document.querySelectorAll('.cbi-tabmenu li a, ul.cbi-tabmenu li'));
                const adv = tabs.find(el => el.textContent.includes('Advanced Settings') && el.closest('[data-tab]')?.parentElement?.closest('.cbi-section'));
                if (adv) adv.click();
            })()
        """})
        await asyncio.sleep(1.5)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07f_openwrt_luci_invites.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07f_openwrt_luci_invites.png")


if __name__ == "__main__":
    proc = subprocess.Popen(
        [
            "chromium", "--headless=new", "--no-sandbox", "--disable-gpu",
            "--user-data-dir=/tmp/cdp_prof2", "--remote-debugging-port=9230", "about:blank"
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(15):
            try:
                urllib.request.urlopen("http://127.0.0.1:9230/json", timeout=1)
                break
            except Exception:
                time.sleep(0.5)
        asyncio.run(cdp_capture())
    finally:
        proc.terminate()
        proc.wait(timeout=5)

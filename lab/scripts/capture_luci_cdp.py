#!/usr/bin/env python3
"""Capture des pages graphiques OpenWrt LuCI via Chromium DevTools Protocol (CDP)."""
import asyncio
import base64
import json
import subprocess
import time
import urllib.request
from pathlib import Path
import websockets

SHOTS = Path("/mnt/sauvegarde/SmartCampus_G08_WiFi/screenshots")
SHOTS.mkdir(parents=True, exist_ok=True)


async def cdp_capture():
    # Récupère le WebSocket debugger URL
    targets = json.loads(urllib.request.urlopen("http://127.0.0.1:9229/json").read())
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

        # 1. Login LuCI (root, mot de passe vide)
        await call("Page.navigate", {"url": "http://127.0.0.1:18088/cgi-bin/luci/"})
        await asyncio.sleep(2.0)
        await call("Runtime.evaluate", {"expression": "document.querySelector('button[type=submit], input[type=submit], .cbi-button-positive').click()"})
        await asyncio.sleep(2.5)

        # 2. Network -> Wireless (UPL-Campus + UPL-Invites)
        await call("Page.navigate", {"url": "http://127.0.0.1:18088/cgi-bin/luci/admin/network/wireless"})
        await asyncio.sleep(3.5)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07_openwrt_luci_web.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07_openwrt_luci_web.png")

        # 3. Ouvrir Edit sur UPL-Campus puis onglet Wireless Security (data-tab="encryption")
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const btns = Array.from(document.querySelectorAll('button'));
                const ed = btns.find(b => b.textContent.trim() === 'Edit');
                if (ed) ed.click();
            })()
        """})
        await asyncio.sleep(2.5)
        await call("Runtime.evaluate", {"expression": """
            (() => {
                const tab = document.querySelector('[data-tab="encryption"] a, [data-tab="encryption"]');
                if (tab) tab.click();
            })()
        """})
        await asyncio.sleep(2.0)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07b_openwrt_luci_security.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07b_openwrt_luci_security.png")

        # 4. Network -> Firewall -> Traffic Rules (scroll en bas pour voir Block-Invites-To-Internal-Campus)
        await call("Page.navigate", {"url": "http://127.0.0.1:18088/cgi-bin/luci/admin/network/firewall/rules"})
        await asyncio.sleep(3.5)
        await call("Runtime.evaluate", {"expression": "window.scrollTo(0, document.body.scrollHeight)"})
        await asyncio.sleep(1.0)
        res = await call("Page.captureScreenshot", {"format": "png"})
        (SHOTS / "07c_openwrt_luci_firewall.png").write_bytes(base64.b64decode(res["data"]))
        print("Saved 07c_openwrt_luci_firewall.png")


if __name__ == "__main__":
    proc = subprocess.Popen(
        [
            "chromium", "--headless=new", "--no-sandbox", "--disable-gpu",
            "--user-data-dir=/tmp/cdp_prof", "--remote-debugging-port=9229", "about:blank"
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(15):
            try:
                urllib.request.urlopen("http://127.0.0.1:9229/json", timeout=1)
                break
            except Exception:
                time.sleep(0.5)
        asyncio.run(cdp_capture())
    finally:
        proc.terminate()
        proc.wait(timeout=5)

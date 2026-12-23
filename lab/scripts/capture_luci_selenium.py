#!/usr/bin/env python3
"""Capture des pages graphiques OpenWrt LuCI (Wireless, Sécurité 802.1X, Pare-feu) via Selenium."""
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

SHOTS = Path(__file__).resolve().parent.parent.parent / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)

opts = Options()
opts.add_argument("--headless=new")
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")
opts.add_argument("--window-size=1280,920")

driver = webdriver.Chrome(options=opts)
try:
    driver.get("http://127.0.0.1:18088/cgi-bin/luci/")
    time.sleep(2)
    # Connexion LuCI (root, mot de passe vide)
    btn = driver.find_element(By.CSS_SELECTOR, "button.cbi-button-positive, input[type='submit'], button[type='submit']")
    btn.click()
    time.sleep(2.5)

    # 1. Network -> Wireless (Vue d'ensemble des 2 SSID : UPL-Campus & UPL-Invites)
    driver.get("http://127.0.0.1:18088/cgi-bin/luci/admin/network/wireless")
    time.sleep(3.5)
    driver.save_screenshot(str(SHOTS / "07_openwrt_luci_web.png"))
    print("Saved 07_openwrt_luci_web.png")

    # 2. Cliquer sur 'Edit' de UPL-Campus puis onglet 'Wireless Security' si disponible
    edit_btns = driver.find_elements(By.XPATH, "//button[contains(., 'Edit')]")
    if edit_btns:
        edit_btns[0].click()
        time.sleep(2.5)
        sec_tabs = driver.find_elements(By.XPATH, "//a[contains(., 'Wireless Security')] | //li[contains(., 'Wireless Security')]")
        if sec_tabs:
            sec_tabs[0].click()
            time.sleep(2.0)
        driver.save_screenshot(str(SHOTS / "07b_openwrt_luci_security.png"))
        print("Saved 07b_openwrt_luci_security.png")

    # 3. Network -> Firewall -> Traffic Rules
    driver.get("http://127.0.0.1:18088/cgi-bin/luci/admin/network/firewall/rules")
    time.sleep(3.0)
    driver.save_screenshot(str(SHOTS / "07c_openwrt_luci_firewall.png"))
    print("Saved 07c_openwrt_luci_firewall.png")
finally:
    driver.quit()

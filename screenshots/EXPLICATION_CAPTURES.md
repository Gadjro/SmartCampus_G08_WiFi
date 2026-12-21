# Guide des Captures d'Écran et Commandes — Groupe 08 (Smart Campus UPL)

Ce document explique chaque capture du dossier `screenshots/` ainsi que la commande utilisée pour la produire, afin de préparer la présentation.

## 1. `01_heatmap_couverture.png` — Couverture Radio (Simulation)
- **Commande :** `python3 rf_study/rf_coverage_study.py`
- **Ce qu'elle montre :** Le bâtiment de 60 m × 35 m découpé en 3 zones couvertes par `AP-01`, `AP-02` et `AP-03`. Selon la simulation intra-bâtiment (puissance 20 dBm, perte murs 4–8 dB), 99,91 % de la surface atteint au moins -67 dBm.

## 2. `02_plan_frequences.png` — Plan de Fréquences (2,4 GHz et 5 GHz)
- **Commande :** `python3 rf_study/rf_coverage_study.py`
- **Ce qu'elle montre :** Les canaux choisis pour limiter les interférences entre bornes voisines :
  - 2,4 GHz (largeur 20 MHz) : canaux `1`, `6`, `11`.
  - 5 GHz (largeur 80 MHz) : canaux `36`, `52 (DFS)` et `100 (DFS)`.

## 3. `03_config_openwrt_hostapd.png` — OpenWrt 23.05.5 & `hostapd`
- **Commandes :**
  - Dans la VM OpenWrt : `uci show firewall.invites` et `uci show firewall.block_invites`
  - Sur les bornes : `grep -E '^(ssid|ieee8021x|auth_server_addr|ap_isolate|bridge)=' configs/hostapd/hostapd-ap01.conf`
- **Ce qu'elle montre :** La configuration réelle du pare-feu OpenWrt qui isole le `VLAN 100` (`UPL-Invites`) en bloquant (`DROP`) tout accès vers `10.10.0.0/16`, et les paramètres `hostapd` de `UPL-Campus` (`ieee8021x=1`, `RADIUS-01` & `RADIUS-02`).

## 4. `04_auth_radius_accept_reject.png` — Authentification réelle FreeRADIUS 3.x
- **Commandes :** `docker exec upl-radius-01 radtest ...` (avec mots de passe masqués) + test `Access-Reject` + test de secours sur `upl-radius-02`.
- **Ce qu'elle montre :** Un vrai serveur FreeRADIUS répondant `Access-Accept` avec `Tunnel-Private-Group-Id = "30"` (étudiant) et `"20"` (enseignant), refusant un mauvais mot de passe (`Access-Reject`), et la reprise par `RADIUS-02`.

## 5. `06_test_reception_pytest.png` — Validation automatisée (`pytest`)
- **Commande :** `python3 -m pytest -v tests/`
- **Ce qu'elle montre :** L'exécution des 12 tests automatisés : sécurité Git (aucun secret exposé), syntaxe réelle `hostapd`, génération/vérification PKI, échanges RADIUS et simulation de la politique pare-feu d'isolation.

## 6. `07_openwrt_luci_web.png` & `08_freeradius_web_gui.png` — Interfaces Graphiques
- **URLs :** `http://127.0.0.1:18088/cgi-bin/luci/` (OpenWrt LuCI) et `http://127.0.0.1:18090` (FreeRADIUS Web GUI).
- **Ce qu'elles montrent :** Les deux interfaces graphiques Web prêtes pour la démonstration.

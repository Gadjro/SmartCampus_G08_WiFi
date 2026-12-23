# Dossier `captures/` — Explication Claire de Toutes les Captures du Projet
## Smart Campus UPL · Groupe 08 (Brou Tracy & Zao Ruth — UTT LOKO)

Ce dossier rassemble toutes les preuves visuelles du projet dans l'ordre exact de la présentation. Pour chaque capture, vous avez **ce qu'on voit à l'écran**, **ce que cela prouve techniquement**, et **la phrase simple à dire au jury**.

---

### 1. `01_couverture_radio_heatmap.png` — Couverture Wi-Fi du Bâtiment (60 m × 35 m)
- **Ce qu'on voit :** La carte thermique du signal Wi-Fi sur les `2 100 m²` du bâtiment (Hall & Amphi à gauche, Labo R&T au centre, Bibliothèque à droite) avec les 3 bornes `AP-01`, `AP-02` et `AP-03`.
- **Ce que cela prouve :** Malgré l'atténuation des murs en béton (`-8 dB`) et des cloisons vitrées (`-4 dB`), **99,91 %** de la surface reçoit un signal supérieur ou égal à **`-67 dBm`** (le seuil requis pour les appels vidéo et la VoIP sans coupure), avec un rapport signal/bruit moyen de **`42,13 dB`**.
- **À dire au jury :** *« Trois bornes Wi-Fi 6 placées au plafond suffisent à couvrir 99,91 % des 2 100 m² au-dessus du seuil qualité visioconférence de -67 dBm. »*

---

### 2. `02_plan_frequences_24_5ghz.png` — Plan de Fréquences Sans Interférence
- **Ce qu'on voit :** La répartition des canaux radio sur les bandes `2,4 GHz` et `5 GHz` entre les trois bornes.
- **Ce que cela prouve :** Aucune borne voisine n'utilise la même fréquence :
  - En **2,4 GHz (largeur 20 MHz)** : canaux orthogonaux **`1`**, **`6`** et **`11`**.
  - En **5 GHz (largeur 80 MHz)** : canaux non chevauchants **`36`**, **`52 (DFS)`** et **`100 (DFS)`**.
- **À dire au jury :** *« Nous avons séparé les fréquences des trois bornes sur 1 / 6 / 11 et 36 / 52 / 100 pour éliminer toute interférence co-canal. »*

---

### 3. `03_configuration_openwrt_hostapd.png` — Configuration Système OpenWrt & `hostapd`
- **Ce qu'on voit :** Les règles UCI d'OpenWrt 23.05.5 (`firewall.invites` et `firewall.block_invites`) ainsi que les paramètres clés de `hostapd` (`UPL-Campus`, `ieee8021x=1`, `10.10.56.41` / `.42`, `UPL-Invites`, `ap_isolate=1`, `br-vlan100`).
- **Ce que cela prouve :** La configuration sous le capot correspond exactement à ce qui est affiché dans l'interface graphique Web LuCI.

---

### 4. `04_auth_radius_accept_reject.png` — Preuve d'Authentification 802.1X / FreeRADIUS
- **Ce qu'on voit :** Trois tests réels envoyés au serveur FreeRADIUS :
  1. `etudiant.tracy@campus.test` → **`Access-Accept`** avec **`Tunnel-Private-Group-Id = "30"`** (VLAN 30 Étudiants).
  2. Mauvais mot de passe → **`Access-Reject`** (accès bloqué immédiatement).
  3. Coupure de `RADIUS-01` → bascule automatique sur **`RADIUS-02`** qui autorise `prof.reseaux@campus.test` dans le **`VLAN 20`** (Enseignants).
- **À dire au jury :** *« Un seul Wi-Fi UPL-Campus suffit : FreeRADIUS reconnaît la personne et l'envoie automatiquement dans le VLAN 10, 20 ou 30, avec bascule de secours sur RADIUS-02. »*

---

### 5. `05_validation_12_tests_pytest.png` — 12 Tests Automatisés Validés sur 12
- **Ce qu'on voit :** L'exécution sous Windows PowerShell de `python -m pytest -v tests/` affichant **`12 passed`**.
- **Ce que cela prouve :** Toute la chaîne (certificats X.509 PKI, aucun mot de passe en clair dans Git, syntaxe OpenWrt/hostapd, attribution dynamique des VLAN, bascule RADIUS-02 et isolation VLAN 100) est vérifiée automatiquement sans aucune erreur.

---

### 6. `06_openwrt_luci_vue_generale_wifi.png` — Interface Graphique OpenWrt LuCI (Points d'Accès)
- **Ce qu'on voit :** Le menu graphique **Network → Wireless** d'OpenWrt 23.05.5 montrant nos deux réseaux diffusés simultanément : **`UPL-Campus`** et **`UPL-Invites`**.
- **À dire au jury :** *« Sur une même borne OpenWrt, nous diffusons UPL-Campus pour les membres de l'université et UPL-Invites pour les visiteurs externes. »*

---

### 7. `07_openwrt_luci_upl_campus_config.png` — Configuration Graphique de `UPL-Campus`
- **Ce qu'on voit :** La fenêtre d'édition graphique du point d'accès **`UPL-Campus`** dans OpenWrt LuCI : bande `5 GHz`, canal `36 (5180 MHz)`, mode `Access Point`, attaché au VLAN, avec les onglets **Wireless Security** (WPA2-EAP / FreeRADIUS) et **WLAN roaming** (`802.11r` Mobility Domain `a1b2`).

---

### 8. `08_openwrt_luci_parefeu_vlan100.png` — Règle Pare-feu Graphique d'Isolation `VLAN 100`
- **Ce qu'on voit :** Dans **Network → Firewall → Traffic Rules**, la règle **`Block-Invites-To-Internal-Campus`** active : tout trafic venant de la zone **`invites`** vers **`10.10.0.0/16`** a pour action **`Drop`**.
- **À dire au jury :** *« Un visiteur connecté sur UPL-Invites a accès à Internet, mais le pare-feu bloque tout paquet dirigé vers les serveurs internes du campus. »*

---

### 9. `09_freeradius_interface_web.png` — Interface Web Graphique FreeRADIUS
- **Ce qu'on voit :** Le tableau de bord Web FreeRADIUS (`http://127.0.0.1:18090`) listant les comptes enregistrés (`Tracy`, `Ruth`, `Koffi` → VLAN 30 ; `Prof` → VLAN 20 ; `Admin` → VLAN 10) et le formulaire permettant de tester un compte en direct devant le jury.

---

### 10. `10_studio_3d_interactif_campus.png` — Maquette 3D Interactive du Bâtiment & Mobilité
- **Ce qu'on voit :** Notre Studio 3D Web (`http://127.0.0.1:18095`) représentant le bâtiment `60 m × 35 m`, les 3 bornes `AP-01 / AP-02 / AP-03`, la baie serveurs et les personnages **Tracy** et **Ruth** que l'on déplace en temps réel pour visualiser la bascule Wi-Fi en **`21,4 ms`** (`802.11k/v/r`).

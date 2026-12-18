# Smart Campus UPL — Groupe 08 : Réseau Wi-Fi et Mobilité

**Binôme :** BROU TRACY & ZAO RUTH — Licence 3 Réseaux et Télécommunications (2025 – 2026)

## Architecture du Projet
- `rf_study/` : Étude de couverture radio (3 AP, modèle ITU-R P.1238), plan de fréquences (2,4 / 5 / 6 GHz) et simulation de mobilité 802.11k/v/r.
- `configs/openwrt/` & `configs/hostapd/` : Configurations UCI OpenWrt et `hostapd` multi-SSID (`UPL-Campus` WPA2/WPA3-Enterprise 802.1X + `UPL-Invites` isolé sur VLAN 100).
- `lab/` : Laboratoire autonome portable (Windows & Linux) avec Docker Compose (`FreeRADIUS-01/02`, PKI X.509, `moodle-mock`) et serveur/client RADIUS RFC 2865/3580 pour les tests en direct.
- `tests/` : Suite complète de tests unitaires, tests d'authentification RADIUS, failover et test de réception (isolation VLAN 100).
- `screenshots/` : Captures d'écran de chaque étape.
- `docs/` : Rapport Technique Final (UTT LOKO) et Guide Pédagogique.

## Lancement rapide (Linux & Windows)

### 1. Préparer les secrets locaux (jamais commités dans Git)
```bash
cp .env.example .env
```

### 2. Lancer le laboratoire Docker (Windows PowerShell ou Linux)
- **Linux / macOS :** `./lab/scripts/start_lab.sh`
- **Windows (PowerShell) :** `.\lab\scripts\start_lab.ps1`

### 3. Exécuter les tests unitaires, RADIUS et Test de Réception
```bash
python3 -m pytest -v tests/
```

### 4. Regénérer l'étude radio, les graphiques de mobilité et le rapport PDF
```bash
python3 rf_study/rf_coverage_study.py
python3 rf_study/mobility_80211kvr_sim.py
python3 docs/generate_report.py
```

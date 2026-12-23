# Smart Campus UPL — Groupe 08 : Réseau Wi-Fi et Mobilité

**Établissement :** Université Tertiaire et Technologique LOKO (UTT LOKO)  
**Filière :** Licence 3 Réseaux et Télécommunications (2025 – 2026)  
**Binôme :** **BROU TRACY** & **ZAO RUTH**

---

## Démarrage Clé-en-Main sous Windows (1 Double-Clic)

Tout l'environnement est automatisé. Si OpenWrt, QEMU, Docker ou Python ne sont pas encore configurés sur votre PC, le lanceur s'occupe automatiquement de les installer, de télécharger OpenWrt 23.05.5 et d'injecter toutes les configurations du Groupe 08.

1. Double-cliquez sur **`LANCER_PROJET_WINDOWS.bat`** *(ou exécutez `.\lancer_projet.ps1` dans PowerShell)*.
2. Une fois le lancement terminé, les **3 interfaces Web du projet** s'ouvrent automatiquement :
   - **OpenWrt 23.05.5 LuCI (Points d'accès Wi-Fi & Pare-feu)** : `http://127.0.0.1:18088/cgi-bin/luci/`  
     *(Utilisateur : `root` — Mot de passe : laisser vide)*
   - **Interface Graphique FreeRADIUS (802.1X & Attribution VLAN)** : `http://127.0.0.1:18090/`
   - **Studio 3D & Motion Interactif du Bâtiment UPL** : `http://127.0.0.1:18095/` *(port libre automatique)*

---

## Structure du Projet

- `LANCER_PROJET_WINDOWS.bat` / `install_windows.ps1` / `lancer_projet.ps1` : Installation et démarrage automatique complet sous Windows.
- `GUIDE_COMPLET_PROJET_ET_SOUTENANCE.md` : **À lire en premier** — le projet raconté comme une histoire simple, tous les termes techniques expliqués, où cliquer dans les interfaces graphiques et comment présenter devant le jury.
- `docs/` :
  - `Rapport_Technique_Final_G08_UTT_LOKO.pdf` : Rapport technique complet du Groupe 08 (21 pages).
  - `Guide_Explication_Projet_G08.pdf` : Version PDF illustrée du guide pédagogique.
- `captures/` : Toutes les captures d'écran du projet accompagnées de `EXPLICATION_CAPTURES.md`.
- `studio_3d/` : Maquette 3D interactive du bâtiment (`60 m × 35 m`) avec déplacement de Tracy et Ruth, film explicatif de 150 s, schémas animés, atelier et glossaire.
- `configs/openwrt/` & `configs/hostapd/` : Configurations des points d'accès (`UPL-Campus` WPA2/WPA3-Enterprise 802.1X, `802.11k/v/r`, et `UPL-Invites` isolé sur `VLAN 100`).
- `lab/` : Serveurs FreeRADIUS primaire/secours (`docker-compose.yml`), PKI X.509 (`generate_pki.py`), interface Web FreeRADIUS et provisionnement automatique de la VM OpenWrt 23.05.5 (`provision_openwrt_auto.py`).
- `rf_study/` : Étude mathématique de couverture radio (`99,91 % ≥ -67 dBm`) et simulation d'itinérance `802.11k/v/r` (`21,4 ms`).
- `tests/` : Suite de 12 tests automatisés (`python -m pytest -v tests/`).

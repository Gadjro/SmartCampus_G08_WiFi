#!/usr/bin/env python3
"""
Génère le Rapport Technique Final PDF (UTT LOKO — Style A Éditorial Moderne)
Version claire, légère et accessible — sans jargon inutile, avec explication de chaque commande.
Binôme : BROU TRACY & ZAO RUTH — Groupe 08 (Smart Campus UPL)
"""

import base64
from pathlib import Path
import weasyprint

BASE_DIR = Path("/mnt/sauvegarde/SmartCampus_G08_WiFi")
DOCS_DIR = BASE_DIR / "docs"
SHOTS_DIR = BASE_DIR / "screenshots"
OUTPUT_PDF = DOCS_DIR / "Rapport_Technique_Final_G08_UTT_LOKO.pdf"

LOGO_LEFT = "/home/marcandre8/.gemini/antigravity/brain/910fa43e-8e0c-439e-8d17-05e01033e474/.user_uploaded/media_1797552829869.png"
LOGO_RIGHT = "/home/marcandre8/.gemini/antigravity/brain/910fa43e-8e0c-439e-8d17-05e01033e474/.user_uploaded/media_1797552851605.png"


def img_to_b64(path: str | Path) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


logo_left_b64 = img_to_b64(LOGO_LEFT)
logo_right_b64 = img_to_b64(LOGO_RIGHT)

shot_01 = img_to_b64(SHOTS_DIR / "01_heatmap_couverture.png")
shot_02 = img_to_b64(SHOTS_DIR / "02_plan_frequences.png")
shot_03 = img_to_b64(SHOTS_DIR / "03_config_openwrt_hostapd.png")
shot_04 = img_to_b64(SHOTS_DIR / "04_auth_radius_accept_reject.png")
shot_05 = img_to_b64(SHOTS_DIR / "05_mesures_mobilite_roaming.png")
shot_06 = img_to_b64(SHOTS_DIR / "06_test_reception_pytest.png")

HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Rapport Technique Final — Groupe 08 Smart Campus UPL</title>
<style>
  @page {{
    size: A4;
    margin: 22mm 18mm 22mm 18mm;
    @bottom-left {{
      content: "Smart Campus UPL · Groupe 08 — Réseau Wi-Fi et Mobilité";
      font-family: "DejaVu Sans", Arial, sans-serif;
      font-size: 8.5pt;
      color: #4b5563;
    }}
    @bottom-right {{
      content: "Page " counter(page) " / " counter(pages);
      font-family: "DejaVu Sans", Arial, sans-serif;
      font-size: 8.5pt;
      color: #065f46;
      font-weight: bold;
    }}
  }}
  @page :first {{
    margin: 22mm 18mm 22mm 18mm;
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}

  body {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.65;
    color: #1f2937;
    background: #ffffff;
    margin: 0;
    padding: 0;
  }}

  .cover {{
    page-break-after: always;
    min-height: 248mm;
    padding-left: 14mm;
    border-left: 5px solid #065f46;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .cover-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 14px;
    border-bottom: 1.5px solid #a7f3d0;
  }}

  .header-side {{
    display: flex;
    align-items: center;
    gap: 10px;
    max-width: 48%;
  }}

  .header-side.right {{
    justify-content: flex-end;
    text-align: right;
  }}

  .header-side img {{
    height: 54px;
    width: auto;
  }}

  .header-text {{
    font-size: 8.5pt;
    line-height: 1.4;
    color: #065f46;
    font-weight: bold;
  }}

  .cover-main {{
    margin-top: 22mm;
    margin-bottom: 16mm;
  }}

  .cover-kicker {{
    display: inline-block;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 5px 14px;
    border-radius: 4px;
    font-size: 9pt;
    font-weight: bold;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 18px;
  }}

  .cover-title {{
    font-size: 21pt;
    line-height: 1.3;
    color: #065f46;
    font-weight: bold;
    margin: 0 0 16px 0;
  }}

  .cover-desc {{
    font-size: 11pt;
    line-height: 1.65;
    color: #374151;
    margin: 0 0 26px 0;
  }}

  .cover-meta {{
    background: #ecfdf5;
    border-left: 4px solid #065f46;
    padding: 18px 22px;
    border-radius: 0 6px 6px 0;
  }}

  .cover-meta p {{
    margin: 6px 0;
    font-size: 10.5pt;
    text-align: left;
  }}

  .cover-footer {{
    border-top: 1px solid #a7f3d0;
    padding-top: 12px;
    font-size: 9pt;
    color: #4b5563;
    display: flex;
    justify-content: space-between;
  }}

  h1 {{
    font-size: 15.5pt;
    color: #065f46;
    border-bottom: 2px solid #065f46;
    padding-bottom: 6px;
    margin-top: 0;
    margin-bottom: 16px;
    page-break-after: avoid;
  }}

  h2 {{
    font-size: 12pt;
    color: #065f46;
    margin-top: 20px;
    margin-bottom: 10px;
    page-break-after: avoid;
  }}

  p {{
    margin: 0 0 12px 0;
    text-align: justify;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 14px 0 18px 0;
    font-size: 9.5pt;
    page-break-inside: avoid;
  }}

  th {{
    background: #065f46;
    color: #ffffff;
    text-align: left;
    padding: 9px 11px;
    font-weight: bold;
  }}

  td {{
    padding: 8px 11px;
    border-bottom: 1px solid #a7f3d0;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{
    background: #ecfdf5;
  }}

  .figure-page {{
    page-break-before: always;
  }}

  .figure-frame {{
    border: 1px solid #a7f3d0;
    background: #ffffff;
    padding: 10px;
    border-radius: 6px;
    text-align: center;
    margin: 12px 0 16px 0;
  }}

  .figure-frame img {{
    max-width: 100%;
    max-height: 122mm;
    width: auto;
    height: auto;
    display: block;
    margin: 0 auto;
  }}

  .figure-caption {{
    font-size: 9pt;
    color: #065f46;
    font-weight: bold;
    margin-top: 8px;
  }}

  .interp-box {{
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #065f46;
    border-radius: 0 6px 6px 0;
    padding: 14px 18px;
    margin-top: 10px;
    page-break-inside: avoid;
  }}

  .interp-title {{
    font-size: 10.5pt;
    font-weight: bold;
    color: #065f46;
    margin-bottom: 6px;
  }}

  .interp-box p {{
    margin: 0;
    font-size: 10pt;
    line-height: 1.65;
  }}

  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 9pt;
    background: #ecfdf5;
    color: #065f46;
    padding: 1px 5px;
    border-radius: 3px;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE DE GARDE ==================== -->
<div class="cover">
  <div class="cover-header">
    <div class="header-side">
      <img src="data:image/png;base64,{logo_left_b64}" alt="UTT LOKO">
      <div class="header-text">Université Tertiaire &amp; Technologique LOKO</div>
    </div>
    <div class="header-side right">
      <div class="header-text">République de Côte d'Ivoire<br>Union · Discipline · Travail</div>
      <img src="data:image/png;base64,{logo_right_b64}" alt="Côte d'Ivoire">
    </div>
  </div>

  <div class="cover-main">
    <div class="cover-kicker">Rapport Technique Final — Projet Intégrateur</div>
    <h1 class="cover-title" style="border:none;">Réseau Wi-Fi et Mobilité d'un Smart Campus<br>(WPA3-Enterprise, 802.1X/RADIUS &amp; Itinérance 802.11k/v/r)</h1>
    <p class="cover-desc">
      Mise en place complète du réseau sans fil du campus : étude de couverture avec 3 bornes Wi-Fi,
      séparation des étudiants et des visiteurs, vérification des comptes par serveur RADIUS et
      déplacement sans coupure entre les bornes.
    </p>

    <div class="cover-meta">
      <p><strong>Binôme :</strong> BROU TRACY &amp; ZAO RUTH</p>
      <p><strong>Niveau :</strong> Licence 3 Réseaux et Télécommunications</p>
      <p><strong>Groupe :</strong> Groupe 08 — Smart Campus UPL</p>
      <p><strong>Année Académique :</strong> 2025 – 2026</p>
    </div>
  </div>

  <div class="cover-footer">
    <span>Département Réseaux et Télécommunications</span>
    <span>Smart Campus UPL · Groupe 08</span>
  </div>
</div>

<!-- ==================== 1. PRÉSENTATION SIMPLE ==================== -->
<h1>1. Objectif du Projet et Organisation du Réseau</h1>
<p>
  Notre objectif dans le <strong>Groupe 08</strong> est de donner un accès Wi-Fi fiable, rapide et
  sécurisé à tout le campus. Pour cela, nous avons installé <strong>3 bornes Wi-Fi</strong>
  (configurées avec <strong>OpenWrt</strong> et <strong>hostapd</strong>) et nous les avons reliées
  au serveur de vérification des comptes (<strong>FreeRADIUS</strong>) et au serveur d'adresses IP
  (<strong>DHCP</strong>).
</p>

<h2>1.1 Les 3 étapes d'une connexion Wi-Fi sur le campus</h2>
<div style="margin: 16px 0; text-align:center;">
  <svg width="100%" height="195" viewBox="0 0 690 195" xmlns="http://www.w3.org/2000/svg">
    <rect x="8" y="18" width="198" height="158" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="107" y="45" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">1. BORNES WI-FI (G08)</text>
    <text x="107" y="74" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">3 Bornes : AP-01, AP-02, AP-03</text>
    <text x="107" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">UPL-Campus (Étudiants/Profs)</text>
    <text x="107" y="118" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">UPL-Invites (Visiteurs isolés)</text>
    <text x="107" y="144" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9" font-weight="bold" fill="#065f46">Déplacement fluide 802.11k/v/r</text>

    <line x1="206" y1="97" x2="242" y2="97" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="242,92 252,97 242,102" fill="#065f46"/>

    <rect x="252" y="18" width="198" height="158" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="351" y="45" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">2. VÉRIFICATION &amp; IP</text>
    <text x="351" y="76" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Serveurs RADIUS-01 et 02</text>
    <text x="351" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Vérifie le compte + choisit le VLAN)</text>
    <text x="351" y="122" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Serveurs DHCP-01 et 02</text>
    <text x="351" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Donne une adresse IP au téléphone)</text>

    <line x1="450" y1="97" x2="486" y2="97" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="486,92 496,97 486,102" fill="#065f46"/>

    <rect x="496" y="18" width="186" height="158" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="589" y="45" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">3. ACCÈS AUX SERVICES</text>
    <text x="589" y="76" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Pare-feu de sécurité (G06)</text>
    <text x="589" y="100" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Noms DNS campus.test (G04)</text>
    <text x="589" y="124" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Cours sur Moodle</text>
    <text x="589" y="146" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Internet uniquement pour invités</text>
  </svg>
</div>

<h2>1.2 Tableau simple des réseaux (VLAN) et adresses IP</h2>
<table>
  <thead>
    <tr>
      <th>Qui se connecte ?</th>
      <th>Numéro VLAN</th>
      <th>Plage d'adresses IP</th>
      <th>Nom du Wi-Fi utilisé</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Administration</td>
      <td>VLAN 10</td>
      <td><code>10.10.10.0/24</code></td>
      <td><code>UPL-Campus</code> (avec compte personnel)</td>
    </tr>
    <tr>
      <td>Enseignants</td>
      <td>VLAN 20</td>
      <td><code>10.10.20.0/24</code></td>
      <td><code>UPL-Campus</code> (avec compte personnel)</td>
    </tr>
    <tr>
      <td>Étudiants</td>
      <td>VLAN 30</td>
      <td><code>10.10.32.0/20</code></td>
      <td><code>UPL-Campus</code> (avec compte universitaire)</td>
    </tr>
    <tr>
      <td>Gestion des bornes</td>
      <td>VLAN 90</td>
      <td><code>10.10.58.0/24</code></td>
      <td>Câble réseau entre les bornes et les serveurs</td>
    </tr>
    <tr>
      <td>Visiteurs / Invités</td>
      <td>VLAN 100</td>
      <td><code>10.10.60.0/22</code></td>
      <td><code>UPL-Invites</code> (bloqué vers le campus, Internet seul)</td>
    </tr>
  </tbody>
</table>

<!-- ==================== 2. CAPTURE 1 : HEATMAP ==================== -->
<div class="figure-page">
  <h1>2. Où placer les 3 Bornes Wi-Fi ? (Étude de Couverture)</h1>
  <p>
    Pour qu'il y ait du réseau partout dans le bâtiment (60 mètres de long sur 35 mètres de large),
    nous avons placé 3 bornes Wi-Fi : <code>AP-01</code> près de l'amphithéâtre, <code>AP-02</code>
    au milieu pour les salles de TD, et <code>AP-03</code> vers l'administration et la bibliothèque.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_01}" alt="Carte de couverture Wi-Fi">
    <div class="figure-caption">Figure 1 — Force du signal Wi-Fi (RSSI) dans tout le bâtiment avec 3 bornes</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Toute la zone en vert montre que le signal est fort partout : <strong>99,91 %</strong> du bâtiment
      capte très bien (signal au-dessus de -67 dBm), même à travers les murs. Il n'y a aucune zone sans
      réseau, et les bornes se rejoignent au milieu pour permettre de marcher sans perdre la connexion.
    </p>
  </div>
</div>

<!-- ==================== 3. CAPTURE 2 : PLAN DE FRÉQUENCES ==================== -->
<div class="figure-page">
  <h1>3. Éviter les Interférences (Plan de Fréquences)</h1>
  <p>
    Si deux bornes voisines utilisent le même canal radio, leurs signaux se mélangent et le Wi-Fi
    devient lent. Nous avons donc choisi des canaux bien séparés pour chaque borne.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_02}" alt="Plan des canaux Wi-Fi">
    <div class="figure-caption">Figure 2 — Canaux séparés en 2,4 GHz (1, 6, 11) et en 5 GHz (36, 52, 100)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Chaque borne travaille sur sa propre « voie » sans gêner sa voisine : <strong>AP-01</strong> utilise
      les canaux 1 et 36, <strong>AP-02</strong> les canaux 6 et 52, et <strong>AP-03</strong> les canaux
      11 et 100. Grâce à cela, le débit reste rapide même quand beaucoup d'étudiants sont connectés en même temps.
    </p>
  </div>
</div>

<!-- ==================== 4. CAPTURE 3 : CONFIG OPENWRT / HOSTAPD ==================== -->
<div class="figure-page">
  <h1>4. Configuration des Bornes (OpenWrt et hostapd)</h1>
  <p>
    La capture ci-dessous montre la configuration réelle d'une borne. La première commande
    (<code>head -n 36 configs/hostapd/hostapd-ap01.conf</code>) affiche les réglages du Wi-Fi sécurisé
    <code>UPL-Campus</code>, et la deuxième (<code>grep -A3 Invites configs/openwrt/firewall</code>)
    affiche la règle qui bloque les visiteurs.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_03}" alt="Configuration hostapd et pare-feu">
    <div class="figure-caption">Figure 3 — Paramètres de sécurité sur AP-01 et blocage des visiteurs vers le campus</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      On voit que <code>ieee8021x=1</code> oblige chaque étudiant à s'identifier auprès du serveur RADIUS
      (<code>10.10.56.41</code> et secours <code>10.10.56.42</code>). En bas, la règle pare-feu
      <code>DROP</code> empêche tout visiteur du réseau <code>UPL-Invites</code> d'accéder aux serveurs
      internes du campus (<code>10.10.0.0/16</code>).
    </p>
  </div>
</div>

<!-- ==================== 5. CAPTURE 4 : AUTHENTIFICATION RADIUS ==================== -->
<div class="figure-page">
  <h1>5. Vérification des Comptes par le Serveur RADIUS</h1>
  <p>
    La commande exécutée ici (<code>python3 lab/scripts/run_radius_demo.py</code>) teste en direct
    la connexion d'un étudiant, d'un professeur, d'un mauvais mot de passe, puis simule une panne
    du premier serveur RADIUS.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_04}" alt="Tests authentification RADIUS">
    <div class="figure-caption">Figure 4 — Résultat en direct : accès accepté (VLAN 30 / 20), refusé et secours RADIUS-02</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      1) L'étudiante <code>etudiant.tracy@campus.test</code> est acceptée et envoyée dans le <strong>VLAN 30</strong>.<br>
      2) Le professeur est accepté et envoyé dans le <strong>VLAN 20</strong>.<br>
      3) Avec un mauvais mot de passe, le serveur renvoie immédiatement <strong>Access-Reject</strong> (refusé).<br>
      4) Quand <code>RADIUS-01</code> tombe en panne, <code>RADIUS-02</code> prend automatiquement le relais.
    </p>
  </div>
</div>

<!-- ==================== 6. CAPTURE 5 : MOBILITÉ 802.11k/v/r ==================== -->
<div class="figure-page">
  <h1>6. Marcher sur le Campus sans Coupure (802.11k/v/r)</h1>
  <p>
    Quand un étudiant marche de la borne <code>AP-01</code> vers <code>AP-02</code> puis <code>AP-03</code>,
    les fonctions <strong>802.11k</strong> (liste des bornes voisines), <strong>802.11v</strong> (conseil
    de changement) et <strong>802.11r</strong> (changement rapide) évitent de tout re-vérifier à zéro.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_05}" alt="Mesures de mobilité et roaming">
    <div class="figure-caption">Figure 5 — Mesures de signal, débit, latence et temps de changement de borne</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Sans ces options, changer de borne coupe la connexion pendant environ <strong>469 millisecondes</strong>
      (presque une demi-seconde, ce qui coupe un appel). Avec <strong>802.11k/v/r</strong>, le passage d'une
      borne à l'autre prend seulement <strong>21 à 22 millisecondes</strong> (95 % plus rapide), avec un
      débit moyen de <strong>676 Mbps</strong> : l'appel vidéo continue sans aucune coupure.
    </p>
  </div>
</div>

<!-- ==================== 7. CAPTURE 6 : TEST DE RÉCEPTION ==================== -->
<div class="figure-page">
  <h1>7. Vérification Finale et Test de Réception</h1>
  <p>
    La commande <code>python3 -m pytest -v tests/</code> lance automatiquement les 12 tests du projet
    pour vérifier que les configurations, les certificats, le serveur RADIUS et le test de réception
    fonctionnent tous correctement.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_06}" alt="Tests automatisés pytest">
    <div class="figure-caption">Figure 6 — Exécution de la suite complète : 12 tests réussis sur 12 (100 % validé)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Tous les tests affichent <strong>PASSED</strong> : les configurations sont valides, aucun mot de passe
      n'est exposé dans Git, l'étudiant authentifié reçoit bien le <strong>VLAN 30</strong> pour accéder à
      Moodle, et le visiteur sur <code>UPL-Invites</code> reste bloqué dans le <strong>VLAN 100</strong>.
      Le cahier des charges du Groupe 08 est entièrement respecté.
    </p>
  </div>
</div>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"Rapport PDF simplifié généré : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

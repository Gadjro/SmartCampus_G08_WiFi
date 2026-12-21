#!/usr/bin/env python3
"""
Génère le Rapport Technique Final PDF (21 pages, UTT LOKO — Style A Éditorial Moderne)
100 % centré sur le périmètre Groupe 08 (Wi-Fi, Couverture, Multi-SSID, Sécurité 802.1X,
Isolation VLAN 100, Mobilité 802.11k/v/r, OpenWrt LuCI & hostapd) — sans serveur RADIUS G07.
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
shot_06 = img_to_b64(SHOTS_DIR / "06_test_reception_pytest.png")
shot_07 = img_to_b64(SHOTS_DIR / "07_openwrt_luci_web.png")
shot_07b = img_to_b64(SHOTS_DIR / "07b_openwrt_luci_security.png")
shot_07c = img_to_b64(SHOTS_DIR / "07c_openwrt_luci_firewall.png")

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
    font-size: 10.3pt;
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

  .header-side img {{ height: 54px; width: auto; }}

  .header-text {{
    font-size: 8.5pt;
    line-height: 1.4;
    color: #065f46;
    font-weight: bold;
  }}

  .cover-main {{ margin-top: 22mm; margin-bottom: 16mm; }}

  .cover-kicker {{
    display: inline-block;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 5px 14px;
    border-radius: 4px;
    font-size: 9pt;
    font-weight: bold;
    text-transform: uppercase;
    margin-bottom: 18px;
  }}

  .cover-title {{
    font-size: 20.5pt;
    line-height: 1.3;
    color: #065f46;
    font-weight: bold;
    margin: 0 0 16px 0;
  }}

  .cover-desc {{
    font-size: 10.8pt;
    line-height: 1.65;
    color: #374151;
    margin: 0 0 24px 0;
  }}

  .cover-meta {{
    background: #ecfdf5;
    border-left: 4px solid #065f46;
    padding: 16px 20px;
    border-radius: 0 6px 6px 0;
  }}

  .cover-meta p {{ margin: 6px 0; font-size: 10.2pt; text-align: left; }}

  .cover-footer {{
    border-top: 1px solid #a7f3d0;
    padding-top: 12px;
    font-size: 9pt;
    color: #4b5563;
    display: flex;
    justify-content: space-between;
  }}

  h1 {{
    font-size: 15pt;
    color: #065f46;
    border-bottom: 2px solid #065f46;
    padding-bottom: 6px;
    margin-top: 0;
    margin-bottom: 14px;
    page-break-after: avoid;
  }}

  h2 {{
    font-size: 11.8pt;
    color: #065f46;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}

  p {{ margin: 0 0 11px 0; text-align: justify; }}

  ul {{ margin: 6px 0 12px 0; padding-left: 20px; }}
  li {{ margin-bottom: 6px; }}

  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0 16px 0;
    font-size: 9.2pt;
    page-break-inside: avoid;
  }}

  th {{
    background: #065f46;
    color: #ffffff;
    text-align: left;
    padding: 8px 10px;
    font-weight: bold;
  }}

  td {{
    padding: 7px 10px;
    border-bottom: 1px solid #a7f3d0;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{ background: #ecfdf5; }}

  .page-break {{ page-break-before: always; }}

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
    max-height: 124mm;
    width: auto;
    height: auto;
    display: block;
    margin: 0 auto;
  }}

  .figure-caption {{
    font-size: 8.8pt;
    color: #065f46;
    font-weight: bold;
    margin-top: 7px;
  }}

  .interp-box {{
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #065f46;
    border-radius: 0 6px 6px 0;
    padding: 13px 17px;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }}

  .interp-title {{
    font-size: 10pt;
    font-weight: bold;
    color: #065f46;
    margin-bottom: 6px;
  }}

  .interp-box p {{ margin: 0; font-size: 9.8pt; line-height: 1.65; }}

  .tag {{
    display: inline-block;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #065f46;
    padding: 1px 7px;
    border-radius: 3px;
    font-size: 8.2pt;
    font-weight: bold;
    vertical-align: middle;
  }}

  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.8pt;
    background: #ecfdf5;
    color: #065f46;
    padding: 1px 5px;
    border-radius: 3px;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 : PAGE DE GARDE ==================== -->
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
    <h1 class="cover-title" style="border:none;">Réseau Wi-Fi et Mobilité d'un Smart Campus<br>(WPA2/WPA3-Enterprise, 802.1X/RADIUS &amp; Itinérance 802.11k/v/r)</h1>
    <p class="cover-desc">
      Étude de couverture radio, dimensionnement et placement de 3 points d'accès, planification
      des fréquences, déploiement multi-SSID sous OpenWrt et hostapd, sécurisation 802.1X,
      isolation des visiteurs sur VLAN 100 et étude de l'itinérance sans coupure.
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

<!-- ==================== PAGE 2 : SOMMAIRE & FICHE PROJET ==================== -->
<h1>Sommaire et Fiche Synthétique du Projet</h1>
<table>
  <thead>
    <tr><th style="width:14%;">Section</th><th>Contenu principal</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Chapitre 1</strong></td><td>Contexte du Smart Campus UPL, mission du Groupe 08 et besoins sans fil</td></tr>
    <tr><td><strong>Chapitre 2</strong></td><td>Architecture fonctionnelle en 3 blocs et périmètre exact du Groupe 08</td></tr>
    <tr><td><strong>Chapitre 3</strong></td><td>Plan d'adressage IPv4, segmentation VLAN et attribution dynamique</td></tr>
    <tr><td><strong>Chapitre 4</strong></td><td>Étude comparative des technologies (OpenWrt, hostapd, Wi-Fi 6, WPA2/WPA3)</td></tr>
    <tr><td><strong>Chapitre 5</strong></td><td>Étude de couverture radio et placement des 3 points d'accès (avec Figure 1)</td></tr>
    <tr><td><strong>Chapitre 6</strong></td><td>Planification des fréquences 2,4 GHz et 5 GHz (avec Figure 2)</td></tr>
    <tr><td><strong>Chapitre 7</strong></td><td>Configuration des 3 bornes OpenWrt / hostapd et interface LuCI (Figures 3, 4, 5)</td></tr>
    <tr><td><strong>Chapitre 8</strong></td><td>Sécurité 802.1X et isolation stricte des visiteurs sur VLAN 100 (Figure 6)</td></tr>
    <tr><td><strong>Chapitre 9</strong></td><td>Mécanismes de mobilité 802.11k / 802.11v / 802.11r et mesures de performance</td></tr>
    <tr><td><strong>Chapitre 10</strong></td><td>Intégration collective au Smart Campus et continuité de service</td></tr>
    <tr><td><strong>Chapitre 11</strong></td><td>Validation automatisée et Test de réception (avec Figure 7)</td></tr>
    <tr><td><strong>Chapitre 12</strong></td><td>Tableau de suivi (Réel / Simulé / Prévu), risques et limites du prototype</td></tr>
    <tr><td><strong>Chapitre 13</strong></td><td>Conclusion générale et perspectives d'évolution</td></tr>
  </tbody>
</table>

<div class="interp-box">
  <div class="interp-title">Périmètre strict du Groupe 08</div>
  <p>
    Conformément au cahier des charges, le <strong>Groupe 08</strong> est responsable de la couche
    d'accès sans fil (couverture radio, bornes OpenWrt/hostapd, multi-SSID, sécurité Wi-Fi,
    isolation des visiteurs et itinérance 802.11k/v/r). La gestion des serveurs RADIUS et de la
    PKI relève du <strong>Groupe 07</strong>, sollicité uniquement comme dépendance externe pour
    l'authentification 802.1X et les tests en environnement isolé.
  </p>
</div>

<!-- ==================== PAGE 3 : CHAPITRE 1 ==================== -->
<div class="page-break"></div>
<h1>1. Contexte du Smart Campus et Besoins Sans Fil</h1>
<p>
  La modernisation des établissements d'enseignement supérieur repose sur une connectivité sans fil
  omniprésente, fiable et sécurisée. Dans le cadre du projet intégrateur <strong>Smart Campus UPL</strong>,
  les étudiants, les enseignants, le personnel administratif et les visiteurs doivent pouvoir accéder
  aux ressources numériques depuis n'importe quel espace du campus sans interruption de service.
</p>

<h2>1.1 Problématique technique</h2>
<p>
  Un réseau Wi-Fi universitaire doit répondre simultanément à quatre défis majeurs :
</p>
<ul>
  <li><strong>Couverture homogène :</strong> éliminer les zones blanches malgré la présence de murs en béton et de salles à forte densité (amphithéâtre, salles de travaux dirigés, laboratoire).</li>
  <li><strong>Contrôle d'accès individuel :</strong> éviter le mot de passe unique partagé (WPA2-PSK) et authentifier chaque utilisateur avec son identité universitaire via 802.1X.</li>
  <li><strong>Segmentation et étanchéité :</strong> séparer les profils internes (Administration, Enseignants, Étudiants) des visiteurs externes afin de protéger les serveurs du campus.</li>
  <li><strong>Mobilité continue :</strong> permettre à un utilisateur en déplacement entre deux zones de changer de borne sans coupure perceptible des appels voix/vidéo ou des sessions pédagogiques.</li>
</ul>

<h2>1.2 Objectifs du Groupe 08 selon le cahier des charges</h2>
<table>
  <thead>
    <tr><th>Exigence du cahier des charges</th><th>Réponse technique apportée par le Groupe 08</th></tr>
  </thead>
  <tbody>
    <tr><td>Étude de couverture &amp; 3 points d'accès</td><td>Modélisation d'un bâtiment de 60 m × 35 m et placement optimisé de <code>AP-01</code>, <code>AP-02</code> et <code>AP-03</code>.</td></tr>
    <tr><td>Plan de fréquences</td><td>Réutilisation sans chevauchement sur 2,4 GHz (canaux 1, 6, 11) et 5 GHz (canaux 36, 52 DFS, 100 DFS).</td></tr>
    <tr><td>Multi-SSID &amp; Sécurité</td><td>Diffusion simultanée de <code>UPL-Campus</code> (802.1X / WPA2-Enterprise avec PMF) et <code>UPL-Invites</code>.</td></tr>
    <tr><td>Isolation des visiteurs</td><td>Assignation statique au <code>VLAN 100</code>, isolation client (<code>ap_isolate=1</code>) et règle pare-feu <code>DROP</code> vers <code>10.10.0.0/16</code>.</td></tr>
    <tr><td>Mobilité 802.11k / v / r</td><td>Activation des rapports de voisinage (11k), transition BSS (11v) et Fast BSS Transition (11r).</td></tr>
  </tbody>
</table>

<!-- ==================== PAGE 4 : CHAPITRE 2 ==================== -->
<div class="page-break"></div>
<h1>2. Architecture Fonctionnelle et Dépendances</h1>
<p>
  Le réseau sans fil du Groupe 08 s'intègre au cœur de l'infrastructure du Smart Campus. Les
  points d'accès ne fonctionnent pas en vase clos : ils jouent le rôle de point d'entrée radio et
  relaisent les demandes d'authentification, d'adressage et de routage vers les services centraux
  opérés par les groupes partenaires.
</p>

<h2>2.1 Schéma d'architecture en trois blocs</h2>
<div style="margin: 18px 0; text-align:center;">
  <svg width="100%" height="195" viewBox="0 0 690 195" xmlns="http://www.w3.org/2000/svg">
    <rect x="8" y="16" width="198" height="160" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="107" y="44" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">1. ACCÈS WI-FI (G08)</text>
    <text x="107" y="72" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">3 Bornes OpenWrt / hostapd</text>
    <text x="107" y="94" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">SSID : UPL-Campus (802.1X)</text>
    <text x="107" y="116" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">SSID : UPL-Invites (VLAN 100)</text>
    <text x="107" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9" font-weight="bold" fill="#065f46">Itinérance 802.11k / v / r</text>

    <line x1="206" y1="96" x2="242" y2="96" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="242,91 252,96 242,101" fill="#065f46"/>

    <rect x="252" y="16" width="198" height="160" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="351" y="44" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">2. DÉPENDANCES (G07/G03/G01)</text>
    <text x="351" y="74" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G07 : RADIUS-01 / 02 (10.10.56.41)</text>
    <text x="351" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Validation identité + numéro VLAN)</text>
    <text x="351" y="122" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G03 : DHCP-01 / 02 (Attribution IP)</text>
    <text x="351" y="144" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">G01 : Commutation &amp; Routage VLAN</text>

    <line x1="450" y1="96" x2="486" y2="96" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="486,91 496,96 486,101" fill="#065f46"/>

    <rect x="496" y="16" width="186" height="160" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="589" y="44" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">3. SÉCURITÉ &amp; SERVICES</text>
    <text x="589" y="74" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G06 : Pare-feu &amp; Filtrage flux</text>
    <text x="589" y="98" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G04 : Résolution DNS campus.test</text>
    <text x="589" y="122" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G09 : Plateforme Moodle LMS-01</text>
    <text x="589" y="144" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Internet filtré pour les invités</text>
  </svg>
</div>

<h2>2.2 Rôle exact des interfaces du Groupe 08</h2>
<ul>
  <li><strong>Vers les terminaux clients (Sans fil) :</strong> diffusion des trames Beacon, gestion des associations, chiffrement CCMP et échange EAPoL (802.1X).</li>
  <li><strong>Vers le réseau filaire (Lien Trunk 802.1Q) :</strong> étiquetage du trafic selon le VLAN autorisé (VLAN 10, 20, 30 pour <code>UPL-Campus</code> ; VLAN 100 pour <code>UPL-Invites</code> ; VLAN 90 pour la gestion des bornes).</li>
  <li><strong>Vers le Groupe 07 (RADIUS) :</strong> envoi des requêtes <code>Access-Request</code> vers <code>10.10.56.41</code> (primaire) et <code>10.10.56.42</code> (secours).</li>
</ul>

<!-- ==================== PAGE 5 : CHAPITRE 3 ==================== -->
<div class="page-break"></div>
<h1>3. Plan d'Adressage et Segmentation VLAN</h1>
<p>
  Afin d'assurer une interopérabilité totale avec les autres groupes du Smart Campus UPL,
  la configuration réseau de nos points d'accès respecte strictement le référentiel commun
  d'adressage IPv4 et de VLANs.
</p>

<h2>3.1 Tableau des VLANs configurés sur les points d'accès</h2>
<table>
  <thead>
    <tr>
      <th>VLAN</th>
      <th>Affectation</th>
      <th>Sous-réseau IPv4</th>
      <th>Mode d'utilisation côté Wi-Fi (G08)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>10</strong></td><td>Administration</td><td><code>10.10.10.0/24</code></td><td>Dynamique via <code>UPL-Campus</code> (attribut RADIUS)</td></tr>
    <tr><td><strong>20</strong></td><td>Enseignants</td><td><code>10.10.20.0/24</code></td><td>Dynamique via <code>UPL-Campus</code> (attribut RADIUS)</td></tr>
    <tr><td><strong>30</strong></td><td>Étudiants</td><td><code>10.10.32.0/20</code></td><td>Dynamique via <code>UPL-Campus</code> (attribut RADIUS)</td></tr>
    <tr><td><strong>60</strong></td><td>IoT / Capteurs</td><td><code>10.10.54.0/23</code></td><td>Transport trunk disponible sur <code>br-lan.60</code></td></tr>
    <tr><td><strong>90</strong></td><td>Management AP</td><td><code>10.10.58.0/24</code></td><td>Gestion filaire des bornes (<code>10.10.58.11–13</code>), non diffusé en Wi-Fi</td></tr>
    <tr><td><strong>100</strong></td><td>Invités / Visiteurs</td><td><code>10.10.60.0/22</code></td><td>Statique sur le SSID <code>UPL-Invites</code> (isolé vers Internet)</td></tr>
  </tbody>
</table>

<h2>3.2 Principe d'attribution dynamique de VLAN (802.1X)</h2>
<p>
  Sur un campus, multiplier le nombre de SSID dégrade les performances radio à cause de la
  multiplication des trames de balise (Beacons). Nous avons donc retenu le mécanisme
  <strong>Dynamic VLAN Assignment</strong> (<code>dynamic_vlan=1</code> dans <code>hostapd</code>) :
</p>
<ul>
  <li>Un seul SSID sécurisé (<code>UPL-Campus</code>) accueille l'ensemble du personnel et des étudiants.</li>
  <li>Lors de l'authentification 802.1X, la borne lit les attributs standard renvoyés dans l'autorisation (<code>Tunnel-Type=VLAN</code>, <code>Tunnel-Medium-Type=IEEE-802</code>, <code>Tunnel-Private-Group-Id</code>).</li>
  <li>La borne associe automatiquement la station au pont virtuel correspondant (<code>wlan0.10</code>, <code>wlan0.20</code> ou <code>wlan0.30</code>) sans aucune action manuelle de l'utilisateur.</li>
</ul>

<!-- ==================== PAGE 6 : CHAPITRE 4 ==================== -->
<div class="page-break"></div>
<h1>4. Étude Comparative des Technologies Retenues</h1>
<p>
  Le cahier des charges préconise l'utilisation de technologies ouvertes et éprouvées :
  <strong>OpenWrt</strong>, <strong>hostapd</strong> et les normes <strong>Wi-Fi 6 / 7</strong>
  selon le matériel disponible. Ce chapitre justifie les choix techniques retenus pour le projet.
</p>

<h2>4.1 Choix du système des bornes : OpenWrt + hostapd</h2>
<table>
  <thead>
    <tr><th>Critère</th><th>OpenWrt + hostapd (Retenu)</th><th>Firmware propriétaire</th></tr>
  </thead>
  <tbody>
    <tr><td>Contrôle des paramètres 802.11</td><td>Accès complet à UCI et <code>hostapd.conf</code> (802.11k/v/r, PMF, VLAN dynamique)</td><td>Options souvent limitées ou verrouillées</td></tr>
    <tr><td>Reproductibilité &amp; Git</td><td>Configuration textuelle versionnable (<code>/etc/config/wireless</code>, <code>network</code>, <code>firewall</code>)</td><td>Sauvegarde binaire opaque</td></tr>
    <tr><td>Administration graphique</td><td>Interface Web <strong>LuCI</strong> complète et légère</td><td>Interface constructeur propriétaire</td></tr>
    <tr><td>Coût &amp; Licence</td><td>100 % Open Source (GPL), adaptable sur routeurs et VM x86_64</td><td>Licence matérielle souvent requise</td></tr>
  </tbody>
</table>

<h2>4.2 Choix du protocole de sécurité : WPA2-Enterprise &amp; transition WPA3</h2>
<p>
  Le cahier des charges demande la mise en œuvre de <strong>WPA2/WPA3-Enterprise selon les équipements</strong>.
  Afin de garantir la compatibilité avec tous les terminaux étudiants (smartphones Android/iOS et PC
  portables de générations variées), les configurations <code>hostapd</code> ont été validées en mode
  <strong>WPA2-Enterprise avec PMF optionnel</strong> (<code>wpa=2</code>, <code>WPA-EAP</code>,
  <code>WPA-EAP-SHA256</code>, <code>FT-EAP</code>, <code>ieee80211w=1</code>).
</p>
<div class="interp-box">
  <div class="interp-title">Précision technique sur WPA3-Enterprise</div>
  <p>
    Le mode WPA3-Enterprise pur impose <code>ieee80211w=2</code> (PMF obligatoire) et des suites
    cryptographiques GCMP-256 non supportées par les adaptateurs Wi-Fi d'entrée de gamme. Le
    paramétrage retenu assure un chiffrement CCMP fort par session et l'itinérance rapide
    <code>FT-EAP</code> tout en préservant l'interopérabilité campus.
  </p>
</div>

<!-- ==================== PAGE 7 : CHAPITRE 5 (THÉORIE COUVERTURE) ==================== -->
<div class="page-break"></div>
<h1>5. Étude de Couverture Radio et Placement des Points d'Accès</h1>
<p>
  Avant tout déploiement matériel, une modélisation radio permet d'estimer le nombre minimal de
  points d'accès nécessaires, d'éviter les zones mortes et de dimensionner le recouvrement
  indispensable à l'itinérance.
</p>

<h2>5.1 Hypothèses du modèle de simulation</h2>
<table>
  <thead>
    <tr><th>Paramètre de simulation</th><th>Valeur retenue</th><th>Justification</th></tr>
  </thead>
  <tbody>
    <tr><td>Dimensions du bâtiment modélisé</td><td>60 m × 35 m (2 100 m²)</td><td>Bâtiment type UPL : Amphi/Hall, Salles TD/Labo, Admin/Biblio</td></tr>
    <tr><td>Nombre et modèle de bornes</td><td>3 bornes Wi-Fi 6 (<code>AP-01</code>, <code>AP-02</code>, <code>AP-03</code>)</td><td>1 borne par zone fonctionnelle majeure (espacement ~20 m)</td></tr>
    <tr><td>Puissance &amp; Gain d'antenne</td><td>20 dBm PIRE + 4 dBi (bande 5 GHz)</td><td>Puissance standard conforme en intérieur</td></tr>
    <tr><td>Atténuation des obstacles</td><td>Béton : 8 dB · Cloisons légères : 4 dB</td><td>Pertes réalistes à 5 GHz (modèle log-distance intra-bâtiment)</td></tr>
    <tr><td>Seuil cible de qualité</td><td>RSSI &ge; -67 dBm · SNR &ge; 25 dB</td><td>Recommandation pour appels voix/vidéo et visioconférence</td></tr>
  </tbody>
</table>

<h2>5.2 Coordonnées d'implantation des 3 bornes</h2>
<ul>
  <li><strong>AP-01 (Hall &amp; Amphithéâtre) :</strong> positionné à <code>(x = 11,0 m ; y = 17,5 m)</code> — couvre la zone d'accueil des visiteurs et l'amphithéâtre à forte densité.</li>
  <li><strong>AP-02 (Salles TD &amp; Laboratoire R&amp;T) :</strong> positionné à <code>(x = 31,0 m ; y = 18,0 m)</code> — couvre la zone centrale d'enseignement et assure le relais de mobilité.</li>
  <li><strong>AP-03 (Administration &amp; Bibliothèque) :</strong> positionné à <code>(x = 49,5 m ; y = 17,5 m)</code> — couvre les bureaux administratifs et l'espace d'étude calme.</li>
</ul>

<!-- ==================== PAGE 8 : FIGURE 1 (COUVERTURE) ==================== -->
<div class="page-break"></div>
<h1>5.3 Résultat de la Simulation de Couverture <span class="tag">SIMULATION</span></h1>
<p>
  La figure ci-dessous présente le plan de couverture généré par le script de modélisation
  Python (<code>rf_coverage_study.py</code>) pour les trois zones du bâtiment campus.
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_01}" alt="Plan de couverture simulé des 3 bornes">
  <div class="figure-caption">Figure 1 — Plan de couverture radio simulé des 3 bornes Wi-Fi (bâtiment 60 m × 35 m)</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée et Interprétation (Données simulées)</div>
  <p>
    Dans cette simulation, les cercles concentriques représentent la portée utile autour de
    chaque point d'accès. Le calcul sur l'ensemble de la grille (résolution 25 cm) montre que
    <strong>99,91 %</strong> de la surface obtient un signal estimé supérieur ou égal à
    <strong>-67 dBm</strong> (et 100 % au-dessus de -70 dBm), avec un SNR moyen simulé de
    <strong>42,13 dB</strong>. Les zones de recouvrement à x = 20 m et x = 40 m permettent aux
    terminaux de préparer leur changement de borne avant que le signal ne chute. Ces valeurs
    sont issues d'une simulation logicielle et devront être vérifiées par des mesures sur site.
  </p>
</div>

<!-- ==================== PAGE 9 : CHAPITRE 6 (FRÉQUENCES) ==================== -->
<div class="page-break"></div>
<h1>6. Planification des Fréquences (2,4 GHz et 5 GHz)</h1>
<p>
  Lorsque plusieurs points d'accès couvrent des zones adjacentes, une mauvaise affectation des
  canaux provoque des interférences co-canal (deux bornes qui émettent en même temps sur la même
  fréquence) et dégrade fortement le débit utile. Un plan de réutilisation strict est donc indispensable.
</p>

<h2>6.1 Répartition des canaux par borne et par bande</h2>
<table>
  <thead>
    <tr>
      <th>Point d'Accès</th>
      <th>Bande 2,4 GHz (Largeur 20 MHz)</th>
      <th>Bande 5 GHz (Largeur 80 MHz)</th>
      <th>Statut réglementaire 5 GHz</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>AP-01</strong> (Hall / Amphi)</td><td>Canal <strong>1</strong> (2412 MHz)</td><td>Canal <strong>36</strong> (5180 MHz)</td><td>UNII-1 (sans DFS)</td></tr>
    <tr><td><strong>AP-02</strong> (Salles TD / Labo)</td><td>Canal <strong>6</strong> (2437 MHz)</td><td>Canal <strong>52</strong> (5260 MHz)</td><td>UNII-2A (soumis à DFS)</td></tr>
    <tr><td><strong>AP-03</strong> (Admin / Biblio)</td><td>Canal <strong>11</strong> (2462 MHz)</td><td>Canal <strong>100</strong> (5500 MHz)</td><td>UNII-2C (soumis à DFS)</td></tr>
  </tbody>
</table>

<h2>6.2 Contraintes DFS et perspectives 6 GHz</h2>
<ul>
  <li><strong>En 2,4 GHz :</strong> seuls les canaux <strong>1, 6 et 11</strong> (largeur 20 MHz) sont totalement orthogonaux. Ils sont affectés en priorité aux clients anciens et aux objets connectés.</li>
  <li><strong>En 5 GHz :</strong> la largeur 80 MHz (<code>HE80</code>) offre des débits élevés pour les cours en ligne. Les canaux 52 et 100 étant des canaux <strong>DFS</strong> (<em>Dynamic Frequency Selection</em>), les bornes surveillent les éventuels radars météo/aéronautiques conformément à la réglementation locale.</li>
  <li><strong>Bande 6 GHz (Wi-Fi 6E / 7) :</strong> non déployée sur nos bornes de test actuelles (limitées à 2,4/5 GHz) ; elle est retenue comme extension future pour les amphithéâtres.</li>
</ul>

<!-- ==================== PAGE 10 : FIGURE 2 (PLAN FRÉQUENCES) ==================== -->
<div class="page-break"></div>
<h1>6.3 Visualisation du Plan de Fréquences</h1>
<p>
  Le schéma suivant synthétise l'allocation des canaux sur les deux bandes réellement
  configurées dans nos fichiers OpenWrt et <code>hostapd</code>.
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_02}" alt="Plan de fréquences 2.4 GHz et 5 GHz">
  <div class="figure-caption">Figure 2 — Allocation des canaux non-chevauchants en 2,4 GHz (20 MHz) et 5 GHz (80 MHz)</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée et Interprétation</div>
  <p>
    Chaque point d'accès dispose d'un canal distinct de ses voisins sur les deux bandes :
    <code>1 / 6 / 11</code> en 2,4 GHz et <code>36 / 52 (DFS) / 100 (DFS)</code> en 5 GHz.
    Cette séparation est conçue pour <strong>limiter les interférences co-canal et adjacentes</strong>
    au sein de l'infrastructure du campus, tout en sachant que des réseaux Wi-Fi externes
    environnants peuvent toujours exister dans le voisinage radio.
  </p>
</div>

<!-- ==================== PAGE 11 : CHAPITRE 7 (CONFIG AP & MULTI-SSID) ==================== -->
<div class="page-break"></div>
<h1>7. Configuration des Points d'Accès (OpenWrt &amp; hostapd)</h1>
<p>
  Chaque point d'accès diffuse deux réseaux sans fil (Multi-SSID) sur la même infrastructure
  matérielle, grâce à la création d'interfaces virtuelles distinctes (<code>wlan0</code> pour
  <code>UPL-Campus</code> et <code>wlan0_1</code> pour <code>UPL-Invites</code>).
</p>

<h2>7.1 Paramètres de sécurité et de mobilité configurés dans hostapd</h2>
<table>
  <thead>
    <tr><th>Paramètre</th><th>Valeur configurée</th><th>Rôle technique exact</th></tr>
  </thead>
  <tbody>
    <tr><td><code>ssid</code></td><td><code>UPL-Campus</code> / <code>UPL-Invites</code></td><td>Noms des deux réseaux Wi-Fi diffusés par chaque borne</td></tr>
    <tr><td><code>wpa</code> &amp; <code>wpa_key_mgmt</code></td><td><code>2</code> · <code>WPA-EAP WPA-EAP-SHA256 FT-EAP</code></td><td>WPA2-Enterprise 802.1X avec prise en charge Fast Transition</td></tr>
    <tr><td><code>ieee80211w</code></td><td><code>1</code> (PMF optionnel)</td><td>Protection des trames de gestion contre l'usurpation</td></tr>
    <tr><td><code>ieee8021x</code> &amp; <code>dynamic_vlan</code></td><td><code>1</code> &amp; <code>1</code></td><td>Contrôle d'accès 802.1X et placement automatique dans les VLANs 10/20/30</td></tr>
    <tr><td><code>auth_server_addr</code></td><td><code>10.10.56.41</code> / <code>10.10.56.42</code></td><td>Pointage vers les serveurs RADIUS du Groupe 07 (primaire et secours)</td></tr>
    <tr><td><code>rrm_neighbor_report</code> / <code>bss_transition</code> / <code>mobility_domain</code></td><td><code>1</code> / <code>1</code> / <code>a1b2</code></td><td>Activation coordonnée de 802.11k, 802.11v et 802.11r sur les 3 AP</td></tr>
    <tr><td><code>ap_isolate</code> &amp; <code>bridge</code></td><td><code>1</code> &amp; <code>br-vlan100</code></td><td>Isolation entre clients visiteurs et pontage sur le VLAN 100</td></tr>
  </tbody>
</table>

<!-- ==================== PAGE 12 : FIGURE 3 (OPENWRT UCI + HOSTAPD) ==================== -->
<div class="page-break"></div>
<h1>7.2 Validation de la Configuration Système OpenWrt &amp; hostapd <span class="tag">RÉEL</span></h1>
<p>
  La capture ci-dessous provient directement de la machine virtuelle <strong>OpenWrt 23.05.5</strong>
  et de la vérification des fichiers <code>hostapd</code> (dont la syntaxe a également été validée
  sans erreur par le binaire réel <code>hostapd v2.10</code>).
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_03}" alt="Configuration OpenWrt UCI et hostapd">
  <div class="figure-caption">Figure 3 — Vérification UCI dans OpenWrt 23.05.5 et paramètres hostapd de la borne AP-01</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée de la capture</div>
  <p>
    La première partie affiche les commandes <code>uci show firewall.invites</code> et
    <code>uci show firewall.block_invites</code> exécutées dans OpenWrt 23.05.5 : la zone
    <code>invites</code> est liée à <code>vlan100</code> et la règle
    <code>Block-Invites-To-Internal-Campus</code> applique l'action <code>DROP</code> vers tout
    le sous-réseau interne <code>10.10.0.0/16</code>. La seconde partie extrait les directives
    clés de <code>hostapd-ap01.conf</code> : <code>UPL-Campus</code> avec <code>ieee8021x=1</code>
    et <code>UPL-Invites</code> avec <code>ap_isolate=1</code> et <code>bridge=br-vlan100</code>.
    Aucun secret partagé n'est exposé dans la capture.
  </p>
</div>

<!-- ==================== PAGE 13 : FIGURE 4 (LUCI WIRELESS OVERVIEW) ==================== -->
<div class="page-break"></div>
<h1>7.3 Interface Graphique OpenWrt LuCI : Vue Multi-SSID <span class="tag">RÉEL</span></h1>
<p>
  L'administration des points d'accès OpenWrt peut être réalisée aussi bien en ligne de commande
  (UCI) que graphiquement via l'interface Web officielle <strong>LuCI</strong>. Nous avons
  installé les paquets <code>kmod-mac80211-hwsim</code> et <code>wpad-openssl</code> dans la VM
  OpenWrt 23.05.5 afin de configurer et visualiser les deux réseaux Wi-Fi dans LuCI.
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_07}" alt="OpenWrt LuCI Wireless Overview">
  <div class="figure-caption">Figure 4 — OpenWrt LuCI (Network → Wireless) : Vue d'ensemble des SSID UPL-Campus et UPL-Invites</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée de la capture</div>
  <p>
    Sur la radio <code>radio0</code> (bande 5 GHz), deux interfaces Point d'Accès (<code>Mode: Master</code>)
    sont configurées : <strong>UPL-Campus</strong> et <strong>UPL-Invites</strong>. Cette vue
    graphique permet aux administrateurs du Groupe 08 d'activer/désactiver chaque SSID, de vérifier
    le mode d'émission et de suivre les stations associées en temps réel.
  </p>
</div>

<!-- ==================== PAGE 14 : FIGURE 5 (LUCI UPL-CAMPUS) ==================== -->
<div class="page-break"></div>
<h1>7.4 Interface Graphique OpenWrt LuCI : Paramétrage UPL-Campus <span class="tag">RÉEL</span></h1>
<p>
  L'édition graphique de l'interface <code>UPL-Campus</code> dans LuCI permet de contrôler la
  bande de fréquences, le canal radio, le nom du réseau (ESSID), le rattachement VLAN ainsi que
  l'accès aux onglets dédiés à la sécurité sans fil (<code>Wireless Security</code>) et à
  l'itinérance (<code>WLAN roaming</code>).
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_07b}" alt="OpenWrt LuCI UPL-Campus Configuration">
  <div class="figure-caption">Figure 5 — OpenWrt LuCI : Paramètres radio et réseau de l'interface UPL-Campus</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée de la capture</div>
  <p>
    La fenêtre d'édition confirme que <code>UPL-Campus</code> fonctionne sur la bande <strong>5 GHz</strong>,
    canal <strong>36 (5180 MHz)</strong>, avec le mode <strong>Access Point</strong> et le
    rattachement au réseau <strong>vlan30</strong>. Les onglets <em>Wireless Security</em> et
    <em>WLAN roaming</em> regroupent le chiffrement WPA2-Enterprise 802.1X et les options
    d'itinérance rapide 802.11k/v/r.
  </p>
</div>

<!-- ==================== PAGE 15 : CHAPITRE 8 (ISOLATION VISITEURS) ==================== -->
<div class="page-break"></div>
<h1>8. Sécurité Wi-Fi et Isolation des Visiteurs (VLAN 100)</h1>
<p>
  L'accueil de visiteurs externes (conférenciers, parents, partenaires) sur un réseau ouvert ou
  semi-ouvert représente un risque majeur s'ils peuvent atteindre les serveurs pédagogiques,
  l'annuaire ou les équipements d'administration. Le Groupe 08 applique une défense en trois couches.
</p>

<h2>8.1 Les trois barrières d'isolation sur UPL-Invites</h2>
<table>
  <thead>
    <tr><th>Couche</th><th>Mécanisme activé</th><th>Effet sur le trafic visiteur</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Couche 2 (Wi-Fi)</strong></td><td><code>ap_isolate=1</code> dans <code>hostapd</code> / OpenWrt</td><td>Empêche deux visiteurs connectés sur la même borne de communiquer entre eux (bloque les attaques latérales).</td></tr>
    <tr><td><strong>Couche 2 (VLAN)</strong></td><td>Pontage forcé sur <code>br-vlan100</code> (VLAN 100)</td><td>Place les visiteurs dans le sous-réseau dédié <code>10.10.60.0/22</code>, séparé des VLAN 10, 20, 30 et 70.</td></tr>
    <tr><td><strong>Couche 3 (Pare-feu)</strong></td><td>Règle <code>Block-Invites-To-Internal-Campus</code> (<code>DROP</code>)</td><td>Rejette silencieusement tout paquet du VLAN 100 vers <code>10.10.0.0/16</code>, tout en autorisant DHCP (67-68), DNS (53) et Internet (WAN).</td></tr>
  </tbody>
</table>

<h2>8.2 Protection des secrets dans les fichiers de configuration</h2>
<p>
  Conformément aux consignes d'organisation du binôme, aucun mot de passe, clé privée ou secret
  partagé RADIUS n'est enregistré dans le dépôt Git : les fichiers versionnés utilisent des
  substitutions depuis un fichier local <code>.env</code> ignoré par <code>.gitignore</code>.
</p>

<!-- ==================== PAGE 16 : FIGURE 6 (LUCI FIREWALL) ==================== -->
<div class="page-break"></div>
<h1>8.3 Vérification Graphique du Pare-feu OpenWrt (VLAN 100) <span class="tag">RÉEL</span></h1>
<p>
  La règle d'isolation des visiteurs a été enregistrée dans le pare-feu d'OpenWrt et vérifiée
  dans l'onglet graphique <code>Network → Firewall → Traffic Rules</code>.
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_07c}" alt="OpenWrt LuCI Firewall Traffic Rules">
  <div class="figure-caption">Figure 6 — OpenWrt LuCI : Règle de blocage Block-Invites-To-Internal-Campus (Drop forward)</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée de la capture</div>
  <p>
    La dernière ligne du tableau montre la règle active <strong>Block-Invites-To-Internal-Campus</strong> :
    pour tout trafic IPv4/IPv6 provenant de la zone <code>invites</code> (VLAN 100) à destination
    de la plage interne <code>10.10.0.0/16</code>, le pare-feu applique <strong>Drop forward</strong>.
    Les visiteurs peuvent ainsi naviguer sur Internet via le WAN sans jamais pouvoir sonder ou
    joindre les serveurs internes du Smart Campus.
  </p>
</div>

<!-- ==================== PAGE 17 : CHAPITRE 9 (MOBILITÉ 802.11k/v/r) ==================== -->
<div class="page-break"></div>
<h1>9. Étude des Mécanismes 802.11k, 802.11v et 802.11r <span class="tag">SIMULATION</span></h1>
<p>
  Lorsqu'un étudiant se déplace d'une salle à une autre, son terminal doit passer d'un point
  d'accès à un autre (<em>roaming</em> ou itinérance). Sans optimisation, le terminal scanne tous
  les canaux puis refait une authentification 802.1X complète, provoquant une coupure sensible.
</p>

<h2>9.1 Rôle complémentaire des trois amendements IEEE 802.11</h2>
<table>
  <thead>
    <tr><th>Standard</th><th>Nom technique</th><th>Fonctionnement concret sur le campus</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>802.11k</strong></td><td>Radio Resource Measurement</td><td>La borne actuelle envoie au téléphone la liste des bornes voisines (<code>rrm_neighbor_report=1</code>) pour éviter un balayage aveugle.</td></tr>
    <tr><td><strong>802.11v</strong></td><td>BSS Transition Management</td><td>La borne suggère au terminal de basculer vers un AP voisin mieux capté lorsque le RSSI diminue (<code>bss_transition=1</code>).</td></tr>
    <tr><td><strong>802.11r</strong></td><td>Fast BSS Transition (FT)</td><td>Les bornes partageant le domaine <code>mobility_domain=a1b2</code> conservent les clés de session, évitant de refaire tout l'échange 802.1X.</td></tr>
  </tbody>
</table>

<h2>9.2 Résultats de simulation le long d'un trajet AP-01 → AP-02 → AP-03</h2>
<table>
  <thead>
    <tr><th>Indicateur (Simulation Python, trajet 52 m à 1,2 m/s)</th><th>Sans 802.11k/v/r</th><th>Avec 802.11k/v/r</th><th>Statut</th></tr>
  </thead>
  <tbody>
    <tr><td>RSSI moyen / minimum sur le trajet</td><td>-38,8 dBm / -54,7 dBm</td><td>-38,8 dBm / -54,7 dBm</td><td>Simulé (à mesurer sur site)</td></tr>
    <tr><td>SNR moyen / Débit TCP utile estimé</td><td>56,2 dB / ~600 Mbps</td><td>56,2 dB / 676,1 Mbps</td><td>Simulé (à vérifier via <code>iperf3</code>)</td></tr>
    <tr><td>Durée estimée de transition (handoff)</td><td>~469 ms (ré-auth 802.1X complète)</td><td><strong>21,2 à 22,4 ms</strong></td><td>Simulé (traces BSSID à capturer sur site)</td></tr>
  </tbody>
</table>

<!-- ==================== PAGE 18 : CHAPITRE 10 (INTÉGRATION CAMPUS) ==================== -->
<div class="page-break"></div>
<h1>10. Intégration au Smart Campus et Continuité de Service</h1>
<p>
  Le réseau Wi-Fi du Groupe 08 constitue le point d'accès de la démonstration collective du
  Smart Campus UPL, en interaction directe avec les groupes <strong>G01, G03, G06 et G07</strong>.
</p>

<h2>10.1 Chaîne d'intégration lors de la démonstration collective</h2>
<ul>
  <li><strong>Étape 1 (G05) :</strong> l'étudiant possède son identité numérique dans l'annuaire universitaire.</li>
  <li><strong>Étape 2 (G07 &amp; G08) :</strong> le terminal s'associe au SSID <code>UPL-Campus</code> (G08) et son identité est validée par RADIUS (G07).</li>
  <li><strong>Étape 3 (G01 &amp; G03) :</strong> la borne place le terminal dans le VLAN 30 et le serveur DHCP (G03) lui attribue une adresse IP dans <code>10.10.32.0/20</code>.</li>
  <li><strong>Étapes 4 à 8 (G04, G09, G10, G11, G06) :</strong> l'étudiant résout <code>moodle.campus.test</code>, consulte ses cours et accède à Internet sous le contrôle du pare-feu (G06).</li>
</ul>

<h2>10.2 Continuité de service et tolérance aux pannes côté Wi-Fi</h2>
<p>
  Conformément au scénario de continuité de service du cahier des charges, nos points d'accès
  intègrent une redondance vers les serveurs d'authentification : si <code>RADIUS-01</code>
  (<code>10.10.56.41</code>) devient injoignable, <code>hostapd</code> bascule automatiquement
  les nouvelles demandes vers <code>RADIUS-02</code> (<code>10.10.56.42</code>). De même, la
  couverture croisée des 3 bornes permet à un utilisateur de rester connecté si une zone voisine
  prend le relais.
</p>

<!-- ==================== PAGE 19 : CHAPITRE 11 (VALIDATION & RÉCEPTION) ==================== -->
<div class="page-break"></div>
<h1>11. Validation Automatisée et Test de Réception <span class="tag">TESTS LOGICIELS</span></h1>
<p>
  Afin de vérifier systématiquement la conformité de toutes nos configurations avant le
  déploiement final, une suite de <strong>12 tests automatisés</strong> (<code>pytest -v tests/</code>)
  a été exécutée. Il convient de distinguer clairement ces validations logicielles d'un essai
  physique complet sur le campus.
</p>

<div class="figure-frame">
  <img src="data:image/png;base64,{shot_06}" alt="Résultats des 12 tests automatisés pytest">
  <div class="figure-caption">Figure 7 — Exécution de la suite de validation : 12 tests réussis sur 12 (100 % conforme)</div>
</div>

<div class="interp-box">
  <div class="interp-title">Explication détaillée et Test de Réception</div>
  <p>
    Les tests unitaires (<code>test_unit_configs.py</code>) valident l'absence de secrets dans Git,
    la présence de tous les VLANs OpenWrt, la non-superposition des canaux <code>36/52/100</code>,
    la syntaxe réelle des 3 fichiers <code>hostapd</code> (via <code>/usr/sbin/hostapd</code>) et la
    validité de l'isolation pare-feu VLAN 100. Les tests fonctionnels isolés
    (<code>test_reception_isolation.py</code>) confirment que le profil étudiant (VLAN 30) est
    autorisé vers Moodle tandis que le profil visiteur (VLAN 100) est bloqué vers les réseaux internes.
    Le test de réception bout-en-bout avec un client Wi-Fi réel, serveur DHCP actif (G03) et
    Moodle réel (G09) reste à exécuter lors de l'intégration collective finale.
  </p>
</div>

<!-- ==================== PAGE 20 : CHAPITRE 12 (SUIVI & LIMITES) ==================== -->
<div class="page-break"></div>
<h1>12. Tableau de Suivi, Risques et Limites du Prototype</h1>

<h2>12.1 Tableau de suivi honnête des éléments du projet</h2>
<table>
  <thead>
    <tr><th>Élément du cahier des charges</th><th>Statut réel</th><th>Preuve disponible dans le projet</th></tr>
  </thead>
  <tbody>
    <tr><td>3 Points d'accès (<code>AP-01</code>, <code>AP-02</code>, <code>AP-03</code>)</td><td><strong>Configuré / Validé</strong></td><td>3 fichiers <code>hostapd</code> validés par <code>hostapd v2.10</code> + configs OpenWrt</td></tr>
    <tr><td>Interface graphique OpenWrt LuCI</td><td><strong>Réel (VM QEMU)</strong></td><td>Captures LuCI : Wireless Overview, UPL-Campus, Traffic Rules</td></tr>
    <tr><td>Multi-SSID &amp; Sécurité 802.1X</td><td><strong>Configuré (WPA2-Ent. + PMF)</strong></td><td>Paramètres <code>wpa=2</code>, <code>ieee8021x=1</code>, <code>dynamic_vlan=1</code>, <code>ieee80211w=1</code></td></tr>
    <tr><td>Isolation des visiteurs (VLAN 100)</td><td><strong>Réel (VM) &amp; Testé (logique)</strong></td><td>Règle <code>DROP</code> vérifiée dans OpenWrt LuCI + tests <code>pytest</code></td></tr>
    <tr><td>Couverture radio (99,91 %)</td><td><strong>Simulé</strong></td><td>Modélisation Python sur bâtiment 60 m × 35 m</td></tr>
    <tr><td>Itinérance 802.11k/v/r &amp; débits</td><td><strong>Activé / Simulé</strong></td><td>Options activées dans <code>hostapd</code> ; temps mesurés en simulation</td></tr>
    <tr><td>Test de réception sur matériel réel</td><td><strong>À finaliser en intégration</strong></td><td>Tests logiciels OK ; nécessite 3 AP physiques + DHCP G03 + Moodle G09</td></tr>
  </tbody>
</table>

<h2>12.2 Limites du prototype et Analyse des risques</h2>
<ul>
  <li><strong>Matériel radio limité :</strong> l'environnement de développement ne disposant pas de 3 bornes Wi-Fi 6 physiques ni de 3 cartes radio simultanées, les mesures de couverture et de temps de roaming n'ont pas pu être relevées sur site avec <code>iperf3</code> et capture de trames BSSID.</li>
  <li><strong>Risque d'exposition des secrets :</strong> maîtrisé par l'utilisation systématique de variables d'environnement (<code>.env</code> exclu de Git par <code>.gitignore</code>).</li>
  <li><strong>Risque d'interférences externes :</strong> la présence de réseaux voisins et l'utilisation des canaux DFS (52, 100) devront être vérifiées par un scan spectral sur le site réel.</li>
</ul>

<!-- ==================== PAGE 21 : CHAPITRE 13 (CONCLUSION) ==================== -->
<div class="page-break"></div>
<h1>13. Conclusion Générale et Perspectives</h1>
<p>
  Le travail réalisé par le <strong>Groupe 08</strong> répond aux exigences techniques du cahier des
  charges pour la mise en place du réseau Wi-Fi et de la mobilité du <strong>Smart Campus UPL</strong>.
</p>

<div class="interp-box" style="margin-bottom: 18px;">
  <div class="interp-title">Synthèse des acquis</div>
  <p>
    1. <strong>Dimensionnement et fréquences :</strong> l'étude radio modélisée sur 2 100 m²
    valide l'implantation de 3 points d'accès et un plan de canaux non-chevauchants en 2,4 GHz
    et 5 GHz.<br>
    2. <strong>Déploiement OpenWrt / hostapd :</strong> les configurations des 3 bornes sont
    versionnées sans aucun secret, validées par le parseur <code>hostapd v2.10</code> et
    démontrées graphiquement dans <strong>OpenWrt 23.05.5 LuCI</strong>.<br>
    3. <strong>Sécurité et isolation :</strong> le SSID <code>UPL-Campus</code> s'appuie sur
    802.1X et l'attribution dynamique de VLAN, tandis que <code>UPL-Invites</code> confine les
    visiteurs dans le VLAN 100 grâce à <code>ap_isolate=1</code> et au blocage pare-feu vers
    <code>10.10.0.0/16</code>.<br>
    4. <strong>Mobilité préparée :</strong> les mécanismes 802.11k, 802.11v et 802.11r sont
    configurés de manière homogène sur les trois bornes.
  </p>
</div>

<h2>Perspectives d'évolution</h2>
<ul>
  <li><strong>Campagne de mesures terrain :</strong> réaliser les relevés RSSI/SNR réels, les tests de débit <code>iperf3</code> et la capture des temps de changement de BSSID lors du déploiement sur les 3 bornes physiques.</li>
  <li><strong>Intégration collective :</strong> valider le test de réception complet avec les serveurs RADIUS (G07), DHCP (G03), DNS (G04) et Moodle (G09).</li>
  <li><strong>Extensions futures :</strong> ajout d'un portail captif personnalisé sur <code>UPL-Invites</code> et déploiement de la bande 6 GHz (Wi-Fi 6E / Wi-Fi 7) dans les zones à très forte densité.</li>
</ul>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"Rapport 21 pages généré : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

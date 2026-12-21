#!/usr/bin/env python3
"""
Génère le Rapport Technique Final PDF (UTT LOKO — Style A Éditorial Moderne)
Corrigé selon Consignes_correction_rapport_Groupe08.pdf :
- Distinction rigoureuse Réel / Simulé / Perspective (aucune exagération)
- Cohérence WPA2-Enterprise (PMF optionnel), canaux 2,4/5 GHz (DFS), VLAN 90 management
- Captures authentiques avec secrets masqués + Interfaces Graphiques (LuCI & FreeRADIUS GUI)
- Tableau de suivi & Limites du prototype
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
shot_06 = img_to_b64(SHOTS_DIR / "06_test_reception_pytest.png")
shot_07 = img_to_b64(SHOTS_DIR / "07_openwrt_luci_web.png")
shot_07b = img_to_b64(SHOTS_DIR / "07b_openwrt_luci_security.png")
shot_07c = img_to_b64(SHOTS_DIR / "07c_openwrt_luci_firewall.png")
shot_08 = img_to_b64(SHOTS_DIR / "08_freeradius_web_gui.png")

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
    font-size: 10.2pt;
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
    font-size: 11.5pt;
    color: #065f46;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}

  p {{ margin: 0 0 11px 0; text-align: justify; }}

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

  .figure-page {{ page-break-before: always; }}

  .figure-frame {{
    border: 1px solid #a7f3d0;
    background: #ffffff;
    padding: 10px;
    border-radius: 6px;
    text-align: center;
    margin: 10px 0 14px 0;
  }}

  .figure-frame img {{
    max-width: 100%;
    max-height: 118mm;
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
    padding: 12px 16px;
    margin-top: 10px;
    page-break-inside: avoid;
  }}

  .interp-title {{
    font-size: 10pt;
    font-weight: bold;
    color: #065f46;
    margin-bottom: 5px;
  }}

  .interp-box p {{ margin: 0; font-size: 9.8pt; line-height: 1.6; }}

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
    <h1 class="cover-title" style="border:none;">Réseau Wi-Fi et Mobilité d'un Smart Campus<br>(WPA2/WPA3-Enterprise, 802.1X/RADIUS &amp; Itinérance 802.11k/v/r)</h1>
    <p class="cover-desc">
      Conception radio, configuration multi-SSID sous OpenWrt et hostapd, authentification
      centralisée FreeRADIUS avec attribution dynamique de VLAN, isolation des visiteurs et
      étude des mécanismes de mobilité.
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

<!-- ==================== 1. MISSION, ARCHITECTURE & VLAN ==================== -->
<h1>1. Mission, Architecture et Plan d'Adressage</h1>
<p>
  Le <strong>Groupe 08</strong> assure la couverture sans fil du Smart Campus UPL et la mobilité
  des usagers. L'architecture repose sur deux réseaux Wi-Fi : <code>UPL-Campus</code> (sécurisé
  par 802.1X/RADIUS avec attribution dynamique de VLAN) et <code>UPL-Invites</code> (isolé sur
  le VLAN 100 avec accès Internet seul).
</p>

<h2>1.1 Architecture fonctionnelle en trois blocs</h2>
<div style="margin: 12px 0; text-align:center;">
  <svg width="100%" height="185" viewBox="0 0 690 185" xmlns="http://www.w3.org/2000/svg">
    <rect x="8" y="14" width="198" height="154" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="107" y="40" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">1. ACCÈS WI-FI (G08)</text>
    <text x="107" y="68" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">3 Bornes : AP-01, AP-02, AP-03</text>
    <text x="107" y="90" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">UPL-Campus (802.1X / Dynamic VLAN)</text>
    <text x="107" y="112" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">UPL-Invites (VLAN 100 isolé)</text>
    <text x="107" y="138" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9" font-weight="bold" fill="#065f46">Mobilité : 802.11k / v / r</text>

    <line x1="206" y1="91" x2="242" y2="91" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="242,86 252,91 242,96" fill="#065f46"/>

    <rect x="252" y="14" width="198" height="154" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="351" y="40" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">2. CONTRÔLE AAA &amp; IP</text>
    <text x="351" y="70" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">FreeRADIUS-01 &amp; 02 (G07)</text>
    <text x="351" y="90" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(10.10.56.41 / 42 — VLAN 10/20/30)</text>
    <text x="351" y="116" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">DHCP-01 &amp; DHCP-02 (G03)</text>
    <text x="351" y="138" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Routage inter-VLAN (G01)</text>

    <line x1="450" y1="91" x2="486" y2="91" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="486,86 496,91 486,96" fill="#065f46"/>

    <rect x="496" y="14" width="186" height="154" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="589" y="40" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">3. SERVICES CAMPUS</text>
    <text x="589" y="70" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Pare-feu &amp; Filtrage (G06)</text>
    <text x="589" y="94" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">DNS campus.test (G04)</text>
    <text x="589" y="118" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Moodle LMS-01 (G09)</text>
    <text x="589" y="140" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Accès Internet filtré</text>
  </svg>
</div>

<h2>1.2 Référentiel VLAN et mécanisme d'attribution</h2>
<table>
  <thead>
    <tr>
      <th>Profil / Rôle</th>
      <th>VLAN</th>
      <th>Sous-réseau IPv4</th>
      <th>Mécanisme d'attribution</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Administration</td>
      <td>10</td>
      <td><code>10.10.10.0/24</code></td>
      <td><code>UPL-Campus</code> → VLAN dynamique renvoyé par RADIUS</td>
    </tr>
    <tr>
      <td>Enseignants</td>
      <td>20</td>
      <td><code>10.10.20.0/24</code></td>
      <td><code>UPL-Campus</code> → VLAN dynamique renvoyé par RADIUS</td>
    </tr>
    <tr>
      <td>Étudiants</td>
      <td>30</td>
      <td><code>10.10.32.0/20</code></td>
      <td><code>UPL-Campus</code> → VLAN dynamique renvoyé par RADIUS</td>
    </tr>
    <tr>
      <td>Management des bornes</td>
      <td>90</td>
      <td><code>10.10.58.0/24</code></td>
      <td>Réseau filaire dédié aux bornes (non diffusé en Wi-Fi)</td>
    </tr>
    <tr>
      <td>Invités / Visiteurs</td>
      <td>100</td>
      <td><code>10.10.60.0/22</code></td>
      <td><code>UPL-Invites</code> → VLAN fixe 100 isolé vers Internet seul</td>
    </tr>
  </tbody>
</table>

<!-- ==================== 2. COUVERTURE RADIO (SIMULÉE) ==================== -->
<div class="figure-page">
  <h1>2. Étude de Couverture Radio <span class="tag">SIMULATION</span></h1>
  <p>
    La couverture a été modélisée par simulation Python (modèle de propagation intra-bâtiment
    sur un plan de <strong>60 m × 35 m</strong>, puissance AP 20 dBm, gain antenne 4 dBi, pertes
    murs béton 8 dB et cloisons 4 dB à 5 GHz). Les 3 bornes sont placées à :
    <code>AP-01 (11 m ; 17,5 m)</code>, <code>AP-02 (31 m ; 18 m)</code> et <code>AP-03 (49,5 m ; 17,5 m)</code>.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_01}" alt="Plan de couverture simulé">
    <div class="figure-caption">Figure 1 — Simulation de couverture des 3 bornes Wi-Fi sur le bâtiment (60 m × 35 m)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation (Résultat de simulation)</div>
    <p>
      Selon ce modèle théorique, <strong>99,91 %</strong> de la surface simulée dépasse le seuil de
      <strong>-67 dBm</strong> (seuil recommandé pour la voix et la vidéo), avec un SNR moyen simulé
      de <strong>42,1 dB</strong>. Ces valeurs constituent une estimation préparatoire et devront
      être confirmées par des relevés réels sur site lorsque les 3 bornes physiques seront installées.
    </p>
  </div>
</div>

<!-- ==================== 3. PLAN DE FRÉQUENCES ==================== -->
<div class="figure-page">
  <h1>3. Plan de Fréquences (2,4 GHz et 5 GHz)</h1>
  <p>
    Pour limiter les interférences co-canal et adjacentes entre bornes voisines, nous avons affecté
    des canaux séparés sur les deux bandes réellement configurées dans nos fichiers <code>hostapd</code> :
    <strong>2,4 GHz</strong> (largeur 20 MHz) et <strong>5 GHz</strong> (largeur 80 MHz, canaux 52 et
    100 soumis aux règles DFS de détection radar). La bande 6 GHz est envisagée en perspective.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_02}" alt="Plan de fréquences 2.4 et 5 GHz">
    <div class="figure-caption">Figure 2 — Plan de réutilisation des canaux en 2,4 GHz (1, 6, 11) et 5 GHz (36, 52 DFS, 100 DFS)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      <strong>AP-01</strong> utilise les canaux 1 et 36, <strong>AP-02</strong> les canaux 6 et 52 (DFS),
      et <strong>AP-03</strong> les canaux 11 et 100 (DFS). Ce plan est conçu pour limiter les
      interférences entre nos propres bornes, tout en tenant compte de la présence possible d'autres
      réseaux voisins sur le campus.
    </p>
  </div>
</div>

<!-- ==================== 4. OPENWRT + HOSTAPD (RÉEL) ==================== -->
<div class="figure-page">
  <h1>4. Configuration OpenWrt, hostapd et Isolation <span class="tag">RÉEL</span></h1>
  <p>
    Les configurations des 3 bornes ont été validées syntaxiquement par le binaire réel
    <code>hostapd v2.10</code> (mode <strong>WPA2-Enterprise</strong> <code>wpa=2</code>,
    <code>WPA-EAP / WPA-EAP-SHA256 / FT-EAP</code> avec PMF optionnel <code>ieee80211w=1</code>).
    Les règles pare-feu ont été appliquées dans la machine virtuelle <strong>OpenWrt 23.05.5</strong>.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_03}" alt="Configuration OpenWrt VM et hostapd">
    <div class="figure-caption">Figure 3 — Règles UCI réelles dans OpenWrt 23.05.5 et paramètres hostapd AP-01</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      <code>UPL-Campus</code> authentifie les usagers via <code>RADIUS-01</code> (<code>10.10.56.41</code>)
      et <code>RADIUS-02</code> (<code>10.10.56.42</code>). Sur <code>UPL-Invites</code>,
      <code>ap_isolate=1</code> isole les clients entre eux et le pare-feu OpenWrt applique
      <code>DROP</code> vers <code>10.10.0.0/16</code> tout en autorisant DHCP (67-68), DNS (53) et WAN.
    </p>
  </div>
</div>

<!-- ==================== 5. INTERFACES GRAPHIQUES OPENWRT LUCI ==================== -->
<div class="figure-page">
  <h1>5. OpenWrt LuCI : Configuration Graphique Wi-Fi <span class="tag">RÉEL</span></h1>
  <p>
    La configuration sans fil a été déployée et vérifiée dans l'interface Web graphique
    <strong>OpenWrt 23.05.5 LuCI</strong> (`Network → Wireless`) avec les deux SSID demandés :
    <code>UPL-Campus</code> (5 GHz, canal 36, rattaché au réseau <code>vlan30</code>) et
    <code>UPL-Invites</code> (rattaché au réseau <code>vlan100</code> avec isolation).
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_07}" alt="OpenWrt LuCI Wireless Overview">
    <div class="figure-caption">Figure 4 — OpenWrt LuCI : Vue d'ensemble Wi-Fi (SSID UPL-Campus et UPL-Invites)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Les deux réseaux sans fil apparaissent sur la radio <code>radio0</code> en mode Point d'Accès
      (<code>Master</code>), permettant de gérer séparément le réseau du campus et le réseau invité.
    </p>
  </div>
</div>

<div class="figure-page">
  <h1>5.1 OpenWrt LuCI : Paramètres UPL-Campus &amp; Pare-feu <span class="tag">RÉEL</span></h1>
  <p>
    L'interface graphique confirme les paramètres radio de <code>UPL-Campus</code> (bande 5 GHz,
    canal 36, VLAN 30) ainsi que la règle pare-feu <code>Block-Invites-To-Internal-Campus</code>
    qui bloque le trafic de la zone <code>invites</code> vers <code>10.10.0.0/16</code>.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_07b}" alt="OpenWrt LuCI UPL-Campus Config" style="max-height:95mm;">
    <div class="figure-caption">Figure 4b — Configuration graphique de l'interface UPL-Campus (5 GHz, canal 36, VLAN 30)</div>
  </div>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_07c}" alt="OpenWrt LuCI Firewall Rules" style="max-height:95mm;">
    <div class="figure-caption">Figure 4c — Règle pare-feu LuCI : Block-Invites-To-Internal-Campus (Drop forward)</div>
  </div>
</div>

<!-- ==================== 6. FREERADIUS 3.x (RÉEL) ==================== -->
<div class="figure-page">
  <h1>6. Serveurs FreeRADIUS 3.x : Authentification et Secours <span class="tag">RÉEL</span></h1>
  <p>
    Deux serveurs réels <strong>FreeRADIUS 3.x</strong> (<code>upl-radius-01</code> et
    <code>upl-radius-02</code>) tournent sous Docker avec génération de certificats PKI (EAP/PEAP).
    La capture ci-dessous montre des tests <code>radtest</code> réels (mots de passe masqués) :
    accès accepté, accès refusé et prise de relais lors de l'arrêt de <code>upl-radius-01</code>.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_04}" alt="Tests réels radtest FreeRADIUS">
    <div class="figure-caption">Figure 5 — Tests réels radtest : Access-Accept (VLAN 30), Access-Reject et secours RADIUS-02</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      L'étudiante reçoit bien <code>Access-Accept</code> avec les attributs <code>Tunnel-Type=VLAN</code>
      et <code>Tunnel-Private-Group-Id="30"</code>. Un mauvais mot de passe retourne
      <code>Access-Reject</code>. Lorsque <code>upl-radius-01</code> est arrêté,
      <code>upl-radius-02</code> répond immédiatement (<code>VLAN 20</code> pour l'enseignant).
    </p>
  </div>
</div>

<!-- ==================== 7. INTERFACE GRAPHIQUE FREERADIUS ==================== -->
<div class="figure-page">
  <h1>7. Interface Graphique d'Administration FreeRADIUS <span class="tag">RÉEL</span></h1>
  <p>
    Une interface Web dédiée (port <code>18090</code>) permet de consulter les comptes enregistrés,
    leur VLAN attribué et de lancer des tests d'authentification en direct vers <code>RADIUS-01</code>
    ou <code>RADIUS-02</code> sans utiliser le terminal.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_08}" alt="FreeRADIUS Web GUI">
    <div class="figure-caption">Figure 6 — Console graphique FreeRADIUS (comptes, VLANs et test en direct)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Les trois profils de test (<code>etudiant.tracy</code>, <code>etudiant.ruth</code>,
      <code>etudiant.koffi</code> sur VLAN 30 ; <code>prof.reseaux</code> sur VLAN 20 ;
      <code>admin.upl</code> sur VLAN 10) sont centralisés et testables graphiquement.
    </p>
  </div>
</div>

<!-- ==================== 8. ITINÉRANCE 802.11k/v/r (SIMULÉ) ==================== -->
<div class="figure-page">
  <h1>8. Étude de l'Itinérance 802.11k / v / r <span class="tag">SIMULATION</span></h1>
  <p>
    Les mécanismes <strong>802.11k</strong> (rapports de voisinage), <strong>802.11v</strong>
    (transition BSS) et <strong>802.11r</strong> (Fast BSS Transition, <code>mobility_domain=a1b2</code>)
    sont activés dans nos configurations <code>hostapd</code>. En l'absence de 3 bornes physiques
    sur site, les performances de déplacement ont été évaluées par simulation Python (1 parcours
    de 52 m à 1,2 m/s).
  </p>

  <table>
    <thead>
      <tr>
        <th>Indicateur (Simulation Python)</th>
        <th>Sans 802.11k/v/r (estimé)</th>
        <th>Avec 802.11k/v/r (simulé)</th>
        <th>Statut</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>RSSI / SNR sur le trajet</strong></td>
        <td>-39 dBm / 56 dB</td>
        <td>-39 dBm (min -55 dBm) / 56 dB</td>
        <td>Simulé (à mesurer sur site)</td>
      </tr>
      <tr>
        <td><strong>Débit TCP estimé (HE80)</strong></td>
        <td>~600 Mbps</td>
        <td>676 Mbps en moyenne</td>
        <td>Simulé (à vérifier via <code>iperf3</code>)</td>
      </tr>
      <tr>
        <td><strong>Temps de transition de borne</strong></td>
        <td>~469 ms (ré-auth 802.1X)</td>
        <td><strong>21 à 22 ms</strong> (Fast FT)</td>
        <td>Simulé (traces BSSID à capturer sur site)</td>
      </tr>
    </tbody>
  </table>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Ces résultats illustrent l'intérêt théorique du mode Fast BSS Transition (802.11r) : éviter
      de refaire tout l'échange EAP complet lors d'un changement de borne. Les mesures réelles de
      changement de BSSID, de perte de paquets et de débit <code>iperf3</code> restent à effectuer
      lors du déploiement sur les bornes physiques.
    </p>
  </div>
</div>

<!-- ==================== 9. VALIDATION AUTOMATISÉE ==================== -->
<div class="figure-page">
  <h1>9. Validation Automatisée et Test de Réception <span class="tag">TESTS LOGICIELS</span></h1>
  <p>
    La commande <code>python3 -m pytest -v tests/</code> exécute 12 vérifications automatisées
    couvrant la sécurité Git, la syntaxe réelle <code>hostapd</code>, la PKI <code>openssl</code>,
    les échanges RADIUS et l'évaluation logique des règles pare-feu.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_06}" alt="Résultats pytest 12/12">
    <div class="figure-caption">Figure 7 — Exécution de la suite de tests automatisés : 12 tests réussis sur 12</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation (Séparation tests logiciels vs essai terrain)</div>
    <p>
      Les <strong>12 tests automatisés</strong> valident la cohérence complète des fichiers,
      la génération/vérification des certificats et le comportement logique du pare-feu et de RADIUS.
      Lors d'un premier essai physique avec un téléphone sur carte Wi-Fi USB, l'absence de serveur
      DHCP actif sur l'interface de test a empêché l'attribution d'IP : le test de réception complet
      avec client Wi-Fi réel, DHCP et accès Moodle reste donc à finaliser sur le banc physique complet.
    </p>
  </div>
</div>

<!-- ==================== 10. SUIVI, LIMITES & CONCLUSION ==================== -->
<div class="figure-page">
  <h1>10. Bilan de Vérification, Limites et Conclusion</h1>

  <h2>10.1 État d'avancement des livrables (Réel / Simulé / Prévu)</h2>
  <table>
    <thead>
      <tr>
        <th>Élément du cahier des charges</th>
        <th>Statut réel</th>
        <th>Preuve disponible</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>FreeRADIUS-01/02 &amp; VLAN dynamique</td><td><strong>Réel (Docker)</strong></td><td>Conteneurs actifs, <code>radtest</code> Accept/Reject, GUI Web</td></tr>
      <tr><td>OpenWrt 23.05.5 &amp; pare-feu VLAN 100</td><td><strong>Réel (VM QEMU)</strong></td><td>Commandes UCI vérifiées, interface Web LuCI</td></tr>
      <tr><td>Configurations <code>hostapd</code> (3 AP)</td><td><strong>Validé (syntaxe)</strong></td><td>Parseur réel <code>hostapd v2.10</code> (0 erreur)</td></tr>
      <tr><td>Couverture radio (99,91 %)</td><td><strong>Simulé</strong></td><td>Script Python (modèle 60 × 35 m)</td></tr>
      <tr><td>Itinérance 802.11k/v/r &amp; débits</td><td><strong>Simulé / Activé</strong></td><td>Activé dans <code>hostapd</code> ; temps mesurés en simulation</td></tr>
      <tr><td>Test de réception client Wi-Fi réel</td><td><strong>Partiel / À finaliser</strong></td><td>Test logiciel OK ; essai téléphone bloqué sans DHCP actif</td></tr>
    </tbody>
  </table>

  <h2>10.2 Limites du prototype et Perspectives</h2>
  <div class="interp-box">
    <div class="interp-title">Limites identifiées &amp; Suite du déploiement</div>
    <p>
      • <strong>Limites :</strong> Un seul adaptateur Wi-Fi USB physique (2,4 GHz) disponible lors des
      essais, ne permettant pas de tester physiquement le roaming entre 3 bornes 5 GHz ni le débit
      <code>iperf3</code> multi-bornes.<br>
      • <strong>Perspectives :</strong> Finaliser l'essai terrain avec serveur DHCP actif, réaliser
      des mesures <code>iperf3</code> et traces BSSID sur 3 bornes physiques, puis déployer en
      perspective le portail captif invités et la bande 6 GHz (Wi-Fi 6E/7).
    </p>
  </div>
</div>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"Rapport corrigé généré : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

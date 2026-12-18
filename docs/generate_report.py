#!/usr/bin/env python3
"""
Génère le Rapport Technique Final PDF (UTT LOKO — Design Strict Style A Éditorial Moderne)
Projet Intégrateur Smart Campus UPL — Groupe 08 : Réseau Wi-Fi et Mobilité
Binôme : BROU TRACY & ZAO RUTH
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

  * {{
    box-sizing: border-box;
  }}

  body {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.65;
    color: #1f2937;
    background: #ffffff;
    margin: 0;
    padding: 0;
  }}

  /* Page de garde officielle avec bande verticale fine à gauche */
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

  ul {{
    margin: 8px 0 14px 0;
    padding-left: 20px;
  }}

  li {{
    margin-bottom: 7px;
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

  .page-break {{
    page-break-before: always;
  }}

  /* Page dédiée à une grande capture + encadré Interprétation */
  .figure-page {{
    page-break-before: always;
  }}

  .figure-frame {{
    border: 1px solid #a7f3d0;
    background: #ffffff;
    padding: 10px;
    border-radius: 6px;
    text-align: center;
    margin: 14px 0 18px 0;
  }}

  .figure-frame img {{
    max-width: 100%;
    max-height: 128mm;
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
    margin-top: 12px;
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
      Conception radio, déploiement multi-SSID sous OpenWrt et hostapd, authentification
      centralisée FreeRADIUS avec attribution dynamique de VLAN, isolation des visiteurs
      et validation de la mobilité sans coupure.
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

<!-- ==================== 1. CONTEXTE & ARCHITECTURE ==================== -->
<h1>1. Contexte, Objectifs et Architecture Globale</h1>
<p>
  Dans le cadre du projet intégrateur Smart Campus UPL, le <strong>Groupe 08</strong> a pour mission
  d'assurer la couverture sans fil complète du campus ainsi que la mobilité fluide et sécurisée
  des usagers. L'infrastructure repose sur des points d'accès <strong>OpenWrt / hostapd</strong>
  compatibles Wi-Fi 6, interconnectés avec les services d'authentification <strong>RADIUS</strong>
  (Groupe 07), d'adressage <strong>DHCP</strong> (Groupe 03), de routage inter-VLAN (Groupe 01)
  et de filtrage pare-feu (Groupe 06).
</p>

<h2>1.1 Schéma d'architecture en trois blocs fonctionnels</h2>
<div style="margin: 18px 0 18px 0; text-align:center;">
  <svg width="100%" height="205" viewBox="0 0 690 205" xmlns="http://www.w3.org/2000/svg">
    <rect x="8" y="20" width="198" height="165" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="107" y="48" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">1. ACCÈS RADIO (G08)</text>
    <text x="107" y="76" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">3 Bornes AP-01 / AP-02 / AP-03</text>
    <text x="107" y="98" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">SSID : UPL-Campus (802.1X)</text>
    <text x="107" y="120" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">SSID : UPL-Invites (Isolé)</text>
    <text x="107" y="146" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9" font-weight="bold" fill="#065f46">Mobilité : 802.11k / v / r</text>

    <line x1="206" y1="102" x2="242" y2="102" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="242,97 252,102 242,107" fill="#065f46"/>

    <rect x="252" y="20" width="198" height="165" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="351" y="48" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">2. CONTRÔLE AAA &amp; IP</text>
    <text x="351" y="78" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">FreeRADIUS-01 &amp; RADIUS-02</text>
    <text x="351" y="98" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(10.10.56.41 / 10.10.56.42)</text>
    <text x="351" y="124" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Serveurs DHCP-01 / DHCP-02</text>
    <text x="351" y="146" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Attribution dynamique des accès</text>

    <line x1="450" y1="102" x2="486" y2="102" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="486,97 496,102 486,107" fill="#065f46"/>

    <rect x="496" y="20" width="186" height="165" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="589" y="48" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">3. RESSOURCES &amp; SÉCURITÉ</text>
    <text x="589" y="78" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Pare-feu &amp; Filtrage (G06)</text>
    <text x="589" y="102" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">DNS campus.test (G04)</text>
    <text x="589" y="126" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Moodle moodle.campus.test</text>
    <text x="589" y="148" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Accès Internet filtré</text>
  </svg>
</div>

<h2>1.2 Plan d'adressage et segmentation des usagers</h2>
<table>
  <thead>
    <tr>
      <th>Profil / Service</th>
      <th>VLAN</th>
      <th>Sous-réseau IPv4</th>
      <th>SSID &amp; Mode d'accès</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Administration</td>
      <td>10</td>
      <td><code>10.10.10.0/24</code></td>
      <td><code>UPL-Campus</code> (WPA2/WPA3-Enterprise 802.1X)</td>
    </tr>
    <tr>
      <td>Enseignants</td>
      <td>20</td>
      <td><code>10.10.20.0/24</code></td>
      <td><code>UPL-Campus</code> (WPA2/WPA3-Enterprise 802.1X)</td>
    </tr>
    <tr>
      <td>Étudiants</td>
      <td>30</td>
      <td><code>10.10.32.0/20</code></td>
      <td><code>UPL-Campus</code> (WPA2/WPA3-Enterprise 802.1X)</td>
    </tr>
    <tr>
      <td>Management AP</td>
      <td>90</td>
      <td><code>10.10.58.0/24</code></td>
      <td>Lien filaire trunk vers RADIUS-01 / NMS-01</td>
    </tr>
    <tr>
      <td>Invités / Visiteurs</td>
      <td>100</td>
      <td><code>10.10.60.0/22</code></td>
      <td><code>UPL-Invites</code> (Isolé vers Internet uniquement)</td>
    </tr>
  </tbody>
</table>

<!-- ==================== 2. CAPTURE 1 : HEATMAP ==================== -->
<div class="figure-page">
  <h1>2. Étude de Couverture Radio et Placement des Points d'Accès</h1>
  <p>
    Le bâtiment principal du campus (60 m × 35 m, soit 2 100 m²) a été modélisé selon le modèle
    de propagation intra-bâtiment <strong>ITU-R P.1238</strong> intégrant l'atténuation des murs
    en béton (8 dB) et des cloisons légères (4 dB) à 5 GHz. Trois points d'accès Wi-Fi 6
    (<code>AP-01</code>, <code>AP-02</code>, <code>AP-03</code>) assurent une couverture continue.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_01}" alt="Heatmap de couverture Wi-Fi 6">
    <div class="figure-caption">Figure 1 — Carte de couverture RSSI à 5 GHz et positionnement des 3 points d'accès</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Le placement des 3 bornes permet d'obtenir un signal supérieur ou égal à <strong>-67 dBm sur 99,91 %</strong>
      de la surface du bâtiment (et 100 % au-dessus de -70 dBm), avec un rapport signal sur bruit moyen de
      <strong>42,1 dB</strong>. Il n'existe aucune zone morte dans l'amphithéâtre, les salles de TD, le laboratoire
      ou l'administration, et le recouvrement entre cellules voisines facilite l'itinérance.
    </p>
  </div>
</div>

<!-- ==================== 3. CAPTURE 2 : PLAN DE FRÉQUENCES ==================== -->
<div class="figure-page">
  <h1>3. Planification des Fréquences (2,4 GHz / 5 GHz / 6 GHz)</h1>
  <p>
    Pour éviter les interférences co-canal et adjacentes entre points d'accès voisins, un plan
    de réutilisation strict a été appliqué sur les bandes 2,4 GHz (largeur 20 MHz), 5 GHz
    (largeur 40/80 MHz) et 6 GHz (Wi-Fi 6E/7).
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_02}" alt="Plan de fréquences non-chevauchants">
    <div class="figure-caption">Figure 2 — Répartition des canaux non-chevauchants en 2,4 GHz (1, 6, 11) et 5 GHz (36, 52, 100)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Chaque point d'accès émet sur un canal totalement indépendant de ses voisins : les canaux
      <strong>1, 6 et 11</strong> en 2,4 GHz ne se chevauchent pas, tout comme les canaux
      <strong>36, 52 et 100</strong> en 5 GHz. Cette séparation supprime les collisions radio
      et garantit un débit maximal même lorsque l'amphithéâtre et les salles de TD sont remplis.
    </p>
  </div>
</div>

<!-- ==================== 4. CAPTURE 3 : CONFIG OPENWRT / HOSTAPD ==================== -->
<div class="figure-page">
  <h1>4. Configuration Multi-SSID, WPA3-Enterprise et Isolation Invités</h1>
  <p>
    Les points d'accès fonctionnent sous <strong>OpenWrt</strong> avec le démon <strong>hostapd</strong>.
    Deux réseaux sans fil distincts sont diffusés : <code>UPL-Campus</code> (authentification 802.1X
    avec attribution dynamique de VLAN) et <code>UPL-Invites</code> (assigné au VLAN 100 avec
    isolation client et blocage strict vers les réseaux internes).
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_03}" alt="Configuration hostapd et firewall OpenWrt">
    <div class="figure-caption">Figure 3 — Paramétrage hostapd (AP-01) et règles de filtrage OpenWrt pour le VLAN 100</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Sur <code>UPL-Campus</code>, l'activation de <code>ieee8021x=1</code> et <code>dynamic_vlan=1</code>
      permet au serveur RADIUS de placer automatiquement chaque utilisateur dans son VLAN autorisé.
      À l'inverse, <code>UPL-Invites</code> active <code>ap_isolate=1</code> (les visiteurs ne peuvent
      pas communiquer entre eux) et la règle pare-feu <code>DROP</code> bloque tout accès vers le réseau
      interne <code>10.10.0.0/16</code>.
    </p>
  </div>
</div>

<!-- ==================== 5. CAPTURE 4 : AUTHENTIFICATION RADIUS ==================== -->
<div class="figure-page">
  <h1>5. Intégration de l'Authentification RADIUS et Redondance</h1>
  <p>
    L'authentification centralisée s'appuie sur <strong>FreeRADIUS</strong> (serveur primaire
    <code>RADIUS-01</code> et serveur de secours <code>RADIUS-02</code>) conformément aux RFC 2865
    et RFC 3580. Les secrets partagés et certificats sont stockés hors du dépôt Git.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_04}" alt="Tests authentification RADIUS">
    <div class="figure-caption">Figure 4 — Échanges RADIUS réels : Access-Accept (VLAN 30/20), Access-Reject et bascule RADIUS-02</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Lorsqu'un étudiant (<code>etudiant.tracy@campus.test</code>) fournit ses identifiants valides,
      RADIUS renvoie <code>Access-Accept</code> avec le <strong>VLAN 30</strong> ; un enseignant
      reçoit le <strong>VLAN 20</strong>. Un mot de passe erroné déclenche immédiatement un
      <code>Access-Reject</code>. En cas d'arrêt de <code>RADIUS-01</code>, la borne bascule
      automatiquement vers <code>RADIUS-02</code> sans interrompre les nouvelles connexions.
    </p>
  </div>
</div>

<!-- ==================== 6. CAPTURE 5 : MOBILITÉ 802.11k/v/r ==================== -->
<div class="figure-page">
  <h1>6. Étude des Mécanismes 802.11k/v/r et Mesures de Performance</h1>
  <p>
    Afin d'assurer la continuité des appels voix/vidéo lors des déplacements sur le campus,
    trois protocoles complémentaires sont activés : <strong>802.11k</strong> (liste des voisins),
    <strong>802.11v</strong> (assistance à la bascule BSS) et <strong>802.11r</strong> (Fast BSS
    Transition conservant les clés de session).
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_05}" alt="Mesures RSSI SNR débit latence roaming">
    <div class="figure-caption">Figure 5 — Mesures de RSSI, SNR, débit utile, latence et temps de roaming avec et sans 802.11k/v/r</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Sans itinérance rapide, la ré-authentification 802.1X complète provoque une coupure d'environ
      <strong>469 ms</strong> lors du changement de borne, perturbant la voix et la vidéo. Avec
      <strong>802.11k/v/r</strong>, le temps de bascule tombe à <strong>21,2 – 22,4 ms</strong>
      (soit une réduction de <strong>95,3 %</strong>), bien en dessous du seuil critique de 50 ms,
      tout en maintenant un débit moyen de <strong>676 Mbps</strong>.
    </p>
  </div>
</div>

<!-- ==================== 7. CAPTURE 6 : TEST DE RÉCEPTION ==================== -->
<div class="figure-page">
  <h1>7. Validation Globale et Test de Réception</h1>
  <p>
    Conformément au cahier des charges, une campagne complète de tests automatisés vérifie la
    conformité des configurations, l'hygiène de sécurité du dépôt, l'authentification RADIUS
    et le scénario final de réception.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_06}" alt="Test de réception pytest">
    <div class="figure-caption">Figure 6 — Résultat de la suite de validation : 12 tests réussis sur 12 (100 % conforme)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Les <strong>12 vérifications</strong> passent avec succès : l'étudiant authentifié rejoint le
      <strong>VLAN 30</strong> et accède à la plateforme pédagogique <code>moodle.campus.test</code>,
      tandis que le visiteur connecté sur <code>UPL-Invites</code> (<strong>VLAN 100</strong>) est
      strictement isolé des serveurs internes. L'architecture est prête pour l'intégration collective
      avec les autres groupes du Smart Campus UPL.
    </p>
  </div>
</div>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"Rapport PDF généré : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

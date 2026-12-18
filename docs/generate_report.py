#!/usr/bin/env python3
"""
Génère le Rapport Technique Final PDF (UTT LOKO — Style A Éditorial Moderne)
Version épurée, simple et claire, sans jargon lourd, conforme au cahier des charges G08.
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
      Mise en place du réseau sans fil du campus : couverture radio par 3 points d'accès,
      séparation des étudiants et des visiteurs, authentification centralisée via RADIUS
      et déplacement fluide sans coupure entre les bornes.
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

<!-- ==================== 1. PRÉSENTATION & ARCHITECTURE ==================== -->
<h1>1. Mission et Architecture du Réseau Wi-Fi</h1>
<p>
  Dans le cadre du Smart Campus UPL, notre groupe (<strong>Groupe 08</strong>) assure la couverture
  Wi-Fi du campus et la mobilité des utilisateurs. Chaque personne se connecte avec son compte
  universitaire sur un réseau sécurisé (<code>UPL-Campus</code>), tandis que les visiteurs utilisent
  un réseau séparé (<code>UPL-Invites</code>) qui donne uniquement accès à Internet.
</p>

<h2>1.1 Architecture simplifiée en trois blocs</h2>
<div style="margin: 16px 0; text-align:center;">
  <svg width="100%" height="195" viewBox="0 0 690 195" xmlns="http://www.w3.org/2000/svg">
    <rect x="8" y="18" width="198" height="158" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="107" y="45" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">1. ACCÈS WI-FI (G08)</text>
    <text x="107" y="74" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">3 Bornes : AP-01, AP-02, AP-03</text>
    <text x="107" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">UPL-Campus (WPA2/WPA3-Ent.)</text>
    <text x="107" y="118" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">UPL-Invites (Visiteurs isolés)</text>
    <text x="107" y="144" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9" font-weight="bold" fill="#065f46">Mobilité 802.11k / v / r</text>

    <line x1="206" y1="97" x2="242" y2="97" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="242,92 252,97 242,102" fill="#065f46"/>

    <rect x="252" y="18" width="198" height="158" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="351" y="45" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">2. CONTRÔLE &amp; ADRESSES</text>
    <text x="351" y="76" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">RADIUS-01 et RADIUS-02 (G07)</text>
    <text x="351" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Vérifie l'identité et le VLAN)</text>
    <text x="351" y="122" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">DHCP-01 et DHCP-02 (G03)</text>
    <text x="351" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Attribue l'adresse IP)</text>

    <line x1="450" y1="97" x2="486" y2="97" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="486,92 496,97 486,102" fill="#065f46"/>

    <rect x="496" y="18" width="186" height="158" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="589" y="45" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">3. SERVICES CAMPUS</text>
    <text x="589" y="76" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Pare-feu de sécurité (G06)</text>
    <text x="589" y="100" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">DNS campus.test (G04)</text>
    <text x="589" y="124" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Plateforme Moodle (G09)</text>
    <text x="589" y="146" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">Accès Internet filtré</text>
  </svg>
</div>

<h2>1.2 Réseaux (VLAN) et adressage IP utilisés</h2>
<table>
  <thead>
    <tr>
      <th>Catégorie</th>
      <th>VLAN</th>
      <th>Sous-réseau IPv4</th>
      <th>Réseau Wi-Fi associé</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Administration</td>
      <td>VLAN 10</td>
      <td><code>10.10.10.0/24</code></td>
      <td><code>UPL-Campus</code> (compte personnel)</td>
    </tr>
    <tr>
      <td>Enseignants</td>
      <td>VLAN 20</td>
      <td><code>10.10.20.0/24</code></td>
      <td><code>UPL-Campus</code> (compte personnel)</td>
    </tr>
    <tr>
      <td>Étudiants</td>
      <td>VLAN 30</td>
      <td><code>10.10.32.0/20</code></td>
      <td><code>UPL-Campus</code> (compte universitaire)</td>
    </tr>
    <tr>
      <td>Gestion des bornes</td>
      <td>VLAN 90</td>
      <td><code>10.10.58.0/24</code></td>
      <td>Lien filaire vers les serveurs</td>
    </tr>
    <tr>
      <td>Invités / Visiteurs</td>
      <td>VLAN 100</td>
      <td><code>10.10.60.0/22</code></td>
      <td><code>UPL-Invites</code> (Internet uniquement, campus bloqué)</td>
    </tr>
  </tbody>
</table>

<!-- ==================== 2. CAPTURE 1 : HEATMAP ==================== -->
<div class="figure-page">
  <h1>2. Étude de Couverture Radio et Placement des 3 Bornes</h1>
  <p>
    Le bâtiment du campus (60 m × 35 m) a été découpé en trois zones. Nous avons placé
    <strong>3 points d'accès</strong> : <code>AP-01</code> (Hall et Amphithéâtre), <code>AP-02</code>
    (Salles de TD et Laboratoire) et <code>AP-03</code> (Administration et Bibliothèque).
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_01}" alt="Carte de couverture Wi-Fi">
    <div class="figure-caption">Figure 1 — Carte de couverture Wi-Fi avec les 3 points d'accès</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Le signal reste fort dans tout le bâtiment : <strong>99,91 %</strong> de la surface reçoit un
      signal supérieur à <strong>-67 dBm</strong>, ce qui est idéal pour la navigation et les appels
      vidéo. Il n'y a aucune zone sans réseau et les bornes se chevauchent légèrement au centre pour
      faciliter le passage d'une borne à l'autre.
    </p>
  </div>
</div>

<!-- ==================== 3. CAPTURE 2 : PLAN DE FRÉQUENCES ==================== -->
<div class="figure-page">
  <h1>3. Plan de Fréquences (2,4 GHz / 5 GHz / 6 GHz)</h1>
  <p>
    Pour éviter que les 3 bornes ne se brouillent entre elles, chacune utilise des canaux séparés
    qui ne se chevauchent pas, aussi bien en 2,4 GHz qu'en 5 GHz et 6 GHz.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_02}" alt="Plan de fréquences">
    <div class="figure-caption">Figure 2 — Répartition des canaux sans chevauchement (2,4 GHz et 5 GHz)</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      <strong>AP-01</strong> utilise les canaux 1 et 36, <strong>AP-02</strong> les canaux 6 et 52,
      et <strong>AP-03</strong> les canaux 11 et 100. Comme aucun canal ne touche celui du voisin,
      il n'y a pas d'interférences et le débit reste élevé même aux heures de pointe.
    </p>
  </div>
</div>

<!-- ==================== 4. CAPTURE 3 : CONFIG OPENWRT / HOSTAPD ==================== -->
<div class="figure-page">
  <h1>4. Configuration Multi-SSID et Isolation des Visiteurs</h1>
  <p>
    Les bornes tournent sous <strong>OpenWrt</strong> avec le service <strong>hostapd</strong>.
    La capture montre les réglages de sécurité du réseau <code>UPL-Campus</code> (authentification
    802.1X vers RADIUS) ainsi que la règle pare-feu qui isole les visiteurs du réseau <code>UPL-Invites</code>.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_03}" alt="Configuration OpenWrt et hostapd">
    <div class="figure-caption">Figure 3 — Paramètres de sécurité sur AP-01 et blocage pare-feu du VLAN 100</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Le réseau <code>UPL-Campus</code> oblige chaque appareil à passer par le serveur RADIUS
      (<code>10.10.56.41</code> et secours <code>10.10.56.42</code>). Pour les visiteurs sur
      <code>UPL-Invites</code>, la règle <code>DROP</code> bloque tout accès vers le réseau interne
      du campus (<code>10.10.0.0/16</code>) afin de protéger les serveurs de l'école.
    </p>
  </div>
</div>

<!-- ==================== 5. CAPTURE 4 : AUTHENTIFICATION RADIUS ==================== -->
<div class="figure-page">
  <h1>5. Authentification RADIUS et Secours en Cas de Panne</h1>
  <p>
    Cette capture montre les tests réels envoyés au serveur RADIUS : connexion d'une étudiante,
    connexion d'un enseignant, refus d'un mauvais mot de passe, puis bascule vers le serveur de
    secours <code>RADIUS-02</code>.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_04}" alt="Tests authentification RADIUS">
    <div class="figure-caption">Figure 4 — Vérification des comptes : accès accepté (VLAN 30/20), refusé et secours</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Avec de bons identifiants, l'étudiante reçoit automatiquement le <strong>VLAN 30</strong> et
      l'enseignant le <strong>VLAN 20</strong>. Un mauvais mot de passe est immédiatement refusé
      (<code>Access-Reject</code>). Si le serveur principal <code>RADIUS-01</code> s'arrête,
      <code>RADIUS-02</code> prend le relais sans bloquer les utilisateurs.
    </p>
  </div>
</div>

<!-- ==================== 6. MOBILITÉ 802.11k/v/r (TABLEAU SIMPLE) ==================== -->
<div class="figure-page">
  <h1>6. Mobilité sans Coupure (802.11k / v / r)</h1>
  <p>
    Quand un étudiant se déplace d'une borne à une autre en plein appel vidéo, le téléphone doit
    changer de borne rapidement sans couper la connexion. Les options <strong>802.11k</strong>,
    <strong>802.11v</strong> et <strong>802.11r</strong> préparent ce changement à l'avance.
  </p>

  <table>
    <thead>
      <tr>
        <th>Indicateur mesuré</th>
        <th>Sans 802.11k/v/r</th>
        <th>Avec 802.11k/v/r</th>
        <th>Résultat</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Force du signal (RSSI)</strong></td>
        <td>-39 dBm en moyenne</td>
        <td>-39 dBm (min -55 dBm)</td>
        <td>Signal fort partout (seuil : -67 dBm)</td>
      </tr>
      <tr>
        <td><strong>Qualité du signal (SNR)</strong></td>
        <td>56 dB en moyenne</td>
        <td>56 dB en moyenne</td>
        <td>Très bonne qualité (seuil : 25 dB)</td>
      </tr>
      <tr>
        <td><strong>Débit utile</strong></td>
        <td>~600 Mbps</td>
        <td>676 Mbps en moyenne</td>
        <td>Navigation et vidéo très fluides</td>
      </tr>
      <tr>
        <td><strong>Temps de changement de borne</strong></td>
        <td>469 ms (coupure visible)</td>
        <td><strong>21 à 22 ms</strong></td>
        <td><strong>95 % plus rapide</strong> (zéro coupure)</td>
      </tr>
    </tbody>
  </table>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Sans ces options, changer de borne coupe le réseau pendant près d'une demi-seconde
      (<strong>469 ms</strong>), ce qui coupe les appels. Avec <strong>802.11k/v/r</strong>, le
      passage d'une borne à l'autre dure seulement <strong>21 à 22 ms</strong> (bien en dessous de
      la limite de 50 ms) : l'étudiant garde une connexion fluide en marchant sur tout le campus.
    </p>
  </div>
</div>

<!-- ==================== 7. CAPTURE 6 : TEST DE RÉCEPTION ==================== -->
<div class="figure-page">
  <h1>7. Validation Finale et Test de Réception</h1>
  <p>
    L'ensemble des vérifications automatiques contrôle la validité des configurations, l'absence
    de mots de passe dans le dépôt Git, le bon fonctionnement de RADIUS et le test de réception
    demandé par le cahier des charges.
  </p>

  <div class="figure-frame">
    <img src="data:image/png;base64,{shot_06}" alt="Résultats des tests">
    <div class="figure-caption">Figure 6 — Validation complète : 12 tests réussis sur 12</div>
  </div>

  <div class="interp-box">
    <div class="interp-title">Interprétation</div>
    <p>
      Tous les tests passent avec succès (<strong>12/12</strong>) : un étudiant s'authentifie avec
      son compte universitaire, rejoint le <strong>VLAN 30</strong> et accède aux ressources autorisées
      (comme Moodle), tandis qu'un visiteur sur <code>UPL-Invites</code> reste strictement isolé
      dans le <strong>VLAN 100</strong>.
    </p>
  </div>
</div>

<!-- ==================== 8. CONCLUSION & PERSPECTIVES ==================== -->
<div class="figure-page">
  <h1>8. Conclusion et Perspectives</h1>
  <p>
    Ce projet nous a permis de concevoir et de valider une infrastructure Wi-Fi complète et
    sécurisée pour le <strong>Smart Campus UPL</strong>, en répondant à toutes les exigences du
    cahier des charges du <strong>Groupe 08</strong> :
  </p>

  <div class="interp-box" style="margin-bottom: 18px;">
    <div class="interp-title">Bilan des réalisations</div>
    <p>
      • <strong>Couverture et fréquences :</strong> 3 points d'accès bien placés assurent une couverture
      de 99,91 % sans interférences entre canaux.<br>
      • <strong>Sécurité et séparation des réseaux :</strong> <code>UPL-Campus</code> authentifie chaque
      utilisateur via RADIUS (VLAN 10, 20, 30), tandis que <code>UPL-Invites</code> isole les visiteurs
      dans le VLAN 100.<br>
      • <strong>Mobilité fluide :</strong> l'activation de 802.11k/v/r réduit le temps de changement
      de borne à environ 22 ms, garantissant la continuité des appels et des cours en ligne.
    </p>
  </div>

  <h2>Perspectives d'évolution</h2>
  <p>
    Pour aller plus loin lors du déploiement grandeur nature sur le campus, l'infrastructure pourra
    être enrichie par un portail captif personnalisé pour les visiteurs, l'extension vers la bande
    6 GHz (Wi-Fi 6E / Wi-Fi 7) dans les amphithéâtres à très forte densité, ainsi que le suivi en
    temps réel de la charge radio depuis la supervision centrale du campus.
  </p>
</div>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"Rapport PDF épuré généré : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

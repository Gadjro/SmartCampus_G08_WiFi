#!/usr/bin/env python3
"""
Génère le Guide Pédagogique v2 (Ultra-clair, raconté comme une histoire,
avec l'ordre exact, les logiciels, le pourquoi et le sens des liaisons).
Binôme : BROU TRACY & ZAO RUTH — Groupe 08 (Smart Campus UPL)
"""

import base64
from pathlib import Path
import weasyprint

BASE_DIR = Path("/mnt/sauvegarde/SmartCampus_G08_WiFi")
DOCS_DIR = BASE_DIR / "docs"
OUTPUT_PDF = DOCS_DIR / "Guide_Explication_Projet_G08.pdf"

LOGO_LEFT = "/home/marcandre8/.gemini/antigravity/brain/910fa43e-8e0c-439e-8d17-05e01033e474/.user_uploaded/media_1797552829869.png"
LOGO_RIGHT = "/home/marcandre8/.gemini/antigravity/brain/910fa43e-8e0c-439e-8d17-05e01033e474/.user_uploaded/media_1797552851605.png"


def img_to_b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


logo_left_b64 = img_to_b64(LOGO_LEFT)
logo_right_b64 = img_to_b64(LOGO_RIGHT)

HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Comprendre le Projet Groupe 08 — Histoire &amp; Logique Complète</title>
<style>
  @page {{
    size: A4;
    margin: 22mm 18mm 22mm 18mm;
    @bottom-left {{
      content: "Guide Pédagogique — Groupe 08 · Smart Campus UPL";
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

  .header-side img {{ height: 54px; width: auto; }}

  .header-text {{
    font-size: 8.5pt;
    line-height: 1.4;
    color: #065f46;
    font-weight: bold;
  }}

  .cover-main {{ margin-top: 22mm; margin-bottom: 16mm; }}

  .badge {{
    display: inline-block;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 5px 14px;
    border-radius: 4px;
    font-size: 9pt;
    font-weight: bold;
    text-transform: uppercase;
    margin-bottom: 16px;
  }}

  .cover-title {{
    font-size: 21pt;
    line-height: 1.3;
    color: #065f46;
    font-weight: bold;
    margin: 0 0 14px 0;
  }}

  .cover-subtitle {{
    font-size: 11pt;
    line-height: 1.65;
    color: #374151;
    margin: 0 0 24px 0;
  }}

  .cover-box {{
    background: #ecfdf5;
    border-left: 4px solid #065f46;
    padding: 16px 20px;
    border-radius: 0 6px 6px 0;
  }}

  .cover-box p {{ margin: 6px 0; font-size: 10.5pt; text-align: left; }}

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
    margin-bottom: 14px;
    page-break-after: avoid;
  }}

  h2 {{
    font-size: 12pt;
    color: #065f46;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}

  p {{ margin: 0 0 11px 0; text-align: justify; }}

  .card {{
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #065f46;
    border-radius: 0 6px 6px 0;
    padding: 12px 16px;
    margin: 10px 0 14px 0;
    page-break-inside: avoid;
  }}

  .card-title {{
    font-weight: bold;
    color: #065f46;
    margin-bottom: 5px;
    font-size: 10.5pt;
  }}

  .step-box {{
    background: #ffffff;
    border: 1.5px solid #065f46;
    border-radius: 6px;
    padding: 12px 16px;
    margin: 10px 0 12px 0;
    page-break-inside: avoid;
  }}

  .step-num {{
    display: inline-block;
    background: #065f46;
    color: #ffffff;
    font-weight: bold;
    font-size: 9pt;
    padding: 2px 9px;
    border-radius: 12px;
    margin-right: 8px;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0 16px 0;
    font-size: 9.5pt;
    page-break-inside: avoid;
  }}

  th {{
    background: #065f46;
    color: #ffffff;
    text-align: left;
    padding: 8px 10px;
  }}

  td {{
    padding: 8px 10px;
    border-bottom: 1px solid #a7f3d0;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{ background: #ecfdf5; }}

  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 9pt;
    background: #ecfdf5;
    color: #065f46;
    padding: 1px 5px;
    border-radius: 3px;
  }}

  .page-break {{ page-break-before: always; }}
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
    <div class="badge">Guide Simple pour Tout Comprendre</div>
    <h1 class="cover-title" style="border:none;">Le Projet Groupe 08 raconté comme une Histoire :<br>Logique, Logiciels, Ordre des Étapes et Termes Clés</h1>
    <p class="cover-subtitle">
      Comprendre facilement pourquoi on fait chaque étape, dans quel ordre les appareils
      se parlent, à quoi sert chaque logiciel et ce que signifie chaque mot technique.
    </p>

    <div class="cover-box">
      <p><strong>Binôme :</strong> BROU TRACY &amp; ZAO RUTH</p>
      <p><strong>Filière :</strong> Licence 3 Réseaux et Télécommunications — Groupe 08</p>
      <p><strong>Année Académique :</strong> 2025 – 2026</p>
    </div>
  </div>

  <div class="cover-footer">
    <span>Document explicatif simple</span>
    <span>Smart Campus UPL · Groupe 08</span>
  </div>
</div>

<!-- ==================== 1. L'HISTOIRE COMPLÈTE ==================== -->
<h1>1. L'Histoire du Projet (Comme dans la vraie vie)</h1>
<p>
  Imaginez une grande université toute neuve. Avant d'ouvrir les portes aux étudiants, aux
  professeurs et aux visiteurs, le directeur vous confie une mission simple à comprendre :
  <strong>« Je veux que tout le monde ait du Wi-Fi partout dans le bâtiment, que les visiteurs
  ne puissent pas fouiller dans les ordinateurs de l'école, et qu'un étudiant qui marche d'une
  salle à l'autre ne perde jamais son appel vidéo. »</strong>
</p>

<div class="card">
  <div class="card-title">Pourquoi on met 3 bornes Wi-Fi au lieu d'une seule ?</div>
  <p style="margin:0;">
    Une seule borne au milieu ne traverse pas tous les murs en béton. On installe donc
    <strong>3 bornes (AP-01, AP-02, AP-03)</strong> : une à l'entrée/amphi, une au milieu pour
    les salles de cours, et une vers l'administration. Pour qu'elles ne se crient pas dessus, on
    donne à chacune un <strong>canal radio différent</strong> (1, 6, 11 en 2,4 GHz et 36, 52, 100 en 5 GHz).
  </p>
</div>

<div class="card">
  <div class="card-title">Pourquoi deux noms de Wi-Fi (SSID) ?</div>
  <p style="margin:0;">
    Sur les 3 bornes, on affiche deux réseaux Wi-Fi :<br>
    • <strong>UPL-Campus</strong> : réservé aux étudiants, professeurs et administratifs.<br>
    • <strong>UPL-Invites</strong> : réservé aux visiteurs de passage. Ils ont Internet, mais une
    barrière bloque tout accès vers les serveurs de l'école.
  </p>
</div>

<div class="card">
  <div class="card-title">Pourquoi un serveur RADIUS ?</div>
  <p style="margin:0;">
    On ne veut pas d'un mot de passe unique écrit sur un papier (sinon tout le quartier se connecte).
    Avec <strong>RADIUS</strong>, chaque étudiant utilise son propre compte. Quand il se connecte, la
    borne demande à RADIUS : <em>« Est-ce un vrai étudiant ? Si oui, dans quel groupe (VLAN) je le mets ? »</em>
  </p>
</div>

<!-- ==================== 2. DANS QUEL SENS ÇA MARCHE ? ==================== -->
<div class="page-break"></div>
<h1>2. Dans quel sens ça fonctionne ? (L'ordre exact de A à Z)</h1>
<p>
  Quand Tracy sort son téléphone dans le couloir et clique sur <code>UPL-Campus</code>, voici
  <strong>dans l'ordre exact</strong> ce qui se passe en moins d'une seconde :
</p>

<div class="step-box">
  <span class="step-num">Étape 1</span><strong>Le téléphone parle à la borne Wi-Fi (G08 — hostapd)</strong><br>
  Le téléphone envoie son identifiant (<code>etudiant.tracy@campus.test</code>) et son mot de passe
  (ou certificat). La borne Wi-Fi bloque encore tout accès au réseau : elle met le téléphone en attente.
</div>

<div class="step-box">
  <span class="step-num">Étape 2</span><strong>La borne demande au serveur RADIUS (G07 — FreeRADIUS)</strong><br>
  La borne envoie une question chiffrée à <code>RADIUS-01</code> (et si <code>RADIUS-01</code> est en
  panne, à <code>RADIUS-02</code>). RADIUS vérifie le compte et répond : <em>« Accepté ! C'est une
  étudiante, mets-la dans le <strong>VLAN 30</strong>. »</em>
</div>

<div class="step-box">
  <span class="step-num">Étape 3</span><strong>Le téléphone reçoit son adresse IP (G03 — DHCP)</strong><br>
  Maintenant que Tracy est dans le couloir n°30 (VLAN 30), le serveur DHCP lui donne une adresse IP
  d'étudiante (par exemple <code>10.10.32.45</code>) et l'adresse du serveur DNS.
</div>

<div class="step-box">
  <span class="step-num">Étape 4</span><strong>Le pare-feu vérifie où elle va (G06 — Firewall &amp; G01 Routage)</strong><br>
  Tracy ouvre <code>moodle.campus.test</code> (trouvé grâce au DNS du G04) : le pare-feu autorise
  le VLAN 30 vers Moodle. Si un visiteur sur <code>UPL-Invites</code> (VLAN 100) essaie d'ouvrir
  Moodle ou le serveur des notes, le pare-feu le bloque (<code>DROP</code>).
</div>

<div class="step-box">
  <span class="step-num">Étape 5</span><strong>Tracy marche vers une autre salle (Mobilité 802.11k/v/r)</strong><br>
  Son signal sur <code>AP-01</code> faiblit. Grâce à <code>11k</code> (elle connaît déjà <code>AP-02</code>),
  <code>11v</code> (la borne lui conseille de changer) et <code>11r</code> (elle garde sa validation RADIUS),
  elle passe sur <code>AP-02</code> en <strong>21 millisecondes</strong> sans aucune coupure !
</div>

<!-- ==================== 3. LES LOGICIELS : QUOI ET POURQUOI ==================== -->
<div class="page-break"></div>
<h1>3. Les Logiciels du Projet : Rôle et Pourquoi on les utilise</h1>

<table>
  <thead>
    <tr>
      <th style="width:20%;">Logiciel</th>
      <th style="width:35%;">Ce qu'il fait (simple)</th>
      <th style="width:45%;">Pourquoi on l'a choisi dans ce projet</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>OpenWrt</strong></td>
      <td>Le système d'exploitation installé dans les bornes Wi-Fi (comme Windows pour un PC).</td>
      <td>Il permet de gérer facilement les VLANs, le pare-feu (bloquer les visiteurs) et le Wi-Fi sur de vrais routeurs.</td>
    </tr>
    <tr>
      <td><strong>hostapd</strong></td>
      <td>Le programme à l'intérieur d'OpenWrt qui crée les réseaux Wi-Fi <code>UPL-Campus</code> et <code>UPL-Invites</code>.</td>
      <td>C'est lui qui gère la sécurité 802.1X, dialogue avec RADIUS et active la mobilité rapide 802.11k/v/r.</td>
    </tr>
    <tr>
      <td><strong>FreeRADIUS</strong></td>
      <td>Le serveur central qui vérifie les comptes et attribue le bon VLAN.</td>
      <td>Standard mondial fiable, gratuit, qui évite de stocker les mots de passe dans les bornes Wi-Fi.</td>
    </tr>
    <tr>
      <td><strong>OpenSSL (PKI)</strong></td>
      <td>L'outil qui fabrique les certificats numériques (cartes d'identité électroniques).</td>
      <td>Permet de prouver au téléphone que le serveur RADIUS est authentique et d'identifier les étudiants par certificat.</td>
    </tr>
    <tr>
      <td><strong>Docker Compose</strong></td>
      <td>Une « boîte virtuelle » prête à l'emploi pour lancer le labo.</td>
      <td>Pour que le projet fonctionne exactement pareil sur n'importe quel PC (Windows ou Linux) sans tout réinstaller.</td>
    </tr>
    <tr>
      <td><strong>pytest</strong></td>
      <td>Un robot qui lance 12 vérifications automatiques en 4 secondes.</td>
      <td>Prouve à coup sûr que les configs sont justes, qu'aucun secret n'est dans Git et que les visiteurs sont bien isolés.</td>
    </tr>
  </tbody>
</table>

<!-- ==================== 4. LES TERMES TECHNIQUES SIMPLES ==================== -->
<h1>4. Les Termes Techniques Expliqués Simplement</h1>
<table>
  <thead>
    <tr>
      <th style="width:24%;">Mot technique</th>
      <th style="width:76%;">Ce que ça veut dire en français simple</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>SSID</strong></td>
      <td>Tout simplement le <strong>nom du réseau Wi-Fi</strong> que vous voyez sur votre téléphone (<code>UPL-Campus</code> ou <code>UPL-Invites</code>).</td>
    </tr>
    <tr>
      <td><strong>RSSI</strong> (en dBm)</td>
      <td>La <strong>force du signal Wi-Fi</strong>. Ex : <code>-45 dBm</code> = très fort ; <code>-67 dBm</code> = limite minimum pour un appel vidéo propre ; <code>-85 dBm</code> = très faible.</td>
    </tr>
    <tr>
      <td><strong>SNR</strong> (en dB)</td>
      <td>La <strong>clarté du signal</strong> par rapport au bruit autour. Plus il est grand (ex : <code>40 dB</code>), plus Internet va vite.</td>
    </tr>
    <tr>
      <td><strong>VLAN</strong></td>
      <td>Un <strong>couloir virtuel séparé</strong>. Même si tout le monde passe par le même Wi-Fi ou le même câble, le VLAN 30 (Étudiants) et le VLAN 100 (Visiteurs) ne se mélangent jamais.</td>
    </tr>
    <tr>
      <td><strong>802.1X / WPA3-Enterprise</strong></td>
      <td>La méthode de connexion sécurisée où <strong>chaque personne a son propre compte</strong> (au lieu d'un seul mot de passe partagé).</td>
    </tr>
    <tr>
      <td><strong>802.11k / v / r</strong></td>
      <td>Les 3 aides au déplacement : <strong>k</strong> donne la carte des bornes voisines, <strong>v</strong> conseille de changer de borne, <strong>r</strong> fait le changement en moins de 50 ms sans couper l'appel.</td>
    </tr>
    <tr>
      <td><strong>ap_isolate=1</strong> &amp; <strong>DROP</strong></td>
      <td>Sur <code>UPL-Invites</code>, <code>ap_isolate=1</code> empêche deux visiteurs de voir leurs appareils, et <code>DROP</code> jette à la poubelle tout message d'un visiteur qui essaie d'entrer dans le réseau de l'école.</td>
    </tr>
  </tbody>
</table>

<!-- ==================== 5. LE SENS DES LIAISONS ==================== -->
<h1>5. Le Sens des Liaisons avec les Autres Groupes</h1>
<p>
  Dans le Smart Campus, chaque groupe a un rôle précis. Le schéma ci-dessous montre comment
  notre <strong>Groupe 08</strong> est relié aux autres groupes et dans quel sens circule l'information :
</p>

<div style="margin: 14px 0; text-align:center;">
  <svg width="100%" height="190" viewBox="0 0 690 190" xmlns="http://www.w3.org/2000/svg">
    <rect x="8" y="20" width="200" height="150" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="108" y="48" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">GROUPE 08 (Nous)</text>
    <text x="108" y="75" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Capte le téléphone en Wi-Fi</text>
    <text x="108" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Diffuse UPL-Campus &amp; Invités</text>
    <text x="108" y="117" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Gère la mobilité 11k/v/r</text>
    <text x="108" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" font-weight="bold" fill="#065f46">→ Envoie la demande à G07</text>

    <line x1="208" y1="95" x2="242" y2="95" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="242,90 252,95 242,100" fill="#065f46"/>

    <rect x="252" y="20" width="198" height="150" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="351" y="48" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">G07, G03 &amp; G01</text>
    <text x="351" y="75" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G07 (RADIUS) : vérifie le compte</text>
    <text x="351" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G03 (DHCP) : donne l'IP</text>
    <text x="351" y="117" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G01 (Cœur) : transporte le VLAN</text>
    <text x="351" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" font-weight="bold" fill="#065f46">→ Envoie le trafic vers G06</text>

    <line x1="450" y1="95" x2="484" y2="95" stroke="#065f46" stroke-width="2.2"/>
    <polygon points="484,90 494,95 484,100" fill="#065f46"/>

    <rect x="494" y="20" width="188" height="150" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="588" y="48" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">G06, G04 &amp; G09</text>
    <text x="588" y="75" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G06 : Pare-feu (trie les accès)</text>
    <text x="588" y="96" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G04 : DNS (moodle.campus.test)</text>
    <text x="588" y="117" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">G09 : Plateforme de cours Moodle</text>
    <text x="588" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" font-weight="bold" fill="#065f46">✓ L'étudiant consulte ses cours</text>
  </svg>
</div>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"Guide v2 généré : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

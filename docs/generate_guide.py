#!/usr/bin/env python3
"""Génère le Guide Pédagogique & Explicatif du Projet Groupe 08 (Smart Campus UPL)."""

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
<title>Guide Pédagogique — Projet Groupe 08 Smart Campus UPL</title>
<style>
  @page {{
    size: A4;
    margin: 22mm 18mm 22mm 18mm;
    @bottom-left {{
      content: "Guide Pédagogique — Groupe 08 · Wi-Fi & Mobilité (Smart Campus UPL)";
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
    margin: 18mm 18mm 18mm 22mm;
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

  /* Page de garde avec bande verticale fine à gauche */
  .cover {{
    page-break-after: always;
    position: relative;
    min-height: 252mm;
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
    padding-bottom: 12px;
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
    height: 52px;
    width: auto;
  }}

  .header-text {{
    font-size: 8.5pt;
    line-height: 1.35;
    color: #065f46;
    font-weight: bold;
  }}

  .cover-main {{
    margin-top: 28mm;
    margin-bottom: 20mm;
  }}

  .badge {{
    display: inline-block;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 9pt;
    font-weight: bold;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 16px;
  }}

  .cover-title {{
    font-size: 22pt;
    line-height: 1.25;
    color: #065f46;
    font-weight: bold;
    margin: 0 0 14px 0;
  }}

  .cover-subtitle {{
    font-size: 12pt;
    line-height: 1.55;
    color: #374151;
    margin: 0 0 24px 0;
  }}

  .cover-box {{
    background: #ecfdf5;
    border-left: 4px solid #065f46;
    padding: 16px 20px;
    border-radius: 0 6px 6px 0;
  }}

  .cover-box p {{
    margin: 6px 0;
    font-size: 10pt;
  }}

  .cover-footer {{
    border-top: 1px solid #a7f3d0;
    padding-top: 12px;
    font-size: 9.5pt;
    color: #4b5563;
  }}

  h1 {{
    font-size: 16pt;
    color: #065f46;
    border-bottom: 2px solid #065f46;
    padding-bottom: 6px;
    margin-top: 0;
    margin-bottom: 14px;
    page-break-after: avoid;
  }}

  h2 {{
    font-size: 12.5pt;
    color: #065f46;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}

  p {{
    margin: 0 0 10px 0;
    text-align: justify;
  }}

  .story-card {{
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #065f46;
    border-radius: 6px;
    padding: 13px 16px;
    margin: 12px 0 16px 0;
    page-break-inside: avoid;
  }}

  .story-card-title {{
    font-weight: bold;
    color: #065f46;
    font-size: 10.5pt;
    margin-bottom: 5px;
  }}

  .why-box {{
    background: #ffffff;
    border: 1.5px solid #065f46;
    border-radius: 6px;
    padding: 12px 16px;
    margin: 12px 0 16px 0;
    page-break-inside: avoid;
  }}

  .why-box-title {{
    font-weight: bold;
    color: #065f46;
    margin-bottom: 4px;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0 18px 0;
    font-size: 9.5pt;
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
    padding: 8px 10px;
    border-bottom: 1px solid #a7f3d0;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{
    background: #ecfdf5;
  }}

  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 9pt;
    background: #ecfdf5;
    color: #065f46;
    padding: 1px 5px;
    border-radius: 3px;
  }}

  pre {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.5pt;
    line-height: 1.45;
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #065f46;
    padding: 10px 14px;
    border-radius: 4px;
    overflow-x: auto;
    page-break-inside: avoid;
  }}

  .page-break {{
    page-break-before: always;
  }}

  ul {{
    margin: 6px 0 12px 0;
    padding-left: 20px;
  }}

  li {{
    margin-bottom: 6px;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE DE GARDE ==================== -->
<div class="cover">
  <div class="cover-header">
    <div class="header-side">
      <img src="data:image/png;base64,{logo_left_b64}" alt="Logo UTT LOKO">
      <div class="header-text">Université Tertiaire &amp; Technologique LOKO</div>
    </div>
    <div class="header-side right">
      <div class="header-text">République de Côte d'Ivoire<br>Union · Discipline · Travail</div>
      <img src="data:image/png;base64,{logo_right_b64}" alt="Armoiries Côte d'Ivoire">
    </div>
  </div>

  <div class="cover-main">
    <div class="badge">Guide Pédagogique &amp; Explication Complète</div>
    <h1 class="cover-title" style="border:none; font-size:21pt;">Comprendre le Projet Groupe 08 :<br>Réseau Wi-Fi et Mobilité du Smart Campus</h1>
    <p class="cover-subtitle">
      L'histoire complète expliquée simplement, le dictionnaire des termes techniques,
      le rôle de chaque logiciel (OpenWrt, hostapd, FreeRADIUS, Docker) et le pourquoi
      de chaque choix de configuration et de test.
    </p>

    <div class="cover-box">
      <p><strong>Binôme :</strong> BROU TRACY &amp; ZAO RUTH</p>
      <p><strong>Niveau :</strong> Licence 3 — Réseaux et Télécommunications (Groupe 08)</p>
      <p><strong>Année Académique :</strong> 2025 – 2026</p>
      <p><strong>Objectif de ce document :</strong> Maîtriser de A à Z le fonctionnement du projet avant et pendant la réalisation pratique et la soutenance.</p>
    </div>
  </div>

  <div class="cover-footer">
    Document préparatoire pédagogique — Smart Campus UPL · Groupe 08
  </div>
</div>

<!-- ==================== CHAPITRE 1 ==================== -->
<h1>1. L'Histoire du Projet : Comprendre comme un enfant</h1>

<p>
  Imagine que le campus universitaire est un <strong>grand immeuble moderne très animé</strong>, avec des salles de cours, des bureaux administratifs, des laboratoires et un hall d'accueil pour les visiteurs. Notre mission (Groupe 08) est de construire <strong>tout le système sans fil (Wi-Fi)</strong> de cet immeuble pour que chacun puisse se connecter partout, en sécurité, et même <strong>continuer son appel vidéo sans coupure en marchant d'un étage à l'autre</strong>.
</p>

<div class="story-card">
  <div class="story-card-title">L'image des 3 guichets d'accueil (Les 3 Points d'Accès Wi-Fi)</div>
  <p style="margin:0;">
    Si tu mets une seule personne au rez-de-chaussée pour parler à tout l'immeuble, au 3e étage plus personne ne l'entend à cause des murs en béton. C'est pareil pour le Wi-Fi : on installe <strong>3 bornes Wi-Fi (AP-01, AP-02, AP-03)</strong> aux bons endroits. Elles couvrent tout le bâtiment sans laisser de « zones mortes ».
  </p>
</div>

<div class="story-card">
  <div class="story-card-title">Les autoroutes invisibles (Le Plan de Fréquences : 2,4 GHz / 5 GHz / 6 GHz)</div>
  <p style="margin:0;">
    Si les 3 bornes crient toutes sur la même fréquence radio, leurs voix se mélangent et créent des embouteillages (des interférences). On donne donc à chaque borne un <strong>canal différent qui ne chevauche pas celui du voisin</strong> (par exemple canaux 1, 6, 11 en 2,4 GHz et canaux 36, 52, 100 en 5 GHz). Résultat : aucune collision dans les airs !
  </p>
</div>

<div class="story-card">
  <div class="story-card-title">Deux portes d'entrée : la porte Badge et la porte Visiteur (Multi-SSID &amp; VLAN)</div>
  <p style="margin:0;">
    Sur nos bornes, on affiche deux noms de réseau Wi-Fi (SSID) :
    <br>• <strong>UPL-Campus</strong> : la porte sécurisée pour les étudiants et les professeurs.
    <br>• <strong>UPL-Invites</strong> : la porte pour les visiteurs de passage. Ils ont Internet dans le hall, mais une barrière invisible (<strong>VLAN 100 + Pare-feu</strong>) les empêche totalement d'approcher les ordinateurs des profs ou les serveurs de notes.
  </p>
</div>

<div class="story-card">
  <div class="story-card-title">Le vigile et la centrale de sécurité (802.1X et FreeRADIUS)</div>
  <p style="margin:0;">
    Quand un étudiant (par exemple Tracy ou Ruth) se connecte à <code>UPL-Campus</code>, la borne Wi-Fi (le vigile <code>hostapd</code>) ne connaît pas tous les étudiants par cœur. Elle demande à la centrale de sécurité (le serveur <strong>FreeRADIUS</strong>) : <em>« Est-ce que cet étudiant existe ? Quel est son rôle ? »</em>.
    FreeRADIUS vérifie l'identité et répond : <em>« Oui, c'est un étudiant ! Ouvre-lui le couloir n°30 (VLAN 30) »</em>. S'il se trompe de mot de passe, la porte reste fermée !
  </p>
</div>

<div class="story-card">
  <div class="story-card-title">Marcher sans jamais couper la connexion (La Mobilité 802.11k / v / r)</div>
  <p style="margin:0;">
    Quand l'étudiant marche du hall vers la bibliothèque en passant d'une borne à une autre :
    <br>• <strong>802.11k</strong> : la borne actuelle lui donne la <em>carte des bornes voisines</em> pour qu'il ne perde pas de temps à chercher.
    <br>• <strong>802.11v</strong> : la borne lui dit gentiment : <em>« Tu t'éloignes, va plutôt sur AP-02 qui est juste devant toi »</em>.
    <br>• <strong>802.11r</strong> : au lieu de refaire tout le contrôle de sécurité à zéro, la nouvelle borne accepte son badge déjà validé en <strong>moins de 50 millisecondes</strong>. L'appel vidéo ne coupe pas !
  </p>
</div>

<!-- ==================== CHAPITRE 2 ==================== -->
<div class="page-break"></div>
<h1>2. Dictionnaire des Termes Techniques</h1>
<p>
  Voici les termes exacts utilisés dans le cahier des charges et lors de la soutenance, avec à chaque fois une explication simple et la définition technique précise.
</p>

<table>
  <thead>
    <tr>
      <th style="width:22%;">Terme Technique</th>
      <th style="width:36%;">Explication simple</th>
      <th style="width:42%;">Définition technique (Soutenance)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>RSSI</strong> (dBm)</td>
      <td>La « force de la voix » de la borne Wi-Fi reçue par ton téléphone. Plus c'est proche de 0 (ex: -50 dBm), plus c'est fort.</td>
      <td><em>Received Signal Strength Indicator</em> : puissance du signal reçu. Seuil cible sur campus : &ge; -67 dBm pour la voix/vidéo.</td>
    </tr>
    <tr>
      <td><strong>SNR</strong> (dB)</td>
      <td>La différence entre la voix de la borne et le bruit ambiant de la salle.</td>
      <td><em>Signal-to-Noise Ratio</em> : rapport signal sur bruit. Un SNR &ge; 25 dB garantit un débit élevé et stable.</td>
    </tr>
    <tr>
      <td><strong>SSID</strong></td>
      <td>Le nom du réseau Wi-Fi que tu vois sur ton téléphone.</td>
      <td><em>Service Set Identifier</em> : identifiant logique d'un réseau sans fil diffusé par les trames Beacon.</td>
    </tr>
    <tr>
      <td><strong>VLAN (802.1Q)</strong></td>
      <td>Des couloirs séparés et étanches qui passent dans le même câble réseau.</td>
      <td><em>Virtual LAN</em> : segmentation logique de niveau 2 isolant les flux (ex: VLAN 30 Étudiants, VLAN 100 Invités).</td>
    </tr>
    <tr>
      <td><strong>WPA2 / WPA3-Enterprise</strong></td>
      <td>Le cadenas individuel : chaque étudiant a sa propre clé secrète, pas un mot de passe partagé par tout le monde.</td>
      <td>Mode d'authentification d'entreprise basé sur IEEE 802.1X/EAP générant des clés de chiffrement uniques par session.</td>
    </tr>
    <tr>
      <td><strong>802.1X</strong></td>
      <td>Le protocole de contrôle à l'entrée avec 3 acteurs : le téléphone, la borne, et le serveur central.</td>
      <td>Contrôle d'accès réseau basé sur les ports : <em>Supplicant</em> (client), <em>Authenticator</em> (AP/hostapd), <em>Authentication Server</em> (RADIUS).</td>
    </tr>
    <tr>
      <td><strong>RADIUS</strong></td>
      <td>Le serveur qui vérifie les mots de passe/certificats et décide quel VLAN attribuer.</td>
      <td><em>Remote Authentication Dial-In User Service</em> (UDP 1812/1813) centralisant l'AAA (Authentication, Authorization, Accounting).</td>
    </tr>
    <tr>
      <td><strong>EAP-TLS / PEAP</strong></td>
      <td>Les deux méthodes de vérification : soit avec un certificat numérique (carte d'identité électronique), soit avec identifiant + mot de passe dans un tunnel chiffré.</td>
      <td>Protocoles d'authentification extensibles : EAP-TLS (authentification mutuelle par certificats X.509) et PEAP-MSCHAPv2.</td>
    </tr>
    <tr>
      <td><strong>802.11k / v / r</strong></td>
      <td>Les 3 assistants de mobilité : carte des voisins (k), conseil de bascule (v), passage ultra-rapide (r).</td>
      <td>Standards d'itinérance : 11k (Radio Resource Measurement), 11v (BSS Transition Management), 11r (Fast BSS Transition).</td>
    </tr>
  </tbody>
</table>

<!-- ==================== CHAPITRE 3 ==================== -->
<div class="page-break"></div>
<h1>3. Configuration Logicielle : Quoi, Comment et Pourquoi ?</h1>

<h2>3.1 OpenWrt et <code>hostapd</code> (Le cerveau des Points d'Accès)</h2>
<p>
  <strong>OpenWrt</strong> est un système d'exploitation Linux spécialisé pour les routeurs et points d'accès Wi-Fi. On le configure proprement via des fichiers <strong>UCI</strong> (<code>/etc/config/wireless</code>, <code>network</code>, <code>firewall</code>) qui pilotent le programme <strong><code>hostapd</code></strong> (<em>Host Access Point Daemon</em>), le logiciel qui crée réellement les réseaux Wi-Fi et gère la sécurité.
</p>

<pre># Extrait clé de configuration hostapd (SSID UPL-Campus)
ssid=UPL-Campus
ieee8021x=1                      # Active le contrôle d'accès 802.1X
wpa=2                            # WPA2/WPA3 Enterprise
wpa_key_mgmt=WPA-EAP FT-EAP      # Authentification RADIUS + Fast Roaming (802.11r)
auth_server_addr=10.10.56.41     # Adresse de RADIUS-01 (Groupe 07)
dynamic_vlan=1                   # Permet à RADIUS d'assigner le VLAN (10, 20 ou 30)
ieee80211k=1                     # Active 802.11k (liste des AP voisins)
bss_transition=1                 # Active 802.11v (suggestion de bascule)
mobility_domain=a1b2             # Même identifiant sur AP-01, AP-02, AP-03 pour 802.11r</pre>

<div class="why-box">
  <div class="why-box-title">Pourquoi ces choix précis ?</div>
  <p style="margin:0;">
    • On utilise <code>dynamic_vlan=1</code> pour qu'un même SSID <code>UPL-Campus</code> envoie automatiquement un étudiant dans le <strong>VLAN 30</strong> et un enseignant dans le <strong>VLAN 20</strong> selon la réponse RADIUS.<br>
    • Sur le second SSID <code>UPL-Invites</code>, on active <code>ap_isolate=1</code> (les visiteurs ne peuvent pas se voir entre eux) et on le fixe sur le <strong>VLAN 100</strong> bloqué vers les serveurs internes par le pare-feu.
  </p>
</div>

<h2>3.2 FreeRADIUS (Le serveur d'authentification)</h2>
<p>
  <strong>FreeRADIUS</strong> reçoit les demandes des bornes Wi-Fi (déclarées dans <code>clients.conf</code> avec un secret partagé stocké hors Git dans <code>.env</code>). Il vérifie l'identité de l'utilisateur et renvoie trois attributs standards indispensables :
</p>
<ul>
  <li><code>Tunnel-Type = VLAN</code> (indique qu'on assigne un VLAN)</li>
  <li><code>Tunnel-Medium-Type = IEEE-802</code> (standard réseau Ethernet/Wi-Fi)</li>
  <li><code>Tunnel-Private-Group-Id = "30"</code> (le numéro exact du VLAN autorisé)</li>
</ul>

<h2>3.3 Docker Compose &amp; Tests Automatisés (Pourquoi un labo portable ?)</h2>
<div class="why-box">
  <div class="why-box-title">Pourquoi utiliser Docker pour notre laboratoire de test ?</div>
  <p style="margin:0;">
    Tu dois pouvoir importer ce projet et le lancer à l'identique sur <strong>n'importe quel ordinateur (Windows ou Linux)</strong>. Grâce à <strong>Docker Compose</strong>, FreeRADIUS, la PKI (certificats générés automatiquement), la passerelle VLAN et l'outil de test <code>eapol_test</code> démarrent en une seule commande sans rien casser sur ta machine.<br><br>
    <strong>Et pourquoi des tests unitaires et d'intégration ?</strong> Pour prouver automatiquement (et capturer en image) que :<br>
    1) Un étudiant valide reçoit bien <code>Access-Accept</code> + <code>VLAN 30</code>.<br>
    2) Un intrus ou mauvais mot de passe reçoit <code>Access-Reject</code>.<br>
    3) Un visiteur sur <code>VLAN 100</code> peut sortir vers Internet mais est bloqué s'il essaie de joindre les serveurs internes (<code>10.10.56.x</code>).<br>
    4) Si <code>RADIUS-01</code> tombe en panne, <code>RADIUS-02</code> prend le relais (continuité de service).
  </p>
</div>

<!-- ==================== CHAPITRE 4 ==================== -->
<div class="page-break"></div>
<h1>4. Place du Groupe 08 dans le Smart Campus UPL</h1>
<p>
  Dans le projet intégrateur, aucun groupe ne travaille seul. Voici le trajet exact d'un étudiant qui se connecte avec son téléphone et accède à ses cours sur Moodle :
</p>

<div style="margin: 18px 0; text-align:center;">
  <svg width="100%" height="230" viewBox="0 0 700 230" xmlns="http://www.w3.org/2000/svg">
    <!-- Bloc 1 : Terminal + AP (G08) -->
    <rect x="10" y="30" width="195" height="165" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="107" y="56" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">1. ACCÈS WI-FI (G08)</text>
    <text x="107" y="82" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">Client Étudiant (802.1X)</text>
    <text x="107" y="102" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">↓</text>
    <text x="107" y="122" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" font-weight="bold" fill="#065f46">AP OpenWrt + hostapd</text>
    <text x="107" y="142" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#374151">UPL-Campus (802.11k/v/r)</text>
    <text x="107" y="160" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#374151">UPL-Invites (VLAN 100 isolé)</text>

    <!-- Flèche 1 -> 2 -->
    <line x1="205" y1="112" x2="250" y2="112" stroke="#065f46" stroke-width="2"/>
    <polygon points="250,107 260,112 250,117" fill="#065f46"/>

    <!-- Bloc 2 : Contrôle & Réseau (G07, G03, G01) -->
    <rect x="260" y="30" width="195" height="165" rx="8" fill="#ffffff" stroke="#065f46" stroke-width="2"/>
    <text x="357" y="56" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">2. CONTRÔLE &amp; IP</text>
    <text x="357" y="84" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">• G07 : RADIUS-01 / 02</text>
    <text x="357" y="102" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Vérifie identité + VLAN 30)</text>
    <text x="357" y="128" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">• G03 : DHCP-01 / 02</text>
    <text x="357" y="146" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Donne IP 10.10.32.x)</text>
    <text x="357" y="172" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">• G01 : Routage VLAN</text>

    <!-- Flèche 2 -> 3 -->
    <line x1="455" y1="112" x2="500" y2="112" stroke="#065f46" stroke-width="2"/>
    <polygon points="500,107 510,112 500,117" fill="#065f46"/>

    <!-- Bloc 3 : Sécurité & Services (G06, G04, G09) -->
    <rect x="510" y="30" width="180" height="165" rx="8" fill="#ecfdf5" stroke="#065f46" stroke-width="2"/>
    <text x="600" y="56" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#065f46">3. SERVICES CAMPUS</text>
    <text x="600" y="84" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">• G06 : Pare-feu</text>
    <text x="600" y="102" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">(Bloque VLAN 100 Invités)</text>
    <text x="600" y="128" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">• G04 : DNS campus.test</text>
    <text x="600" y="154" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="9.5" fill="#1f2937">• G09 : Moodle / Web</text>
    <text x="600" y="172" text-anchor="middle" font-family="DejaVu Sans, Arial" font-size="8.5" fill="#4b5563">moodle.campus.test</text>
  </svg>
</div>

<div class="why-box">
  <div class="why-box-title">Résumé pour le Test de Réception</div>
  <p style="margin:0;">
    Si toutes ces briques communiquent ensemble, l'étudiant se connecte sur <code>UPL-Campus</code>, est validé par <code>RADIUS-01</code>, obtient une adresse IP du <code>VLAN 30</code>, résout <code>moodle.campus.test</code> et accède à ses cours — tandis qu'un visiteur sur <code>UPL-Invites</code> reste confiné dans le <code>VLAN 100</code>.
  </p>
</div>

</body>
</html>
"""

DOCS_DIR.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=HTML_CONTENT).write_pdf(str(OUTPUT_PDF))
print(f"PDF généré avec succès : {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} octets)")

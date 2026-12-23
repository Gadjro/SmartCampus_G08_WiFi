# Guide Complet du Projet — Histoire, Termes Simples, Configuration Graphique & Soutenance (A → Z)
## Smart Campus UPL · Groupe 08 : Réseau Wi-Fi et Mobilité
**Établissement :** UTT LOKO — Licence 3 Réseaux & Télécommunications (2025 – 2026)  
**Binôme :** **BROU TRACY** & **ZAO RUTH**

---

## 1. Comment lancer tout le projet en 1 clic sur Windows

Vous n'avez **aucune configuration manuelle** à taper : tout est déjà préparé et automatisé.

1. Double-cliquez simplement sur **`LANCER_PROJET_WINDOWS.bat`** à la racine du dossier.
2. Le script vérifie votre PC Windows : s'il manque **Python**, **Docker Desktop** ou **QEMU** (pour faire tourner le routeur OpenWrt), il les installe automatiquement, télécharge OpenWrt 23.05.5 et injecte toute la configuration du Groupe 08 (VLAN, Wi-Fi `UPL-Campus`, `UPL-Invites`, liaison FreeRADIUS et Pare-feu).
3. Vos **3 interfaces graphiques** s'ouvrent toutes seules dans le navigateur :
   - **Interface Graphique OpenWrt LuCI (Points d'accès & Pare-feu)** : `http://127.0.0.1:18088/cgi-bin/luci/`  
     *(Identifiant : `root` | Mot de passe : laisser vide → cliquer sur **Log in**)*
   - **Interface Graphique FreeRADIUS (Comptes 802.1X & Test VLAN)** : `http://127.0.0.1:18090/`
   - **Studio 3D & Schémas Animés du Campus UPL** : `http://127.0.0.1:18095/` *(ou le port libre affiché dans la fenêtre)*

---

## 2. Le Projet Raconté Comme une Histoire Simple (pour tout comprendre)

Imaginez une matinée normale dans le bâtiment principal de l'université (**60 mètres de long sur 35 mètres de large**, soit **2 100 m²**).

### Acte 1 — Couvrir tout le bâtiment sans angles morts ni brouillage
Dans ce bâtiment, il y a trois grandes zones séparées par d'épais murs en béton :
- À l'ouest : le **Hall d'accueil & l'Amphithéâtre**,
- Au centre : le **Laboratoire Réseaux & les salles de TD**,
- À l'est : la **Bibliothèque & l'Administration**.

Si on mettait une seule box Wi-Fi à l'entrée, le signal n'arriverait jamais jusqu'à la Bibliothèque à cause des murs en béton (qui font perdre `8 dB` chacun).  
Nous avons donc installé **3 bornes Wi-Fi 6 au plafond** : **`AP-01`**, **`AP-02`** et **`AP-03`**. Résultat : **99,91 %** du bâtiment capte un très bon signal (`≥ -67 dBm`).  
Et pour que ces 3 bornes ne se brouillent pas entre elles (comme trois stations radio qui parleraient sur la même fréquence), chacune utilise **son propre canal** :
- En **2,4 GHz** : canaux **`1`**, **`6`** et **`11`**.
- En **5 GHz** : canaux **`36`**, **`52`** et **`100`**.

### Acte 2 — Un seul nom de Wi-Fi (`UPL-Campus`), mais chacun chez soi !
À 8h00, trois personnes arrivent et se connectent au **même Wi-Fi `UPL-Campus`** :
1. **Tracy** (étudiante),
2. **Son professeur de réseaux**,
3. **La responsable administrative**.

Sur un Wi-Fi domestique classique, tout le monde partage le même mot de passe : si un étudiant le donne à un inconnu, tout le réseau est compromis, et un étudiant pourrait voir les ordinateurs de l'administration !  
Sur **`UPL-Campus`**, nous utilisons la sécurité d'entreprise **WPA2/WPA3-Enterprise (`802.1X`)** reliée au serveur **FreeRADIUS (`10.10.56.41`)** :
- Chacun entre **son propre identifiant et son propre mot de passe**.
- FreeRADIUS vérifie le compte et renvoie à la borne OpenWrt le **numéro de VLAN** de la personne :
  - **Admin** → envoyée automatiquement dans le **`VLAN 10`** (`10.10.10.0/24`),
  - **Professeur** → envoyé automatiquement dans le **`VLAN 20`** (`10.10.20.0/24`),
  - **Tracy & Ruth (Étudiantes)** → envoyées automatiquement dans le **`VLAN 30`** (`10.10.32.0/20`).
- Et si le serveur principal **`RADIUS-01`** tombe en panne ? La borne interroge automatiquement le serveur de secours **`RADIUS-02` (`10.10.56.42`)** : personne n'est bloqué !

### Acte 3 — Le visiteur externe sur `UPL-Invites` : Internet oui, université non !
À 10h00, un invité extérieur attend dans le Hall. Il n'a pas de compte universitaire : il se connecte au second réseau **`UPL-Invites`**.  
Pour protéger l'université, nous avons posé **3 barrières de sécurité** :
1. **`ap_isolate=1` (Isolate Clients)** : empêche le téléphone d'un invité de communiquer avec le PC d'un autre invité à côté de lui.
2. **`VLAN 100` (`10.10.60.0/22`)** : enferme tous les invités dans un couloir réseau complètement séparé.
3. **Pare-feu OpenWrt (`DROP 10.10.0.0/16`)** : laisse l'invité aller sur Internet, mais détruit immédiatement tout paquet qui essaierait d'entrer vers Moodle ou l'Administration.

### Acte 4 — Tracy marche de l'Amphi à la Bibliothèque en plein appel vidéo
À 11h00, Tracy est en appel vidéo avec Ruth tout en marchant sur 52 mètres de l'Amphithéâtre jusqu'à la Bibliothèque. Son téléphone doit passer de `AP-01` à `AP-02`, puis à `AP-03`.
- **Sans optimisation** : à chaque changement de borne, le téléphone met **`469 millisecondes`** à refaire toute la vérification `802.1X` → la vidéo fige et la voix coupe.
- **Avec notre trio `802.11k / 802.11v / 802.11r` (`Mobility Domain = a1b2`)** : les bornes préparent le passage à l'avance et partagent déjà la clé de sécurité. Le changement de borne ne prend plus que **`21,4 millisecondes`** → l'appel vidéo ne coupe pas une seule seconde !

---

## 3. Les Termes Techniques Expliqués Très Simplement

| Terme technique | Explication simple en 1 phrase | Valeur dans notre projet |
|---|---|---|
| **SSID** | Le nom du réseau Wi-Fi qu'on voit sur son téléphone. | `UPL-Campus` et `UPL-Invites` |
| **802.1X / WPA2-EAP** | Sécurité Wi-Fi professionnelle où chaque personne a son propre compte au lieu d'un mot de passe unique partagé. | Actif sur `UPL-Campus` |
| **FreeRADIUS** | Le serveur « vigile » qui vérifie l'identifiant/mot de passe et décide dans quel VLAN placer l'utilisateur. | Primaire `10.10.56.41`, Secours `10.10.56.42` |
| **VLAN Dynamique** | Le fait qu'un seul Wi-Fi (`UPL-Campus`) range automatiquement les Admins, Profs et Étudiants dans des réseaux séparés. | `VLAN 10` (Admin), `20` (Profs), `30` (Étudiants) |
| **Trunk 802.1Q** | Le câble réseau qui relie chaque borne Wi-Fi au switch principal en transportant plusieurs VLAN en même temps grâce à une étiquette. | Transporte les VLAN `10, 20, 30, 100` |
| **ap_isolate (`isolate=1`)** | Option qui interdit à deux invités connectés sur la même borne Wi-Fi de se voir ou de s'attaquer entre eux. | Actif sur `UPL-Invites` (`VLAN 100`) |
| **PMF (`802.11w`)** | Chiffre les messages de contrôle du Wi-Fi pour empêcher un pirate de déconnecter les étudiants à distance (attaque *Deauth*). | `ieee80211w=1` |
| **802.11k** | La borne donne au téléphone la liste des bornes voisines pour qu'il ne perde pas de temps à chercher. | `ieee80211k=1` |
| **802.11v** | Conseille poliment au téléphone de changer de borne dès que le signal devient faible. | `bss_transition=1` |
| **802.11r (Fast Transition)** | Permet de passer d'une borne à la suivante en `21,4 ms` sans retaper toute l'authentification RADIUS. | `mobility_domain=a1b2` |
| **Canaux DFS (`52` & `100`)** | Fréquences 5 GHz supplémentaires autorisées à condition que la borne écoute et laisse la priorité aux radars météo. | Utilisés sur `AP-02` et `AP-03` |
| **RSSI (`-67 dBm`)** | La force du signal Wi-Fi reçu (plus c'est proche de 0, plus c'est fort ; `-50 dBm` est excellent, `-85 dBm` est très faible). | `99,91 %` du bâtiment `≥ -67 dBm` |

---

## 4. Comment Montrer les Configurations Graphiques le Jour de la Soutenance

Lorsque `LANCER_PROJET_WINDOWS.bat` a ouvert vos 3 onglets, voici exactement quoi montrer au jury en 3 minutes :

### A. Dans le Studio 3D (`http://127.0.0.1:18095/`) — *Pour faire comprendre l'architecture immédiatement*
1. Montrez le bâtiment 3D avec ses 3 zones (**Hall/Amphi `AP-01`**, **Labo `AP-02`**, **Bibliothèque `AP-03`**) et la **Baie Serveurs** au nord.
2. Cliquez sur **Tracy** puis cliquez sur la **Bibliothèque** ou sur **`RADIUS-01`** : elle marche dans le couloir et son Wi-Fi bascule automatiquement de `AP-01` → `AP-02` → `AP-03`.
3. Cliquez sur l'onglet **Comprendre** en haut pour afficher en grand les schémas animés (Canaux, 802.1X RADIUS, Pare-feu VLAN 100, Roaming `21,4 ms`).

### B. Dans OpenWrt LuCI (`http://127.0.0.1:18088/cgi-bin/luci/`) — *Pour montrer la vraie borne configurée*
1. Connectez-vous avec `root` (sans mot de passe).
2. Allez dans **Network → Wireless** : montrez les deux points d'accès **`UPL-Campus`** et **`UPL-Invites`**.
3. Cliquez sur **Edit** en face de **`UPL-Campus`** :
   - Cliquez sur l'onglet **Wireless Security** en bas → montrez **`WPA2-EAP`**, le serveur RADIUS **`10.10.56.41`**, le port **`1812`** et la protection **`802.11w`**.
   - Cliquez sur l'onglet **WLAN roaming** → montrez **`802.11r Fast Transition`** coché et le **Mobility Domain `a1b2`**.
   - Cliquez sur **Dismiss** pour fermer sans dérégler.
4. Allez dans **Network → Firewall → Traffic Rules** : tout en bas, montrez la règle **`Block-Invites-To-Internal-Campus`** qui fait **`Drop`** de **`invites`** vers **`10.10.0.0/16`**.

### C. Dans FreeRADIUS Web Admin (`http://127.0.0.1:18090/`) — *Pour prouver le VLAN dynamique en direct*
1. Montrez le tableau des utilisateurs (Étudiants VLAN 30, Professeur VLAN 20, Admin VLAN 10).
2. En bas, testez en direct devant le professeur :
   - Compte `etudiant.tracy@campus.test` avec mot de passe `EtudiantUPL2026!` → cliquez sur **Tester l'accès** → l'écran affiche **`Access-Accept (Autorisé) | VLAN attribué : 30`**.
   - Changez pour `prof.reseaux@campus.test` avec `ProfesseurUPL2026!` → l'écran affiche **`VLAN attribué : 20`**.
   - Choisissez **`RADIUS-02 (Secours)`** dans la liste déroulante et re-testez → prouve que le serveur de secours fonctionne identiquement !

---

## 5. Plan de Présentation Orale Clé-en-Main (Répartition Brou Tracy & Zao Ruth)

- **Partie 1 — Brou Tracy (3 min) : Contexte, Couverture Radio & Mobilité**
  1. Présenter l'objectif du Groupe 08 : couvrir les `2 100 m²` (`60 m × 35 m`) du bâtiment UPL en Wi-Fi 6 sécurisé et sans coupure.
  2. Expliquer le placement des 3 bornes (`AP-01`, `AP-02`, `AP-03`) donnant **99,91 %** de couverture `≥ -67 dBm`, et le plan de fréquences sans interférence (`1 / 6 / 11` en 2,4 GHz et `36 / 52 DFS / 100 DFS` en 5 GHz).
  3. Montrer sur le **Studio 3D** le déplacement à travers le bâtiment et expliquer comment **`802.11k/v/r`** (`mobility_domain=a1b2`) réduit le temps de changement de borne de `469 ms` à **`21,4 ms`**.

- **Partie 2 — Zao Ruth (3 min) : Sécurité 802.1X, Isolation Invités & Démonstration Graphique**
  1. Montrer dans **OpenWrt LuCI** (`Network → Wireless`) comment un seul SSID **`UPL-Campus`** en `WPA2-EAP` interroge FreeRADIUS (`10.10.56.41` et secours `.42`).
  2. Faire le test en direct sur **FreeRADIUS Web GUI** (`18090`) montrant que Tracy reçoit le `VLAN 30` et l'enseignant le `VLAN 20`.
  3. Montrer dans **OpenWrt LuCI** (`Firewall → Traffic Rules`) l'isolation stricte de **`UPL-Invites` (`VLAN 100`)** grâce à `ap_isolate=1` et la règle `DROP 10.10.0.0/16`, puis conclure avec les **`12/12 tests pytest`** validés.

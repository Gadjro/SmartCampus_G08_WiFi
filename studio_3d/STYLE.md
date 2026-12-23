# STYLE.md — Direction Artistique & Architecture Motion 60 FPS
## Smart Campus UPL · Groupe 08 (UTT LOKO — Brou Tracy & Zao Ruth)

### 1. Identité Visuelle Éditoriale (Strictement 3 Couleurs Douces)
Zéro dark-mode néon, zéro dégradé IA fluo, zéro emoji, zéro capture figée.
- **Ivoire Minéral & Craie Architecturale** :
  - Fond studio : `#F7F9F8`
  - Cartes & maquette 3D : `#FFFFFF` (`MeshStandardMaterial`, roughness `0.85`, metalness `0.04`)
  - Bordures fines : `rgba(6, 95, 70, 0.13)`
  - Ombres douces : `0 14px 36px rgba(15, 23, 42, 0.06)`
- **Ardoise Technique Profonde** :
  - Titres, murs structurants, tracés vectoriels : `#0F172A`
  - Légendes secondaires, cotes architecturales : `#475569`
- **Émeraude UTT LOKO Doux & Sauge** :
  - Accent unique (ondes actives, faisceau Tracy, `Access-Accept`, curseur "Bon Chemin") : `#065F46` & `#10B981`
  - Halos translucides : `#ECFDF5` (10–18 % opacité)
- **Nuance Pédagogique Unique (Blocage / Erreur)** :
  - Ambre doux `#D97706` sur crème `#FEF3C7` exclusivement pour `DROP`, `Access-Reject` ou erreur guidée.

### 2. Les 5 Styles Visuels R&T
1. **Maquette Architecturale 3D Vivante** : Three.js PBR mat, `fov: 32°`, `PCFSoftShadowMap`, grille métrique 5 m, murs béton `-8 dB` / cloisons vitrées `-4 dB`, baie serveurs nord en coupe.
2. **Topographie RF & Ondes Respirantes** : anneaux concentriques subtils, seuil `-67 dBm`, ruban courbe SNR reliant Tracy à sa borne active.
3. **Chronogramme Motion & Gélules de Paquets** : paquets nommés sur rails Bézier avec `easeOutExpo`.
4. **UI Deconstruction** : OpenWrt 23.05.5 LuCI et `hostapd.conf` 100 % vectoriels animés en cascade (`stagger 90 ms`).
5. **Typographie Cinétique & Chiffres Tabulaires** : `Plus Jakarta Sans` (800) + `JetBrains Mono` (`tabular-nums`).

### 3. Lois Physiques 60 FPS
- Zéro mouvement linéaire : `easeOutExpo`, `easeOutCubic`, `easeInOutCubic`, `spring`, `stagger`.
- Transitions par masques (`0.85 s`) avec liseré `#065F46` 2 px.
- Fonction pure `renderAt(t)` déterministe via `mulberry32(seed)`.
- Budget frame strict : `< 16.6 ms/frame`, `devicePixelRatio <= 2`, vecteurs pré-alloués.

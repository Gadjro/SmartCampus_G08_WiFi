// Navigation dans le bâtiment : zones praticables, murs, porte de la baie et points d'intérêt.
import { clamp } from '../lib/ease.js';

export const BAY_Z = 9.6; // cloison vitrée entre les salles et la baie serveurs (nord)
export const DOOR = { x0: 28, x1: 32 }; // porte vitrée vers la baie
export const WALLS_X = [20, 40]; // murs béton intérieurs
export const CORRIDOR = { z0: 16.1, z1: 21.9 }; // passage ouvert dans les murs béton
const CORRIDOR_Z = 19;
const DOOR_BAY = { x: 30, z: 8.2 };
const DOOR_ROOM = { x: 30, z: 11.0 };

export const POIS = [
  { id: 'hall', kind: 'zone', label: 'Hall & Amphi', stand: { x: 9, z: 24 }, title: 'Hall & Amphithéâtre', text: 'Zone ouest couverte par AP-01. Les visiteurs y utilisent UPL-Invites (VLAN 100), isolé du reste du campus.', topic: 'vlan100' },
  { id: 'labo', kind: 'zone', label: 'Labo R&T', stand: { x: 29, z: 24 }, title: 'Labo R&T & salles de TD', text: 'Zone centrale couverte par AP-02. Les enseignants y reçoivent automatiquement le VLAN 20.', topic: 'radius' },
  { id: 'biblio', kind: 'zone', label: 'Bibliothèque', stand: { x: 50, z: 24 }, title: 'Bibliothèque & Administration', text: 'Zone est couverte par AP-03. Le personnel administratif reçoit le VLAN 10.', topic: 'coverage' },
  { id: 'AP-01', kind: 'ap', label: 'Borne AP-01', stand: { x: 11, z: 19.4 }, title: 'Borne Wi-Fi AP-01', text: 'Fixée au plafond du Hall. Canal 1 en 2,4 GHz et canal 36 en 5 GHz.', topic: 'spectrum' },
  { id: 'AP-02', kind: 'ap', label: 'Borne AP-02', stand: { x: 31, z: 19.8 }, title: 'Borne Wi-Fi AP-02', text: 'Au centre du bâtiment. Canal 6 en 2,4 GHz et canal 52 (DFS) en 5 GHz.', topic: 'spectrum' },
  { id: 'AP-03', kind: 'ap', label: 'Borne AP-03', stand: { x: 49.5, z: 19.4 }, title: 'Borne Wi-Fi AP-03', text: 'Côté Bibliothèque. Canal 11 en 2,4 GHz et canal 100 (DFS) en 5 GHz.', topic: 'spectrum' },
  { id: 'SW-G01', kind: 'rack', label: 'Switch cœur', stand: { x: 18, z: 6.6 }, title: 'Switch cœur (Groupe 01)', text: 'Reçoit les trois bornes par un lien Trunk 802.1Q qui transporte les VLAN 10, 20, 30 et 100.', topic: 'ecosystem' },
  { id: 'RADIUS-01', kind: 'rack', label: 'RADIUS-01', stand: { x: 24, z: 6.6 }, title: 'RADIUS-01 · 10.10.56.41', text: 'Serveur FreeRADIUS principal : il vérifie l’identité de chaque utilisateur et lui attribue son VLAN.', topic: 'radius' },
  { id: 'RADIUS-02', kind: 'rack', label: 'RADIUS-02', stand: { x: 30, z: 6.6 }, title: 'RADIUS-02 · 10.10.56.42', text: 'Serveur de secours : il prend le relais automatiquement si RADIUS-01 tombe en panne.', topic: 'radius' },
  { id: 'DHCP-G03', kind: 'rack', label: 'DHCP / DNS', stand: { x: 36, z: 6.6 }, title: 'DHCP / DNS (Groupe 03)', text: 'Donne une adresse IP dans le bon VLAN, juste après l’authentification.', topic: 'ecosystem' },
  { id: 'FW-G06', kind: 'rack', label: 'Pare-feu', stand: { x: 42, z: 6.6 }, title: 'Pare-feu (Groupe 06)', text: 'Applique la règle DROP : le réseau invités ne peut jamais atteindre 10.10.0.0/16.', topic: 'vlan100' },
  { id: 'MOODLE', kind: 'rack', label: 'Moodle', stand: { x: 48, z: 6.6 }, title: 'Moodle · 10.10.56.51', text: 'Plateforme de cours, accessible depuis les VLAN du campus mais pas depuis le réseau invités.', topic: 'vlan100' },
];

export const POI_GROUPS = [
  { kind: 'zone', title: 'Espaces' },
  { kind: 'ap', title: 'Bornes Wi-Fi' },
  { kind: 'rack', title: 'Baie serveurs' },
];

export const inBay = (p) => p.z < BAY_Z;
const sectionOf = (x) => (x < WALLS_X[0] ? 0 : x < WALLS_X[1] ? 1 : 2);

export function clampToWalkable(p) {
  let x = clamp(p.x, 1.6, 58.4);
  let z = p.z < BAY_Z ? clamp(p.z, 5.4, 8.8) : clamp(p.z, 10.6, 32.6);
  if (z >= BAY_Z && (z < CORRIDOR.z0 || z > CORRIDOR.z1)) {
    for (const wx of WALLS_X) {
      if (Math.abs(x - wx) < 0.8) x = x < wx ? wx - 0.8 : wx + 0.8;
    }
  }
  return { x, z };
}

// Déplacement libre au clavier : bloque la traversée des murs et de la cloison vitrée.
export function canMove(from, to) {
  if (to.x < 1.4 || to.x > 58.6 || to.z < 5.2 || to.z > 32.8) return false;
  const crossesGlass = (from.z - BAY_Z) * (to.z - BAY_Z) <= 0 || Math.abs(to.z - BAY_Z) < 0.45;
  if (crossesGlass && (to.x < DOOR.x0 + 0.4 || to.x > DOOR.x1 - 0.4)) return false;
  if (to.z > BAY_Z + 0.1) {
    for (const wx of WALLS_X) {
      const touches = Math.abs(to.x - wx) < 0.45 || (from.x - wx) * (to.x - wx) < 0;
      if (touches && (to.z < CORRIDOR.z0 || to.z > CORRIDOR.z1)) return false;
    }
  }
  return true;
}

// Itinéraire réaliste : couloir central pour changer de zone, porte vitrée pour la baie.
export function planPath(from, to) {
  const pts = [];
  let cur = { x: from.x, z: from.z };
  const push = (p) => {
    if (Math.hypot(p.x - cur.x, p.z - cur.z) > 0.15) {
      pts.push({ x: p.x, z: p.z });
      cur = { x: p.x, z: p.z };
    }
  };

  const fromBay = inBay(cur);
  const toBay = inBay(to);
  if (fromBay && toBay) {
    push(to);
    return pts;
  }
  if (fromBay) {
    push(DOOR_BAY);
    push(DOOR_ROOM);
  }
  const goal = toBay ? DOOR_ROOM : to;
  if (sectionOf(cur.x) !== sectionOf(goal.x)) {
    push({ x: cur.x, z: CORRIDOR_Z });
    push({ x: goal.x, z: CORRIDOR_Z });
  }
  push(goal);
  if (toBay) {
    push(DOOR_BAY);
    push(to);
  }
  return pts;
}

export function nearestPoi(p, maxDist = 2.2) {
  let best = null;
  let bestD = maxDist;
  for (const poi of POIS) {
    const d = Math.hypot(poi.stand.x - p.x, poi.stand.z - p.z);
    if (d < bestD) {
      bestD = d;
      best = poi;
    }
  }
  return best;
}

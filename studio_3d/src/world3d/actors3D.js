import * as THREE from 'three';

const SKIN = 0x6b4226;
const HAIR = 0x1c1410;

const mat = (color, roughness = 0.6) => new THREE.MeshStandardMaterial({ color, roughness, metalness: 0.02 });

// Personnage 3D articulé (jambes, bras, tête) avec marche animée et suivi d'itinéraire.
export class Actor {
  constructor({ id, name, role, color, shirt, pants, hairStyle = 'short', x, z, interactive = false }) {
    this.id = id;
    this.name = name;
    this.role = role;
    this.color = color;
    this.path = [];
    this.destPoi = null;
    this.speed = 3.4;
    this.heading = 0;
    this.targetHeading = 0;
    this.phase = 0;
    this.walkAmt = 0;
    this.lastX = x;
    this.lastZ = z;
    this.selected = false;

    this.group = new THREE.Group();
    this.group.position.set(x, 0, z);

    const rig = new THREE.Group();
    rig.scale.setScalar(1.25);
    this.group.add(rig);
    this.body = new THREE.Group();
    rig.add(this.body);

    const shirtM = mat(shirt, 0.7);
    const pantsM = mat(pants, 0.75);
    const skinM = mat(SKIN, 0.55);
    const hairM = mat(HAIR, 0.85);
    const shoeM = mat(0x1e293b, 0.6);

    const limb = (m, r, len, px, py) => {
      const pivot = new THREE.Group();
      pivot.position.set(px, py, 0);
      const mesh = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 4, 10), m);
      mesh.position.y = -(len / 2 + r * 0.6);
      mesh.castShadow = true;
      pivot.add(mesh);
      return pivot;
    };

    this.legL = limb(pantsM, 0.085, 0.58, -0.12, 0.88);
    this.legR = limb(pantsM, 0.085, 0.58, 0.12, 0.88);
    for (const leg of [this.legL, this.legR]) {
      const shoe = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.08, 0.26), shoeM);
      shoe.position.set(0, -0.84, 0.05);
      shoe.castShadow = true;
      leg.add(shoe);
    }
    this.body.add(this.legL, this.legR);

    const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.4, 6, 14), shirtM);
    torso.position.y = 1.27;
    torso.scale.z = 0.75;
    torso.castShadow = true;
    this.body.add(torso);

    this.armL = limb(shirtM, 0.062, 0.48, -0.29, 1.5);
    this.armR = limb(shirtM, 0.062, 0.48, 0.29, 1.5);
    this.body.add(this.armL, this.armR);

    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.12, 10), skinM);
    neck.position.y = 1.66;
    this.body.add(neck);

    const head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 22, 18), skinM);
    head.position.y = 1.84;
    head.castShadow = true;
    this.body.add(head);

    const eyeM = new THREE.MeshBasicMaterial({ color: 0x0f172a });
    for (const ex of [-0.055, 0.055]) {
      const eye = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 8), eyeM);
      eye.position.set(ex, 1.86, 0.148);
      this.body.add(eye);
    }

    const hair = new THREE.Mesh(new THREE.SphereGeometry(0.172, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.55), hairM);
    hair.position.set(0, 1.85, -0.01);
    hair.rotation.x = -0.28;
    this.body.add(hair);
    if (hairStyle === 'puff') {
      const puff = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), hairM);
      puff.position.set(0, 1.9, -0.17);
      this.body.add(puff);
    } else if (hairStyle === 'bun') {
      const bun = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), hairM);
      bun.position.set(0, 2.03, -0.05);
      this.body.add(bun);
    }

    // Halo de sélection au sol
    this.halo = new THREE.Mesh(
      new THREE.CircleGeometry(0.95, 40),
      new THREE.MeshBasicMaterial({ color: 0xecfdf5, transparent: true, opacity: 0.75, depthWrite: false })
    );
    this.halo.rotation.x = -Math.PI / 2;
    this.halo.position.y = 0.025;
    this.ring = new THREE.Mesh(
      new THREE.RingGeometry(0.72, 0.86, 48),
      new THREE.MeshBasicMaterial({ color: 0x10b981, transparent: true, opacity: 0.9, depthWrite: false })
    );
    this.ring.rotation.x = -Math.PI / 2;
    this.ring.position.y = 0.03;
    this.group.add(this.halo, this.ring);
    this.setSelected(false);

    if (interactive) {
      this.group.traverse((o) => {
        o.userData.actorId = id;
      });
    }
  }

  get x() {
    return this.group.position.x;
  }
  get z() {
    return this.group.position.z;
  }
  pos2d() {
    return { x: this.x, z: this.z };
  }
  setPos(x, z) {
    this.group.position.x = x;
    this.group.position.z = z;
  }
  setPath(points, poiId = null) {
    this.path = points;
    this.destPoi = poiId;
  }
  stop() {
    this.path = [];
    this.destPoi = null;
  }
  isWalking() {
    return this.path.length > 0;
  }
  finalTarget() {
    return this.path.length ? this.path[this.path.length - 1] : this.pos2d();
  }
  setSelected(on) {
    this.selected = on;
    this.halo.visible = on;
    this.ring.visible = on;
  }

  // Avance le long de l'itinéraire. Renvoie true à l'instant de l'arrivée.
  update(dt) {
    if (!this.path.length) return false;
    let remaining = this.speed * dt;
    while (remaining > 0 && this.path.length) {
      const t = this.path[0];
      const dx = t.x - this.x;
      const dz = t.z - this.z;
      const d = Math.hypot(dx, dz);
      if (d <= remaining) {
        this.setPos(t.x, t.z);
        remaining -= d;
        this.path.shift();
      } else {
        this.setPos(this.x + (dx / d) * remaining, this.z + (dz / d) * remaining);
        remaining = 0;
      }
    }
    return this.path.length === 0;
  }

  // Animation de marche déduite du déplacement réel (itinéraire, clavier ou film).
  animate(dt, clock) {
    const dx = this.x - this.lastX;
    const dz = this.z - this.lastZ;
    const spd = Math.hypot(dx, dz) / Math.max(dt, 1e-4);
    const moving = spd > 0.25 && spd < 25;
    if (moving) this.targetHeading = Math.atan2(dx, dz);

    let d = this.targetHeading - this.heading;
    d = Math.atan2(Math.sin(d), Math.cos(d));
    this.heading += d * Math.min(1, dt * 10);
    this.group.rotation.y = this.heading;

    this.walkAmt += ((moving ? 1 : 0) - this.walkAmt) * Math.min(1, dt * 8);
    if (moving) this.phase += dt * Math.min(spd, 4.5) * 3.0;
    const s = Math.sin(this.phase) * 0.6 * this.walkAmt;
    this.legL.rotation.x = s;
    this.legR.rotation.x = -s;
    this.armL.rotation.x = -s * 0.75;
    this.armR.rotation.x = s * 0.75;
    this.body.position.y = Math.abs(Math.cos(this.phase)) * 0.045 * this.walkAmt;

    if (this.selected) {
      const k = 1 + 0.06 * Math.sin(clock * 4);
      this.ring.scale.setScalar(k);
    }
    this.lastX = this.x;
    this.lastZ = this.z;
  }
}

export function createActorsSystem(scene) {
  const tracy = new Actor({ id: 'tracy', name: 'Tracy', role: 'Étudiante · VLAN 30', color: '#065F46', shirt: 0x065f46, pants: 0x1e293b, hairStyle: 'puff', x: 9, z: 19, interactive: true });
  const ruth = new Actor({ id: 'ruth', name: 'Ruth', role: 'Étudiante · VLAN 30', color: '#0F172A', shirt: 0x0f172a, pants: 0x475569, hairStyle: 'bun', x: 31, z: 22, interactive: true });
  const prof = new Actor({ id: 'prof', name: 'Professeur', role: 'Enseignant · VLAN 20', color: '#475569', shirt: 0x94a3b8, pants: 0x334155, x: 26, z: 27 });
  const visitor = new Actor({ id: 'visitor', name: 'Visiteur', role: 'Invité · VLAN 100', color: '#94A3B8', shirt: 0xe2e8f0, pants: 0x64748b, x: 7, z: 28 });
  const all = [tracy, ruth, prof, visitor];
  for (const a of all) scene.add(a.group);

  const tmp = new THREE.Vector3();
  return {
    tracy,
    ruth,
    prof,
    visitor,
    all,
    projectToScreen(actor, camera, width, height) {
      tmp.set(actor.x, 2.9, actor.z).project(camera);
      return {
        x: (tmp.x * 0.5 + 0.5) * width,
        y: (-tmp.y * 0.5 + 0.5) * height,
        visible: tmp.z < 1,
      };
    },
  };
}

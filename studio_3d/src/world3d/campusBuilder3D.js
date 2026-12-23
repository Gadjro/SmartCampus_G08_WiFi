import * as THREE from 'three';
import { ACCESS_POINTS } from './rfPhysics.js';

function floorLabel(title, subtitle, width, height) {
  const canvas = document.createElement('canvas');
  canvas.width = 768;
  canvas.height = 176;
  const ctx = canvas.getContext('2d');
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#0F172A';
  ctx.font = '800 46px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText(title, canvas.width / 2, subtitle ? 62 : 88);
  if (subtitle) {
    ctx.fillStyle = '#065F46';
    ctx.font = '700 32px "JetBrains Mono", monospace';
    ctx.fillText(subtitle, canvas.width / 2, 124);
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.anisotropy = 4;
  tex.colorSpace = THREE.SRGBColorSpace;
  const mesh = new THREE.Mesh(
    new THREE.PlaneGeometry(width, height),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })
  );
  mesh.rotation.x = -Math.PI / 2;
  return mesh;
}

export function buildCampus3D(scene) {
  const root = new THREE.Group();
  scene.add(root);
  const floorMeshes = [];
  const poiMeshes = [];

  const hemi = new THREE.HemisphereLight(0xffffff, 0xeef2f6, 2.05);
  hemi.position.set(30, 40, 17.5);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfffef9, 1.85);
  sun.position.set(42, 48, 36);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { near: 10, far: 130, left: -40, right: 40, top: 32, bottom: -32 });
  sun.shadow.bias = -0.0005;
  sun.target.position.set(30, 0, 17.5);
  scene.add(sun, sun.target);

  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(240, 240),
    new THREE.MeshStandardMaterial({ color: 0xf7f9f8, roughness: 0.95 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(30, -0.18, 17.5);
  ground.receiveShadow = true;
  root.add(ground);

  const slab = new THREE.Mesh(
    new THREE.BoxGeometry(60, 0.3, 35),
    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.86, metalness: 0.04 })
  );
  slab.position.set(30, -0.15, 17.5);
  slab.receiveShadow = true;
  slab.userData.floor = true;
  root.add(slab);
  floorMeshes.push(slab);

  const gridPts = [];
  for (let x = 0; x <= 60; x += 5) gridPts.push(x, 0.02, 0, x, 0.02, 35);
  for (let z = 0; z <= 35; z += 5) gridPts.push(0, 0.02, z, 60, 0.02, z);
  const gridGeo = new THREE.BufferGeometry();
  gridGeo.setAttribute('position', new THREE.Float32BufferAttribute(gridPts, 3));
  root.add(new THREE.LineSegments(gridGeo, new THREE.LineBasicMaterial({ color: 0x065f46, transparent: true, opacity: 0.07 })));

  // Zones (sol teinté + nom au sol bien dégagé de la barre du bas)
  const zones = [
    { x: 10, tint: 0xf4f7f6, title: 'HALL & AMPHI', sub: 'AP-01' },
    { x: 30, tint: 0xedf7f3, title: 'LABO R&T', sub: 'AP-02' },
    { x: 50, tint: 0xf4f7f6, title: 'BIBLIOTHÈQUE', sub: 'AP-03' },
  ];
  for (const z of zones) {
    const pad = new THREE.Mesh(
      new THREE.PlaneGeometry(19.4, 24.4),
      new THREE.MeshStandardMaterial({ color: z.tint, roughness: 0.92 })
    );
    pad.rotation.x = -Math.PI / 2;
    pad.position.set(z.x, 0.01, 22);
    pad.receiveShadow = true;
    pad.userData.floor = true;
    root.add(pad);
    floorMeshes.push(pad);

    const lbl = floorLabel(z.title, z.sub, 12.5, 2.85);
    lbl.position.set(z.x, 0.04, 29.4);
    root.add(lbl);
  }

  const bayLbl = floorLabel('BAIE SERVEURS', 'Cœur du réseau', 12, 2.7);
  bayLbl.position.set(8.5, 0.04, 5.6);
  root.add(bayLbl);

  // Murs
  const wallMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.85, metalness: 0.04 });
  const concreteMat = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.82, transparent: true, opacity: 0.7 });
  const glassMat = new THREE.MeshStandardMaterial({ color: 0xd1fae5, roughness: 0.25, metalness: 0.1, transparent: true, opacity: 0.3 });
  const postMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.5 });

  const wall = (x, y, z, w, h, d, m) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    root.add(mesh);
    return mesh;
  };

  wall(30, 1.3, 0.15, 60, 2.6, 0.3, wallMat);
  wall(30, 0.35, 34.85, 60, 0.7, 0.3, wallMat);
  wall(0.15, 1.3, 17.5, 0.3, 2.6, 35, wallMat);
  wall(59.85, 1.3, 17.5, 0.3, 2.6, 35, wallMat);

  // Murs béton (-8 dB) avec passage central (couloir z 15.7 → 22.3)
  wall(20, 1.25, 12.6, 0.35, 2.5, 6.2, concreteMat);
  wall(20, 1.25, 27.6, 0.35, 2.5, 10.6, concreteMat);
  wall(40, 1.25, 12.6, 0.35, 2.5, 6.2, concreteMat);
  wall(40, 1.25, 27.6, 0.35, 2.5, 10.6, concreteMat);

  // Cloison vitrée (-4 dB) avec porte x 28 → 32 vers la baie
  wall(14.15, 1.15, 9.6, 27.7, 2.3, 0.14, glassMat);
  wall(45.85, 1.15, 9.6, 27.7, 2.3, 0.14, glassMat);
  wall(28, 1.15, 9.6, 0.16, 2.3, 0.2, postMat);
  wall(32, 1.15, 9.6, 0.16, 2.3, 0.2, postMat);

  // Mobilier épuré
  const desks = [
    [6, 13.5], [13, 13.5], [25, 13.5], [35, 13.5], [46, 13.5], [53, 13.5],
    [25, 26], [35, 26], [46, 26], [53, 26],
  ];
  const deskMesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(3.4, 0.72, 1.15),
    new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.85 }),
    desks.length
  );
  deskMesh.castShadow = true;
  deskMesh.receiveShadow = true;
  const dummy = new THREE.Object3D();
  desks.forEach(([x, z], i) => {
    dummy.position.set(x, 0.36, z);
    dummy.updateMatrix();
    deskMesh.setMatrixAt(i, dummy.matrix);
  });
  root.add(deskMesh);

  // Baie serveurs
  const racks = [
    { id: 'SW-G01', x: 18, name: 'SWITCH', sub: 'G01' },
    { id: 'RADIUS-01', x: 24, name: 'RADIUS-01', sub: '.56.41' },
    { id: 'RADIUS-02', x: 30, name: 'RADIUS-02', sub: '.56.42' },
    { id: 'DHCP-G03', x: 36, name: 'DHCP', sub: 'G03' },
    { id: 'FW-G06', x: 42, name: 'PARE-FEU', sub: 'G06' },
    { id: 'MOODLE', x: 48, name: 'MOODLE', sub: '.56.51' },
  ];
  const rackMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.55, metalness: 0.22 });
  const rackMeshes = {};
  for (const r of racks) {
    const grp = new THREE.Group();
    grp.position.set(r.x, 0, 3.6);
    const body = new THREE.Mesh(new THREE.BoxGeometry(2.1, 2.2, 1.4), rackMat);
    body.position.y = 1.1;
    body.castShadow = true;
    grp.add(body);
    const ledMat = new THREE.MeshBasicMaterial({ color: 0x10b981 });
    const led = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.16, 0.08), ledMat);
    led.position.set(0, 1.85, 0.72);
    grp.add(led);
    grp.traverse((o) => {
      o.userData.poi = r.id;
    });
    root.add(grp);
    poiMeshes.push(grp);
    rackMeshes[r.id] = { group: grp, ledMat };

    const lbl = floorLabel(r.name, r.sub, 5.8, 1.5);
    lbl.position.set(r.x, 0.04, 5.55);
    root.add(lbl);
  }

  // Bornes Wi-Fi au plafond + câbles Trunk vers le switch
  const apObjects = {};
  const apMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35, metalness: 0.1 });
  const trunkMat = new THREE.LineBasicMaterial({ color: 0x065f46, transparent: true, opacity: 0.35 });
  for (const ap of ACCESS_POINTS) {
    const grp = new THREE.Group();
    grp.position.set(ap.x, ap.y, ap.z);
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.1, 0.28, 32), apMat);
    disc.castShadow = true;
    grp.add(disc);
    const ringMat = new THREE.MeshBasicMaterial({ color: 0x10b981 });
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.65, 0.07, 12, 32), ringMat);
    ring.rotation.x = Math.PI / 2;
    ring.position.y = -0.15;
    grp.add(ring);
    grp.traverse((o) => {
      o.userData.poi = ap.id;
    });
    root.add(grp);
    poiMeshes.push(grp);

    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(ap.x, ap.y + 0.1, ap.z),
      new THREE.Vector3(ap.x, ap.y + 0.2, 3.6),
      new THREE.Vector3(18, 2.2, 3.6),
    ]);
    root.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(curve.getPoints(20)), trunkMat));
    apObjects[ap.id] = { group: grp, ringMat };
  }

  return { root, apObjects, rackMeshes, floorMeshes, poiMeshes };
}

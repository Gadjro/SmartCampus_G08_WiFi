import * as THREE from 'three';
import { ACCESS_POINTS } from './rfPhysics.js';

const VERT = `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const FRAG = `
  uniform float uTime;
  uniform vec3 uColor;
  uniform float uOpacity;
  uniform float uActive;
  varying vec2 vUv;

  void main() {
    vec2 centered = vUv - 0.5;
    float d = length(centered) * 2.0;
    if (d > 1.0) discard;

    // Halo très doux ; seule la borne active montre une onde et son contour -67 dBm
    float softFill = smoothstep(1.0, 0.0, d) * (0.03 + uActive * 0.07);
    float wave = fract(d * 1.6 - uTime * 0.35);
    float ring = smoothstep(0.035, 0.0, abs(wave - 0.5)) * (1.0 - d) * uActive * 0.28;
    float contour = smoothstep(0.012, 0.0, abs(d - 0.88)) * (0.05 + uActive * 0.22);

    float alpha = (softFill + ring + contour) * uOpacity;
    gl_FragColor = vec4(uColor, alpha);
  }
`;

export function createRfWaveSystem(scene) {
  const halos = {};
  const planeGeo = new THREE.PlaneGeometry(29, 29);

  for (const ap of ACCESS_POINTS) {
    const mat = new THREE.ShaderMaterial({
      vertexShader: VERT,
      fragmentShader: FRAG,
      transparent: true,
      depthWrite: false,
      uniforms: {
        uTime: { value: 0 },
        uColor: { value: new THREE.Color(0x065f46) },
        uOpacity: { value: 0.9 },
        uActive: { value: 0 },
      },
    });
    const mesh = new THREE.Mesh(planeGeo, mat);
    mesh.rotation.x = -Math.PI / 2;
    mesh.position.set(ap.x, 0.06, ap.z);
    scene.add(mesh);
    halos[ap.id] = { mesh, mat };
  }

  // Curved SNR active beam connecting Tracy to her current AP (zero allocation in loop)
  const beamSegments = 28;
  const beamPositions = new Float32Array((beamSegments + 1) * 3);
  const beamGeo = new THREE.BufferGeometry();
  beamGeo.setAttribute('position', new THREE.BufferAttribute(beamPositions, 3));
  const beamMat = new THREE.LineBasicMaterial({
    color: 0x065f46,
    transparent: true,
    opacity: 0.85,
  });
  const beamLine = new THREE.Line(beamGeo, beamMat);
  scene.add(beamLine);

  // Travelling pulse bead along Tracy's active Wi-Fi beam
  const pulseDot = new THREE.Mesh(
    new THREE.SphereGeometry(0.24, 16, 16),
    new THREE.MeshBasicMaterial({ color: 0x10b981 })
  );
  scene.add(pulseDot);

  // Guest DROP particle arc (Hall visitor -> Firewall)
  const guestDot = new THREE.Mesh(
    new THREE.SphereGeometry(0.24, 16, 16),
    new THREE.MeshBasicMaterial({ color: 0xd97706 })
  );
  guestDot.visible = false;
  scene.add(guestDot);

  return {
    halos,
    beamLine,
    beamPositions,
    beamGeo,
    beamMat,
    pulseDot,
    guestDot,
    update(time, activeApId, tracyPos, config, guestBlockedFlash = 0) {
      const isInterfering = config.channels24 !== '1-6-11';
      for (const ap of ACCESS_POINTS) {
        const h = halos[ap.id];
        const isActive = ap.id === activeApId;
        h.mat.uniforms.uTime.value = time;
        h.mat.uniforms.uActive.value = isActive ? 1.0 : 0.0;
        h.mat.uniforms.uColor.value.setHex(isInterfering ? 0xd97706 : 0x10b981);
      }

      const ap = ACCESS_POINTS.find((a) => a.id === activeApId) || ACCESS_POINTS[0];
      const x0 = tracyPos.x;
      const y0 = 1.65;
      const z0 = tracyPos.z;
      const x1 = ap.x;
      const y1 = ap.y - 0.15;
      const z1 = ap.z;
      const mx = (x0 + x1) * 0.5;
      const my = Math.max(y0, y1) + 1.4;
      const mz = (z0 + z1) * 0.5;

      for (let i = 0; i <= beamSegments; i++) {
        const u = i / beamSegments;
        const inv = 1 - u;
        beamPositions[i * 3] = inv * inv * x0 + 2 * inv * u * mx + u * u * x1;
        beamPositions[i * 3 + 1] = inv * inv * y0 + 2 * inv * u * my + u * u * y1;
        beamPositions[i * 3 + 2] = inv * inv * z0 + 2 * inv * u * mz + u * u * z1;
      }
      beamGeo.attributes.position.needsUpdate = true;
      beamMat.color.setHex(isInterfering ? 0xd97706 : 0x065f46);

      const pu = (time * 1.35) % 1;
      const pinv = 1 - pu;
      pulseDot.position.set(
        pinv * pinv * x0 + 2 * pinv * pu * mx + pu * pu * x1,
        pinv * pinv * y0 + 2 * pinv * pu * my + pu * pu * y1,
        pinv * pinv * z0 + 2 * pinv * pu * mz + pu * pu * z1
      );

      if (guestBlockedFlash > 0) {
        guestDot.visible = true;
        const gu = 1 - guestBlockedFlash;
        guestDot.position.set(
          8.5 + (42 - 8.5) * Math.min(0.65, gu),
          1.7 + Math.sin(gu * Math.PI) * 2.2,
          28.5 + (4.5 - 28.5) * Math.min(0.65, gu)
        );
      } else {
        guestDot.visible = false;
      }
    },
  };
}

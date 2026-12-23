import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { clamp, easeInOutCubic, lerp } from './lib/ease.js';
import { buildCampus3D } from './world3d/campusBuilder3D.js';
import { createRfWaveSystem } from './world3d/rfWaveShaders.js';
import { createActorsSystem } from './world3d/actors3D.js';
import { ACCESS_POINTS, RoamingEngine } from './world3d/rfPhysics.js';
import { POIS, POI_GROUPS, canMove, clampToWalkable, nearestPoi, planPath } from './world3d/navigation.js';
import { MotionExplainerStage } from './motionExplainer/explainerStage.js';
import { StudioAudioMixer } from './audio/mixer.js';
import { VoiceNarrator } from './audio/fallbackSpeech.js';
import { SmartPathGuide } from './pedagogy/smartPathGuide.js';
import { askGeminiCoach } from './pedagogy/geminiCoachClient.js';
import { TOPICS } from './pedagogy/topics.js';

const $ = (id) => document.getElementById(id);
const storyboard = await fetch('./storyboard.json').then((r) => r.json());

// Les étiquettes au sol sont dessinées sur canvas : on attend les polices (max 1,5 s).
try {
  await Promise.race([
    Promise.all([
      document.fonts.load('800 46px "Plus Jakarta Sans"'),
      document.fonts.load('700 32px "JetBrains Mono"'),
    ]),
    new Promise((r) => setTimeout(r, 1500)),
  ]);
} catch {
  /* polices système en secours */
}

const defaultConfig = () => ({
  channels24: '1-6-11',
  roamingKvr: true,
  dynamicVlan: true,
  apIsolate: true,
  firewallRule: 'DROP',
  radiusPrimaryUp: true,
});

/* =========================================================
   Scène 3D
   ========================================================= */
const view3d = $('view3d');
const canvas3d = $('canvas3d');
const renderer = new THREE.WebGLRenderer({ canvas: canvas3d, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf7f9f8);
const camera = new THREE.PerspectiveCamera(32, 16 / 9, 0.5, 260);
const HOME_POS = new THREE.Vector3(30, 44, 58);
const HOME_TARGET = new THREE.Vector3(30, 0.2, 19.2);
camera.position.copy(HOME_POS);

const controls = new OrbitControls(camera, canvas3d);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.45;
controls.minDistance = 14;
controls.maxDistance = 95;
controls.target.copy(HOME_TARGET);

const campus = buildCampus3D(scene);
const rfWaves = createRfWaveSystem(scene);
const actors = createActorsSystem(scene);
const { tracy, ruth } = actors;
const walkers = { tracy, ruth };

const marker = (() => {
  const mesh = new THREE.Mesh(
    new THREE.RingGeometry(0.4, 0.58, 40),
    new THREE.MeshBasicMaterial({ color: 0x10b981, transparent: true, opacity: 0, depthWrite: false })
  );
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = 0.05;
  scene.add(mesh);
  let alpha = 0;
  let active = false;
  return {
    show(p) {
      mesh.position.x = p.x;
      mesh.position.z = p.z;
      active = true;
    },
    hide() {
      active = false;
    },
    update(dt, clock) {
      alpha += ((active ? 0.9 : 0) - alpha) * Math.min(1, dt * 8);
      mesh.material.opacity = alpha;
      mesh.scale.setScalar(1 + 0.18 * Math.sin(clock * 5));
    },
  };
})();

function resize3D() {
  const r = view3d.getBoundingClientRect();
  if (r.width < 10 || r.height < 10) return;
  renderer.setSize(r.width, r.height, false);
  camera.aspect = r.width / r.height;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize3D).observe(view3d);

/* =========================================================
   État
   ========================================================= */
const state = {
  view: 'batiment',
  selectedId: 'tracy',
  audio: false,
  playing: false,
  filmTime: 0,
  clock: 0,
  guestFlash: 0,
  lastSceneId: -1,
  topicIdx: 0,
  camTween: false,
};
const liveConfig = defaultConfig();
const rfEngines = { tracy: new RoamingEngine(), ruth: new RoamingEngine() };
const rfNow = {
  tracy: rfEngines.tracy.update(tracy.x, tracy.z, 0.016, liveConfig),
  ruth: rfEngines.ruth.update(ruth.x, ruth.z, 0.016, liveConfig),
};

const makeLesson = () => ({
  explainerMode: 'overview',
  sceneLocalTime: 0,
  transitionType: 'wipe',
  config: defaultConfig(),
  radiusTest: { profile: 'tracy', vlan: 30 },
  rf: null,
});
const lesson = makeLesson();
const atelierLesson = makeLesson();
const demoEngine = new RoamingEngine();
const demoEngine2 = new RoamingEngine();
lesson.rf = demoEngine.update(30, 19, 0.016, lesson.config);
atelierLesson.rf = demoEngine2.update(30, 19, 0.016, atelierLesson.config);

const explainerComprendre = new MotionExplainerStage($('canvasComprendre'));
const explainerAtelier = new MotionExplainerStage($('canvasAtelier'));
const mixer = new StudioAudioMixer();
const narrator = new VoiceNarrator(mixer);
const sfx = (type) => {
  if (state.audio) mixer.playSfx(type);
};

/* =========================================================
   Étiquettes des personnages
   ========================================================= */
const labelEls = new Map();
for (const a of actors.all) {
  const el = document.createElement('div');
  el.className = 'actor-label';
  el.innerHTML = `<span class="dot" style="background:${a.color}"></span>${a.name}`;
  if (walkers[a.id]) {
    el.classList.add('clickable');
    el.addEventListener('click', () => selectActor(a.id));
  }
  $('labels').appendChild(el);
  labelEls.set(a.id, el);
}

/* =========================================================
   Section Bâtiment 3D : sélection, déplacement, infos
   ========================================================= */
function selectActor(id) {
  state.selectedId = id;
  for (const [k, a] of Object.entries(walkers)) a.setSelected(k === id);
  document.querySelectorAll('#actorSeg button').forEach((b) => b.classList.toggle('active', b.dataset.actor === id));
  $('hint').textContent = `Clique au sol, sur une borne ou un serveur pour y envoyer ${walkers[id].name} · flèches du clavier pour la guider`;
}
document.querySelectorAll('#actorSeg button').forEach((b) => b.addEventListener('click', () => selectActor(b.dataset.actor)));
selectActor('tracy');

function sendTo(actor, target, poi = null) {
  let goal = clampToWalkable(target);
  const other = actor === tracy ? ruth : tracy;
  const ot = other.finalTarget();
  if (Math.hypot(ot.x - goal.x, ot.z - goal.z) < 1.1) goal = clampToWalkable({ x: goal.x + 1.3, z: goal.z });
  actor.setPath(planPath(actor.pos2d(), goal), poi ? poi.id : null);
  marker.show(goal);
  hideInfo();
}

let infoTopic = null;
function showInfo(actor, poi) {
  infoTopic = poi.topic;
  const rf = rfNow[actor.id];
  let extra = '';
  if (poi.kind === 'ap') {
    const m = rf.measurements.find((x) => x.apId === poi.id);
    if (m) extra = ` Signal reçu ici : ${m.rssi.toFixed(0)} dBm.`;
  }
  $('infoKicker').textContent = `${actor.name} est arrivée`;
  $('infoTitle').textContent = poi.title;
  $('infoText').textContent = poi.text + extra;
  $('infoCard').hidden = false;
}
function hideInfo() {
  $('infoCard').hidden = true;
}
$('infoClose').addEventListener('click', hideInfo);
$('infoSchema').addEventListener('click', () => infoTopic && openTopic(infoTopic));

function onArrive(actor) {
  marker.hide();
  const poi = actor.destPoi ? POIS.find((p) => p.id === actor.destPoi) : nearestPoi(actor.pos2d());
  actor.destPoi = null;
  if (poi) showInfo(actor, poi);
  sfx('accept');
}

// Menu « Aller à… »
const gotoMenu = $('gotoMenu');
for (const g of POI_GROUPS) {
  const col = document.createElement('div');
  col.className = 'goto-col';
  col.innerHTML = `<h4>${g.title}</h4>`;
  for (const poi of POIS.filter((p) => p.kind === g.kind)) {
    const b = document.createElement('button');
    b.textContent = poi.label;
    b.addEventListener('click', () => {
      sendTo(walkers[state.selectedId], poi.stand, poi);
      gotoMenu.hidden = true;
    });
    col.appendChild(b);
  }
  gotoMenu.appendChild(col);
}
$('btnGoto').addEventListener('click', (e) => {
  e.stopPropagation();
  gotoMenu.hidden = !gotoMenu.hidden;
});
document.addEventListener('click', (e) => {
  if (!gotoMenu.hidden && !gotoMenu.contains(e.target)) gotoMenu.hidden = true;
});

// Clic dans la 3D : sélectionner un personnage ou l'envoyer quelque part
const raycaster = new THREE.Raycaster();
const ndc = new THREE.Vector2();
const pickables = [tracy.group, ruth.group, ...campus.poiMeshes, ...campus.floorMeshes];
function pick(ev) {
  const r = canvas3d.getBoundingClientRect();
  ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
  raycaster.setFromCamera(ndc, camera);
  for (const h of raycaster.intersectObjects(pickables, true)) {
    const o = h.object;
    if (o.userData.actorId) return { type: 'actor', id: o.userData.actorId };
    if (o.userData.poi) return { type: 'poi', id: o.userData.poi };
    if (o.userData.floor) return { type: 'floor', point: h.point };
  }
  return null;
}
let downAt = null;
canvas3d.addEventListener('pointerdown', (e) => {
  downAt = { x: e.clientX, y: e.clientY };
  state.camTween = false;
});
canvas3d.addEventListener('pointerup', (e) => {
  if (!downAt || state.view !== 'batiment') return;
  const moved = Math.hypot(e.clientX - downAt.x, e.clientY - downAt.y);
  downAt = null;
  if (moved > 6) return;
  const hit = pick(e);
  if (!hit) return;
  if (hit.type === 'actor') return selectActor(hit.id);
  const actor = walkers[state.selectedId];
  if (hit.type === 'poi') {
    const poi = POIS.find((p) => p.id === hit.id);
    if (poi) sendTo(actor, poi.stand, poi);
  } else {
    sendTo(actor, { x: hit.point.x, z: hit.point.z });
  }
});
canvas3d.addEventListener('pointermove', (e) => {
  if (state.view !== 'batiment' || e.buttons) return;
  const hit = pick(e);
  canvas3d.style.cursor = !hit ? 'default' : hit.type === 'floor' ? 'crosshair' : 'pointer';
});

// Clavier : flèches (ou ZQSD / WASD) pour guider le personnage sélectionné
const keys = new Set();
window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  const k = e.key.toLowerCase();
  keys.add(k);
  if (k.startsWith('arrow')) e.preventDefault();
  if (e.code === 'Space' && state.view === 'histoire') {
    e.preventDefault();
    togglePlay();
  }
  if (k === 'escape') {
    hideInfo();
    gotoMenu.hidden = true;
  }
});
window.addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase()));
window.addEventListener('blur', () => keys.clear());

function keyboardMove(dt) {
  let vx = 0;
  let vz = 0;
  if (keys.has('arrowup') || keys.has('z') || keys.has('w')) vz -= 1;
  if (keys.has('arrowdown') || keys.has('s')) vz += 1;
  if (keys.has('arrowleft') || keys.has('q') || keys.has('a')) vx -= 1;
  if (keys.has('arrowright') || keys.has('d')) vx += 1;
  if (!vx && !vz) return;
  const a = walkers[state.selectedId];
  if (a.isWalking()) {
    a.stop();
    marker.hide();
  }
  hideInfo();
  const n = Math.hypot(vx, vz);
  const step = 4.2 * dt;
  const from = a.pos2d();
  const full = { x: from.x + (vx / n) * step, z: from.z + (vz / n) * step };
  const slideX = { x: full.x, z: from.z };
  const slideZ = { x: from.x, z: full.z };
  const to = canMove(from, full) ? full : canMove(from, slideX) ? slideX : canMove(from, slideZ) ? slideZ : null;
  if (to) a.setPos(to.x, to.z);
}

function updateStatusPill() {
  const a = walkers[state.selectedId];
  const rf = rfNow[a.id];
  $('statusPill').innerHTML = `
    <span class="dot" style="background:${a.color}"></span><b>${a.name}</b>
    <span class="sep"></span><span>Borne</span><span class="mono">${rf.activeApId}</span>
    <span class="sep"></span><span>Signal</span><span class="mono">${rf.activeRssi.toFixed(0)} dBm</span>
    <span class="sep"></span><span>VLAN</span><span class="mono">30</span>
    ${a.isWalking() ? '<span class="walking">· en déplacement</span>' : ''}`;
}

/* =========================================================
   Section Histoire (film 150 s)
   ========================================================= */
const camGoalPos = new THREE.Vector3();
const camGoalTarget = new THREE.Vector3();

storyboard.scenes.forEach((sc) => {
  const sp = document.createElement('span');
  sp.textContent = sc.code;
  sp.dataset.scene = sc.id;
  sp.title = sc.title;
  sp.addEventListener('click', () => seekFilm(sc.start + 0.05));
  $('markers').appendChild(sp);
});

const getSceneAt = (t) => storyboard.scenes.find((s) => t >= s.start && t < s.end) || storyboard.scenes[storyboard.scenes.length - 1];
const fmt = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s) % 60).padStart(2, '0')}`;

function applyFilm(t, snap) {
  const sc = getSceneAt(t);
  const lt = t - sc.start;
  const dur = sc.end - sc.start;

  liveConfig.radiusPrimaryUp = sc.id !== 8 || lt < 7.5;
  state.guestFlash = sc.id === 6 && lt > 7 ? 1 - ((lt - 7) % 2.4) / 2.4 : 0;

  tracy.stop();
  if (sc.tracy.walkTo) {
    const k = easeInOutCubic(clamp(lt / (dur - 1.2)));
    tracy.setPos(lerp(sc.tracy.x, sc.tracy.walkTo.x, k), lerp(sc.tracy.z, sc.tracy.walkTo.z, k));
  } else {
    const f = snap ? 1 : 0.06;
    tracy.setPos(lerp(tracy.x, sc.tracy.x, f), lerp(tracy.z, sc.tracy.z, f));
  }

  if (snap || state.playing) {
    camGoalPos.set(...sc.camera.pos);
    camGoalTarget.set(...sc.camera.target);
    if (snap) {
      camera.position.copy(camGoalPos);
      controls.target.copy(camGoalTarget);
    } else {
      camera.position.lerp(camGoalPos, 0.04);
      controls.target.lerp(camGoalTarget, 0.05);
    }
  }

  if (sc.id !== state.lastSceneId) {
    state.lastSceneId = sc.id;
    $('filmKicker').textContent = `${sc.code} / 10 · ${sc.kicker}`;
    $('filmTitle').textContent = sc.title;
    $('filmDesc').textContent = sc.subtitle;
    const hasTopic = TOPICS.some((tp) => tp.mode === sc.explainerMode);
    $('filmSchema').hidden = !hasTopic;
    $('filmSchema').dataset.mode = sc.explainerMode;
    document.querySelectorAll('#markers span').forEach((s) => s.classList.toggle('active', Number(s.dataset.scene) === sc.id));
  }

  const bi = sc.beats.findIndex((b) => t >= b.t0 && t <= b.t1);
  const sub = $('subtitle');
  if (bi >= 0) {
    const beat = sc.beats[bi];
    sub.innerHTML = `<span class="who">${beat.speaker}</span>${beat.voice}`;
    sub.style.opacity = '1';
    if (state.playing && state.audio) narrator.speakBeat(sc.code, bi, beat);
  } else {
    sub.style.opacity = '0';
  }
  $('slider').value = t.toFixed(2);
  $('timecode').textContent = `${fmt(t)} / 02:30`;
}

function seekFilm(t) {
  state.filmTime = clamp(t, 0, storyboard.totalDuration);
  narrator.reset();
  applyFilm(state.filmTime, true);
}
function togglePlay() {
  if (!state.playing && state.filmTime >= storyboard.totalDuration) seekFilm(0);
  state.playing = !state.playing;
  $('btnPlay').textContent = state.playing ? 'Pause' : 'Lecture';
  if (state.playing && state.audio) mixer.startAmbient();
  if (!state.playing) narrator.stop();
}
$('btnPlay').addEventListener('click', togglePlay);
$('btnBack').addEventListener('click', () => seekFilm(state.filmTime - 5));
$('btnFwd').addEventListener('click', () => seekFilm(state.filmTime + 5));
$('slider').addEventListener('input', (e) => seekFilm(parseFloat(e.target.value)));
$('filmSchema').addEventListener('click', (e) => openTopic(e.currentTarget.dataset.mode));

/* =========================================================
   Section Comprendre
   ========================================================= */
TOPICS.forEach((t, i) => {
  const d = document.createElement('button');
  d.title = t.kicker;
  d.addEventListener('click', () => {
    state.topicIdx = i;
    renderTopic();
  });
  $('topicDots').appendChild(d);
});

function segControl(label, options) {
  const wrap = document.createElement('div');
  wrap.className = 'control';
  wrap.innerHTML = `<span class="control-label">${label}</span>`;
  const seg = document.createElement('div');
  seg.className = 'seg';
  for (const o of options) {
    const b = document.createElement('button');
    b.textContent = o.label;
    if (o.active) b.classList.add('active');
    if (o.warn) b.classList.add('warn');
    b.addEventListener('click', () => {
      o.onClick();
      sfx(o.warn ? 'drop' : 'accept');
      buildControls();
    });
    seg.appendChild(b);
  }
  wrap.appendChild(seg);
  return wrap;
}

function buildControls() {
  const box = $('topicControls');
  box.innerHTML = '';
  const c = lesson.config;
  const type = TOPICS[state.topicIdx].controls;
  if (type === 'channels') {
    box.appendChild(segControl('Plan 2,4 GHz', [
      { label: '1 / 6 / 11', active: c.channels24 === '1-6-11', onClick: () => (c.channels24 = '1-6-11') },
      { label: '1 / 3 / 5', warn: true, active: c.channels24 === '1-3-5', onClick: () => (c.channels24 = '1-3-5') },
      { label: '1 / 1 / 1', warn: true, active: c.channels24 === '1-1-1', onClick: () => (c.channels24 = '1-1-1') },
    ]));
  } else if (type === 'radius') {
    const rt = lesson.radiusTest;
    const prof = (p, v) => () => {
      rt.profile = p;
      rt.vlan = v;
    };
    box.appendChild(segControl('Utilisateur', [
      { label: 'Tracy', active: rt.profile === 'tracy', onClick: prof('tracy', 30) },
      { label: 'Professeur', active: rt.profile === 'prof', onClick: prof('prof', 20) },
      { label: 'Admin', active: rt.profile === 'admin', onClick: prof('admin', 10) },
      { label: 'Inconnu', warn: true, active: rt.profile === 'reject', onClick: prof('reject', 0) },
    ]));
    box.appendChild(segControl('RADIUS-01', [
      { label: 'En service', active: c.radiusPrimaryUp, onClick: () => (c.radiusPrimaryUp = true) },
      { label: 'En panne', warn: true, active: !c.radiusPrimaryUp, onClick: () => (c.radiusPrimaryUp = false) },
    ]));
  } else if (type === 'guest') {
    box.appendChild(segControl('Pare-feu', [
      { label: 'DROP', active: c.firewallRule === 'DROP', onClick: () => (c.firewallRule = 'DROP') },
      { label: 'ACCEPT', warn: true, active: c.firewallRule === 'ACCEPT', onClick: () => (c.firewallRule = 'ACCEPT') },
    ]));
    box.appendChild(segControl('ap_isolate', [
      { label: 'Activé', active: c.apIsolate, onClick: () => (c.apIsolate = true) },
      { label: 'Désactivé', warn: true, active: !c.apIsolate, onClick: () => (c.apIsolate = false) },
    ]));
  } else if (type === 'roaming') {
    box.appendChild(segControl('802.11k/v/r', [
      { label: 'Activé', active: c.roamingKvr, onClick: () => (c.roamingKvr = true) },
      { label: 'Désactivé', warn: true, active: !c.roamingKvr, onClick: () => (c.roamingKvr = false) },
    ]));
  }
  box.hidden = !type;
}

function renderTopic() {
  const t = TOPICS[state.topicIdx];
  $('topicKicker').textContent = `${state.topicIdx + 1} / ${TOPICS.length} · ${t.kicker}`;
  $('topicTitle').textContent = t.title;
  $('topicDesc').textContent = t.desc;
  lesson.explainerMode = t.mode;
  lesson.sceneLocalTime = 0;
  Object.assign(lesson.config, defaultConfig());
  lesson.radiusTest = { profile: 'tracy', vlan: 30 };
  [...$('topicDots').children].forEach((d, i) => d.classList.toggle('active', i === state.topicIdx));
  $('topicPrev').disabled = state.topicIdx === 0;
  $('topicNext').disabled = state.topicIdx === TOPICS.length - 1;
  buildControls();
}
$('topicPrev').addEventListener('click', () => {
  state.topicIdx = Math.max(0, state.topicIdx - 1);
  renderTopic();
});
$('topicNext').addEventListener('click', () => {
  state.topicIdx = Math.min(TOPICS.length - 1, state.topicIdx + 1);
  renderTopic();
});

function openTopic(mode) {
  const i = TOPICS.findIndex((t) => t.mode === mode);
  if (i < 0) return;
  state.topicIdx = i;
  setView('comprendre');
}

/* =========================================================
   Section Atelier
   ========================================================= */
let lastChoice = null;
const guide = new SmartPathGuide(storyboard.workshops, (eventType) => {
  if (eventType === 'success') sfx('accept');
  else if (eventType === 'error') sfx('drop');
  else {
    atelierLesson.config = defaultConfig();
    lastChoice = null;
  }
  renderAtelier();
});
storyboard.workshops.forEach((w, i) => {
  const d = document.createElement('button');
  d.title = w.title;
  d.addEventListener('click', () => {
    guide.currentIndex = i;
    guide.feedback = null;
    atelierLesson.config = defaultConfig();
    lastChoice = null;
    renderAtelier();
  });
  $('atDots').appendChild(d);
});

function renderAtelier() {
  const step = guide.getCurrent();
  const fb = guide.feedback;
  atelierLesson.explainerMode = step.mode;
  $('atKicker').textContent = `Question ${step.step} / ${storyboard.workshops.length} · ${guide.completed.size} réussie(s)`;
  $('atTitle').textContent = step.title;
  $('atObjective').textContent = step.objective;

  const box = $('atOptions');
  box.innerHTML = '';
  for (const opt of step.options) {
    const b = document.createElement('button');
    b.className = 'option';
    b.textContent = opt.label;
    if (fb && lastChoice === opt.value) b.classList.add(opt.correct ? 'chosen-ok' : 'chosen-bad');
    if (fb && fb.type === 'error' && opt.correct) b.classList.add('suggest');
    b.addEventListener('click', () => {
      lastChoice = opt.value;
      guide.selectOption(opt, atelierLesson);
    });
    box.appendChild(b);
  }

  const f = $('atFeedback');
  if (fb) {
    f.hidden = false;
    f.className = `feedback ${fb.type}`;
    f.innerHTML = `<strong>${fb.type === 'success' ? 'Bonne réponse.' : 'Regarde le schéma :'}</strong> ${fb.message}<br/>${fb.type === 'error' ? `<strong>${fb.hint}</strong>` : ''}`;
  } else {
    f.hidden = true;
  }
  [...$('atDots').children].forEach((d, i) => {
    d.classList.toggle('active', i === guide.currentIndex);
    d.classList.toggle('done', guide.completed.has(storyboard.workshops[i].id));
  });
  $('atPrev').disabled = guide.currentIndex === 0;
  $('atNext').disabled = guide.currentIndex === storyboard.workshops.length - 1;
}
$('atPrev').addEventListener('click', () => guide.prev());
$('atNext').addEventListener('click', () => guide.next());

/* =========================================================
   Section Glossaire
   ========================================================= */
for (const g of storyboard.glossary) {
  const card = document.createElement('div');
  card.className = 'gloss-card';
  card.innerHTML = `<h4>${g.term}</h4><p>${g.short}</p><div class="more">${g.detail}<br/><button class="link">Voir le schéma animé →</button></div>`;
  card.addEventListener('click', (e) => {
    if (e.target.classList.contains('link')) return openTopic(g.mode);
    const wasOpen = card.classList.contains('open');
    document.querySelectorAll('.gloss-card.open').forEach((c) => c.classList.remove('open'));
    if (!wasOpen) card.classList.add('open');
  });
  $('glossGrid').appendChild(card);
}
$('askForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = $('askInput').value.trim();
  if (!q) return;
  const rf = rfNow.tracy;
  const res = await askGeminiCoach(q, {
    activeApId: rf.activeApId,
    activeRssi: rf.activeRssi.toFixed(1),
    roamingKvr: liveConfig.roamingKvr,
    radiusPrimaryUp: liveConfig.radiusPrimaryUp,
  });
  const box = $('askAnswer');
  box.hidden = false;
  box.innerHTML = `<strong>Tracy &amp; Ruth :</strong> ${res.reply}`;
  if (res.triggerMotionExplain && TOPICS.some((t) => t.mode === res.triggerMotionExplain)) {
    const b = document.createElement('button');
    b.className = 'link';
    b.textContent = ' Voir le schéma →';
    b.addEventListener('click', () => openTopic(res.triggerMotionExplain));
    box.appendChild(b);
  }
});

/* =========================================================
   Navigation entre sections
   ========================================================= */
function setView(v) {
  const prev = state.view;
  if (prev === 'histoire' && v !== 'histoire') {
    state.playing = false;
    $('btnPlay').textContent = 'Lecture';
    narrator.stop();
  }
  state.view = v;
  document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.dataset.view === v));
  const is3d = v === 'batiment' || v === 'histoire';
  view3d.classList.toggle('active', is3d);
  ['comprendre', 'atelier', 'glossaire'].forEach((p) => $(`view-${p}`).classList.toggle('active', p === v));
  $('overlayBatiment').hidden = v !== 'batiment';
  $('overlayHistoire').hidden = v !== 'histoire';
  gotoMenu.hidden = true;

  if (v === 'histoire') {
    state.lastSceneId = -1;
    applyFilm(state.filmTime, true);
  }
  if (v === 'batiment') {
    Object.assign(liveConfig, defaultConfig());
    state.guestFlash = 0;
    if (prev === 'histoire') state.camTween = true;
  }
  if (v === 'comprendre') renderTopic();
  if (v === 'atelier') renderAtelier();
  if (is3d) resize3D();
}
document.querySelectorAll('.tab').forEach((t) => t.addEventListener('click', () => setView(t.dataset.view)));

$('btnAudio').addEventListener('click', () => {
  state.audio = !state.audio;
  $('btnAudio').textContent = state.audio ? 'Son : activé' : 'Son : coupé';
  $('btnAudio').classList.toggle('primary', state.audio);
  if (state.audio) {
    mixer.startAmbient();
    mixer.setMuted(false);
  } else {
    mixer.stopAmbient();
    narrator.stop();
  }
});

/* =========================================================
   Boucle 60 FPS
   ========================================================= */
function step(dt) {
  state.clock += dt;

  if (state.view === 'batiment' || state.view === 'histoire') {
    if (state.view === 'histoire') {
      if (state.playing) {
        state.filmTime += dt;
        if (state.filmTime >= storyboard.totalDuration) {
          state.filmTime = storyboard.totalDuration;
          state.playing = false;
          $('btnPlay').textContent = 'Rejouer';
        }
      }
      applyFilm(state.filmTime, false);
    } else {
      keyboardMove(dt);
      for (const a of [tracy, ruth]) if (a.update(dt)) onArrive(a);
      if (state.guestFlash > 0) state.guestFlash = Math.max(0, state.guestFlash - dt * 0.7);
    }

    for (const a of actors.all) a.animate(dt, state.clock);
    marker.update(dt, state.clock);

    rfNow.tracy = rfEngines.tracy.update(tracy.x, tracy.z, dt, liveConfig);
    rfNow.ruth = rfEngines.ruth.update(ruth.x, ruth.z, dt, liveConfig);
    const focus = state.view === 'histoire' ? tracy : walkers[state.selectedId];
    const frf = rfNow[focus.id];
    if (frf.roamed && state.view === 'batiment') sfx('roam');

    campus.rackMeshes['RADIUS-01'].ledMat.color.setHex(liveConfig.radiusPrimaryUp ? 0x10b981 : 0xd97706);
    campus.rackMeshes['RADIUS-02'].ledMat.color.setHex(liveConfig.radiusPrimaryUp ? 0x64748b : 0x10b981);
    for (const ap of ACCESS_POINTS) {
      campus.apObjects[ap.id].ringMat.color.setHex(ap.id === frf.activeApId ? 0x065f46 : 0x10b981);
    }
    rfWaves.update(state.clock, frf.activeApId, focus.group.position, liveConfig, state.guestFlash);

    if (state.camTween) {
      camera.position.lerp(HOME_POS, 0.06);
      controls.target.lerp(HOME_TARGET, 0.06);
      if (camera.position.distanceTo(HOME_POS) < 0.2) state.camTween = false;
    }
    controls.update();
    renderer.render(scene, camera);

    const w = canvas3d.clientWidth;
    const h = canvas3d.clientHeight;
    for (const a of actors.all) {
      const el = labelEls.get(a.id);
      const show = state.view === 'histoire' || walkers[a.id];
      const p = actors.projectToScreen(a, camera, w, h);
      if (show && p.visible) {
        el.style.display = 'flex';
        el.style.left = `${p.x}px`;
        el.style.top = `${p.y}px`;
        el.classList.toggle('selected', state.view === 'batiment' && a.id === state.selectedId);
      } else {
        el.style.display = 'none';
      }
    }
    if (state.view === 'batiment') updateStatusPill();
  } else if (state.view === 'comprendre') {
    lesson.rf = demoEngine.update(30 + 24 * Math.sin(state.clock * 0.3), 19, dt, lesson.config);
    lesson.sceneLocalTime += dt;
    explainerComprendre.render(state.clock, dt, lesson);
  } else if (state.view === 'atelier') {
    atelierLesson.rf = demoEngine2.update(30 + 24 * Math.sin(state.clock * 0.3), 19, dt, atelierLesson.config);
    atelierLesson.sceneLocalTime += dt;
    explainerAtelier.render(state.clock, dt, atelierLesson);
  }
}

// Export image par image (?record=1) : rend le film à l'instant t.
window.renderAt = (t) => {
  if (state.view !== 'histoire') setView('histoire');
  state.playing = false;
  state.filmTime = clamp(t, 0, storyboard.totalDuration);
  applyFilm(state.filmTime, true);
  step(1 / 60);
};

const isRecord = new URLSearchParams(location.search).get('record') === '1';
resize3D();
if (isRecord) {
  setView('histoire');
} else {
  let last = performance.now();
  const loop = (now) => {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    step(dt);
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}

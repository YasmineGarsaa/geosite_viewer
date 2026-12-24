// GeoViewer – three.js viewer for one geosite model.
// Loads a compressed GLB (Meshopt + WebP), opens at the stored starting view, shows numbered
// annotation markers, flies to them (guided tour), measures distances and cleans up after itself.
import { t, num } from '../i18n.js';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
// unpack the compressed geometry in background threads, so the page stays responsive while a model loads
MeshoptDecoder.useWorkers?.(Math.min(4, Math.max(1, (navigator.hardwareConcurrency || 2) - 1)));
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';

const rad = d => d * Math.PI / 180;

// Draco-compressed files (common in photogrammetry exports): three.js brings its own decoder files,
// which are only downloaded when a model actually uses Draco.
let draco = null;
const dracoLoader = () => draco || (draco = new DRACOLoader());

/** Free the GPU memory of a loaded model (geometry, materials, textures). */
function disposeTree(root) {
  root.traverse(o => {
    if (o.geometry) o.geometry.dispose();
    const mats = o.material ? [].concat(o.material) : [];
    mats.forEach(m => { Object.values(m).forEach(v => v && v.isTexture && v.dispose()); m.dispose(); });
  });
}

import { chooseDetail } from './detail.js';
export { chooseDetail };

export class GeoViewer {
  constructor(el, { onMarker, onMeasure, onContextLost } = {}) {
    this.el = el;
    this.onMarker = onMarker || (() => {});
    this.onMeasure = onMeasure || (() => {});
    this.markers = [];
    this.measureObjs = [];
    this.measureOn = false;
    this.firstPoint = null;

    this.renderer = new THREE.WebGLRenderer({ antialias: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.domElement.className = 'gl';
    // phones can drop the 3D drawing when they run out of graphics memory: tell the page instead of showing a frozen model
    this.renderer.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); onContextLost?.(); });
    el.appendChild(this.renderer.domElement);
    this.labels = new CSS2DRenderer();
    this.labels.domElement.className = 'labels';
    el.appendChild(this.labels.domElement);

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xdfe6ea);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.6));
    const sun = new THREE.DirectionalLight(0xffffff, 1.8);
    sun.position.set(0.4, 1, 0.7);
    this.scene.add(sun);

    this.camera = new THREE.PerspectiveCamera(45, 1, 0.1, 1000);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.addEventListener('start', () => { this.tween = null; this.moved = true; this.el.classList.add('used'); });
    this.controls.addEventListener('end', () => this.scheduleOcclusion());

    // a click (not a drag) on the model is used by the measure tool
    let down = null;
    this.renderer.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
    this.renderer.domElement.addEventListener('pointerup', e => {
      if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6) this.click(e);
      down = null;
    });

    this.ro = new ResizeObserver(() => this.resize());
    this.ro.observe(el);
    this.resize();
    this.renderer.setAnimationLoop(t => this.frame(t));
  }

  resize() {
    const w = this.el.clientWidth, h = this.el.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h);
    this.labels.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  /**
   * Load the model of a site (site JSON object).
   * If the site has a small preview model, it is shown first (onPreview), then the full model is loaded
   * in the background and swapped in without moving the camera. Resolves when the full model is shown.
   * onProgress(stage, loadedBytes, totalBytes) with stage 'preview' or 'full'.
   */
  async load(site, { onProgress = () => {}, onPreview = () => {} } = {}) {
    this.site = site;
    const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setDRACOLoader(dracoLoader());
    const get = (url, stage) => new Promise((resolve, reject) =>
      loader.load(url, g => resolve(g.scene), e => onProgress(stage, e.loaded, e.total), reject));

    if (site.model.preview) {
      try {
        this.model = await get(site.model.preview, 'preview');
        if (this.disposed) return;
        this.detail = 'preview';
        this.scene.add(this.model);
        this.setup();
        onPreview();
      } catch (e) { console.warn('preview failed, loading full model', e); }
    }
    this.version = chooseDetail(site.model);
    const full = await get(this.version === 'mobile' ? site.model.mobile : site.model.file, 'full');
    if (this.disposed) { disposeTree(full); return; }
    if (this.model) {
      this.scene.remove(this.model);
      // keep the light preview (geometry only, no textures) for the label visibility checks:
      // casting rays through 10 % of the triangles is much quicker and keeps the page responsive
      this.occluder = this.model;
      this.occluder.updateMatrixWorld(true);
      disposeTree(this.occluder);   // frees the graphics memory; the geometry stays readable for the checks
    }
    this.model = full;
    this.scene.add(full);
    if (this.detail !== 'preview') this.setup();   // no preview: first time the camera is set up
    this.detail = 'full';
    this.scheduleOcclusion();
  }

  setup() {
    const box = new THREE.Box3().setFromObject(this.model);
    this.center = box.getCenter(new THREE.Vector3());
    this.radius = box.getSize(new THREE.Vector3()).length() / 2;
    const r = this.radius;
    this.camera.near = r / 200; this.camera.far = r * 30; this.camera.updateProjectionMatrix();
    this.controls.minDistance = r * 0.05;
    this.controls.maxDistance = r * 5;
    const v = this.site.view || { azimuth_deg: 0, elevation_deg: 15 };
    this.home = this.viewFrom(v.azimuth_deg, v.elevation_deg, this.fitDistance(), this.center);
    this.camera.position.copy(this.home.pos);
    this.controls.target.copy(this.home.target);
    this.controls.update();
    (this.site.annotations || []).forEach((a, i) => this.addMarker(a, i));
    this.scheduleOcclusion();
  }

  /** Size of the model's bounding box [x, y, z] in model units. */
  size() { return new THREE.Box3().setFromObject(this.model).getSize(new THREE.Vector3()).toArray(); }

  /** Number of triangles in the model. */
  triangles() {
    let n = 0;
    this.model.traverse(o => { if (o.isMesh) n += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; });
    return Math.round(n);
  }

  /** Camera distance at which the whole model fits the view (works for portrait phones too). */
  fitDistance() {
    const vf = rad(this.camera.fov);
    const hf = 2 * Math.atan(Math.tan(vf / 2) * this.camera.aspect);
    return this.radius / Math.sin(Math.min(vf, hf) / 2) * 0.68;   // the bounding sphere is loose: come a bit closer
  }

  viewFrom(az, el, dist, target) {
    const a = rad(az), e = rad(el);
    const pos = new THREE.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a))
      .multiplyScalar(dist).add(target);
    return { pos, target: target.clone() };
  }

  addMarker(a, i) {
    const el = document.createElement('button');
    el.className = 'ann';
    el.innerHTML = `<b>${a.id}</b><span>${a.title}</span>`;
    el.setAttribute('aria-label', t('Point {n}: {title}', { n: a.id, title: a.title }));
    el.addEventListener('click', ev => { ev.stopPropagation(); this.onMarker(i); });
    const o = new CSS2DObject(el);
    o.position.fromArray(a.position);
    this.scene.add(o);
    this.markers.push(o);
  }

  setActive(i) {
    this.markers.forEach((m, k) => m.element.classList.toggle('on', k === i));
  }

  setLabels(on) {
    this.markers.forEach(m => { m.visible = on; });
  }

  /**
   * Fly to annotation i. Uses the viewpoint stored with the point (annotation.view = [dx, dy, dz, distance], found in
   * advance with findView so that the rock does not hide the point); without one, keeps the current viewing direction.
   */
  focus(i) {
    if (!this.model) return;
    const a = this.site.annotations[i];
    const p = new THREE.Vector3().fromArray(a.position);
    if (a.view) {
      const d = new THREE.Vector3(a.view[0], a.view[1], a.view[2]).normalize();
      this.flyTo({ pos: p.clone().addScaledVector(d, this.radius * a.view[3]), target: p });
      return;
    }
    const dir = this.camera.position.clone().sub(this.controls.target).normalize();
    if (dir.y < 0.1) { dir.y = 0.15; dir.normalize(); }   // never look from below the point
    this.flyTo({ pos: p.clone().addScaledVector(dir, this.radius * 0.9), target: p });
  }

  /**
   * Authoring tool (slow: many ray tests): find a viewpoint from which point i is not hidden by the model,
   * starting from direction fromDir and turning around the point, then coming closer.
   * Prefers viewpoints that stay clear when the camera drifts a little. Returns [dx, dy, dz, distance] for annotation.view.
   */
  findView(i, fromDir) {
    const p = new THREE.Vector3().fromArray(this.site.annotations[i].position);
    const dir = fromDir.clone().normalize();
    if (dir.y < 0.1) { dir.y = 0.15; dir.normalize(); }
    const up = new THREE.Vector3(0, 1, 0);
    const dirFor = (turn, lift) => { const d = dir.clone().applyAxisAngle(up, rad(turn)); d.y += lift; return d.normalize(); };
    const posFor = (turn, lift, dist) => p.clone().addScaledVector(dirFor(turn, lift), this.radius * dist);
    const steady = (turn, lift, dist) => [0, 8, -8].every(e => this.sees(posFor(turn + e, lift, dist), p))
      && this.sees(posFor(turn, lift + 0.15, dist), p);
    const cands = [];
    for (const dist of [0.9, 0.5, 0.25])
      for (const lift of [0, 0.5])
        for (const turn of [0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180]) cands.push([turn, lift, dist]);
    const pick = cands.find(c => this.sees(posFor(...c), p) && steady(...c)) || cands.find(c => this.sees(posFor(...c), p));
    if (!pick) return null;
    const d = dirFor(pick[0], pick[1]);
    return [+d.x.toFixed(3), +d.y.toFixed(3), +d.z.toFixed(3), pick[2]];
  }

  reset() { if (this.home) this.flyTo(this.home); }

  /** The current view as 6 numbers (camera and target, relative to the model's centre and size), for links. */
  getView() {
    const rel = v => v.clone().sub(this.center).divideScalar(this.radius).toArray().map(x => +x.toFixed(3));
    return [...rel(this.camera.position), ...rel(this.controls.target)].join(',');
  }

  /** Show a view from getView(); returns false if the text is not a valid view. */
  setView(text) {
    const n = String(text).split(',').map(Number);
    if (n.length !== 6 || !n.every(Number.isFinite)) return false;
    const abs = (x, y, z) => new THREE.Vector3(x, y, z).multiplyScalar(this.radius).add(this.center);
    this.tween = null;
    this.camera.position.copy(abs(n[0], n[1], n[2]));
    this.controls.target.copy(abs(n[3], n[4], n[5]));
    this.controls.update();
    this.scheduleOcclusion();
    return true;
  }

  flyTo({ pos, target }, ms = 900) {
    this.moved = false;   // the view is a tour point or the start view again
    this.tween = {
      t0: performance.now(), ms,
      p0: this.camera.position.clone(), p1: pos.clone(),
      q0: this.controls.target.clone(), q1: target.clone(),
    };
  }

  frame(now) {
    // frame rate, counted per second (shown with ?timing=1); 'lowest' ignores the first 3 s after the model appears
    const f = this.fps || (this.fps = { n: 0, t0: now, now: 0, low: Infinity, since: now });
    f.n++;
    if (now - f.t0 >= 1000) {
      f.now = Math.round(f.n * 1000 / (now - f.t0)); f.n = 0; f.t0 = now;
      if (now - f.since > 3000) f.low = Math.min(f.low, f.now);
    }
    if (this.tween) {
      const tw = this.tween;
      const k = Math.min(1, (now - tw.t0) / tw.ms), s = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
      this.camera.position.lerpVectors(tw.p0, tw.p1, s);
      this.controls.target.lerpVectors(tw.q0, tw.q1, s);
      if (k === 1) { this.tween = null; this.scheduleOcclusion(); }
    }
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
    this.labels.render(this.scene, this.camera);
  }

  /** True if nothing of the model lies between the camera position pos and the point p. */
  sees(pos, p, target = this.model) {
    const d = pos.distanceTo(p);
    const ray = new THREE.Raycaster(pos, p.clone().sub(pos).normalize(), 0, d);
    const hit = ray.intersectObject(target, true)[0];
    return !hit || hit.distance > d - this.radius * 0.03;
  }

  /** Dim markers that are hidden behind the rock. Runs once the camera has stopped. */
  scheduleOcclusion() {
    clearTimeout(this.occTimer);
    this.occTimer = setTimeout(() => {
      if (!this.model) return;
      const target = this.occluder || this.model;
      for (const m of this.markers) m.element.classList.toggle('behind', !this.sees(this.camera.position, m.position, target));
    }, 150);
  }

  // ---------- measuring ----------
  setMeasure(on) {
    this.measureOn = on;
    this.firstPoint = null;
    this.el.classList.toggle('measuring', on);
    if (!on) this.clearMeasure();
  }

  clearMeasure() {
    this.measureObjs.forEach(o => { this.scene.remove(o); o.geometry?.dispose(); o.material?.dispose(); o.element?.remove(); });
    this.measureObjs = [];
    this.firstPoint = null;
  }

  click(e) {
    if (!this.measureOn || this.detail !== 'full') return;   // measure only on the full-detail model
    const r = this.renderer.domElement.getBoundingClientRect();
    const ray = new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), this.camera);
    const hit = ray.intersectObject(this.model, true)[0];
    if (!hit) return;
    const starting = !this.firstPoint;
    if (starting) this.clearMeasure();   // one measurement at a time: a new first point removes the old one
    const dot = new THREE.Mesh(new THREE.SphereGeometry(this.radius * 0.008), new THREE.MeshBasicMaterial({ color: 0xc0392b, depthTest: false }));
    dot.position.copy(hit.point);
    dot.renderOrder = 2;
    this.scene.add(dot); this.measureObjs.push(dot);
    if (starting) {
      this.firstPoint = hit.point.clone();
      this.onMeasure(null);
      return;
    }
    const a = this.firstPoint, b = hit.point;
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: 0xc0392b, depthTest: false }));
    line.renderOrder = 2;
    this.scene.add(line); this.measureObjs.push(line);
    const d = a.distanceTo(b), dh = Math.abs(b.y - a.y);
    const el = document.createElement('div');
    el.className = 'mlabel';
    el.textContent = `${fmt(d)} (${t('height difference {d}', { d: fmt(dh) })})`;
    const lab = new CSS2DObject(el);
    lab.position.copy(a).lerp(b, 0.5);
    this.scene.add(lab); this.measureObjs.push(lab);
    this.firstPoint = null;
    this.onMeasure({ distance: d, height: dh });
  }

  /** JPEG snapshot of the current view (used to make catalogue thumbnails). */
  snapshot(quality = 0.82) {
    this.renderer.render(this.scene, this.camera);
    return this.renderer.domElement.toDataURL('image/jpeg', quality);
  }

  dispose() {
    this.disposed = true;
    clearTimeout(this.occTimer);
    this.renderer.setAnimationLoop(null);
    this.ro.disconnect();
    this.controls.dispose();
    this.clearMeasure();
    disposeTree(this.scene);
    this.occluder = null;
    this.markers.forEach(m => m.element.remove());
    this.renderer.dispose();
    this.renderer.forceContextLoss();
    this.el.innerHTML = '';
  }
}

export const fmt = m => m >= 1000 ? `${num(m / 1000, 2)} km` : m >= 10 ? `${num(m, 1)} m` : `${num(m, 2)} m`;

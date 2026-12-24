// "Open your own model": view a 3D file from your own computer with the same viewer and tools.
// The file is read in the browser only (object URL) – nothing is uploaded, so no server is needed.
import { esc, toast } from '../components/ui.js';
import { t, num, lang } from '../i18n.js';

const MAX_MB = 300;   // larger files usually crash phone and laptop browsers

export function openPage(root) {
  root.innerHTML = `
    <h1>${t('Open your own model')}</h1>
    <p class="lead">${t('View a 3D model from your own computer with the same tools as the geosites: turn, zoom, measure and full screen.')}</p>
    <div class="dropzone" tabindex="0" role="button" aria-describedby="drop-help">
      <input type="file" accept=".glb,.gltf" hidden>
      <b>${t('Drop a .glb file here')}</b><span>${t(' or click to choose a file')}</span>
      <p id="drop-help" class="muted small">${t('Your file stays on this device: it is opened in your browser and not uploaded anywhere. Closing or leaving the page removes it.')}</p>
    </div>
    <div class="own" hidden>
      <div class="viewer" id="viewer">
        <div class="stage" role="img" aria-label="${t('Interactive 3D view of your own model')}"></div>
        <div class="loading"><div class="loading-box"><div class="bar"><i></i></div><span>${t('Opening model…')}</span></div></div>
        <div class="tools" role="toolbar" aria-label="${t('Viewer tools')}">
          <button data-t="reset" title="${t('Back to start view')}" aria-label="${t('Back to start view')}"><svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v5h5"/></svg></button>
          <button data-t="measure" aria-pressed="false" disabled title="${t("Tick 'The model is in metres' to measure")}" aria-label="${t('Measure')}"><svg viewBox="0 0 24 24"><path d="M3 17 17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/></svg></button>
          <button data-t="full" title="${t('Full screen')}" aria-label="${t('Full screen')}"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
        </div>
        <div class="hint">${t(matchMedia('(pointer: coarse)').matches ? 'Drag to turn · pinch to zoom' : 'Drag to turn · scroll to zoom · right-drag to move')}</div>
        <div class="measure-bar" hidden><span>${t('Click two points on the model.')}</span> <button class="btn small" data-t="measure-off">${t('Done')}</button></div>
      </div>
      <div class="own-info">
        <dl class="kv"></dl>
        <label class="check"><input type="checkbox" class="metres"> ${t('The model is in metres (switches on measuring)')}</label>
        <p class="muted small">${t('glTF files have no fixed unit. Many scanning apps (for example Scaniverse or Polycam) export in metres; tick the box only if you know the scale is real.')}</p>
        <p><button class="btn" data-t="another">${t('Open another file')}</button></p>
      </div>
    </div>
    <div class="prose">
      <h2>${t('Which files work?')}</h2>
      <ul><li>${t('<b>.glb</b> (glTF binary), the usual export of scanning and photogrammetry apps and of Sketchfab downloads. Draco and Meshopt compression are supported.')}</li>
          <li>${t('<b>.gltf</b> only if textures are embedded in the file; a .gltf with separate image files cannot be opened this way.')}</li>
          <li>${t('Other formats (OBJ, PLY, LAS) can be converted to .glb with free tools such as Blender.')}</li>
          <li>${t('Files over about 100 MB may be slow, especially on phones.')}</li></ul>
    </div>`;

  const drop = root.querySelector('.dropzone'), input = drop.querySelector('input');
  const own = root.querySelector('.own'), vEl = root.querySelector('#viewer');
  const metres = root.querySelector('.metres'), measureBtn = vEl.querySelector('[data-t=measure]');
  const mbar = vEl.querySelector('.measure-bar');
  let viewer = null, url = null;

  function close() {
    viewer?.dispose(); viewer = null;
    if (url) URL.revokeObjectURL(url);
    url = null;
  }

  function setMeasure(on) {
    viewer?.setMeasure(on);
    mbar.hidden = !on;
    measureBtn.setAttribute('aria-pressed', on);
    if (on) mbar.querySelector('span').textContent = t('Click two points on the model.');
  }

  async function open(file) {
    if (!file) return;
    if (!/\.(glb|gltf)$/i.test(file.name)) { toast(t('Please choose a .glb or .gltf file')); return; }
    if (file.size > MAX_MB * 1e6) { toast(t('This file is larger than {mb} MB – too big to open in a browser', { mb: MAX_MB })); return; }
    close();
    setMeasure(false);
    metres.checked = false;
    measureBtn.disabled = true;
    drop.hidden = true; own.hidden = false;
    // the viewer needs a fresh stage and loading screen each time
    vEl.querySelector('.stage').replaceWith(Object.assign(document.createElement('div'), { className: 'stage' }));
    vEl.querySelector('.stage').setAttribute('role', 'img');
    vEl.querySelector('.stage').setAttribute('aria-label', t('Interactive 3D view of {name}', { name: file.name }));
    if (!vEl.querySelector('.loading')) vEl.insertAdjacentHTML('afterbegin', `<div class="loading"><div class="loading-box"><div class="bar"><i></i></div><span>${t('Opening model…')}</span></div></div>`);
    vEl.classList.remove('ready');
    url = URL.createObjectURL(file);
    const { GeoViewer } = await import('./viewer.js');   // three.js loads only when a file is opened
    viewer = new GeoViewer(vEl.querySelector('.stage'), {
      onMeasure: m => { mbar.querySelector('span').textContent = t(m ? 'Click a new point to measure again.' : 'Now click the second point.'); },
    });
    const site = { model: { file: url }, annotations: [], view: { azimuth_deg: 0, elevation_deg: 15 } };
    const t0 = performance.now();
    try {
      await viewer.load(site, { onProgress: (_, got, total) => { const b = vEl.querySelector('.loading .bar i'); if (b && total) b.style.width = `${got / total * 100}%`; } });
    } catch (e) {
      console.error(e);
      close();
      own.hidden = true; drop.hidden = false;
      toast(t('This file could not be opened. A .gltf file with separate texture files is a common cause – try a .glb.'));
      return;
    }
    vEl.querySelector('.loading')?.remove();
    vEl.classList.add('ready');
    const size = viewer.size();
    root.querySelector('.own-info .kv').innerHTML = `
      <dt>${t('File')}</dt><dd>${esc(file.name)}</dd>
      <dt>${t('File size')}</dt><dd>${num(file.size / 1e6)} MB</dd>
      <dt>${t('Triangles')}</dt><dd>${viewer.triangles().toLocaleString(lang)}</dd>
      <dt>${t('Size')}</dt><dd>${size.map(v => String(+v.toPrecision(3)).replace('.', lang === 'hu' ? ',' : '.')).join(' × ')} ${t('units')} <span class="muted">${t('(= metres if the model is in metres)')}</span></dd>
      <dt>${t('Opened in')}</dt><dd>${num((performance.now() - t0) / 1000)} s</dd>`;
  }

  drop.addEventListener('click', () => input.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); } });
  input.addEventListener('change', () => { open(input.files[0]); input.value = ''; });
  // dropping works anywhere on the page, not only on the box
  const over = e => { e.preventDefault(); drop.classList.add('over'); };
  const leave = () => drop.classList.remove('over');
  const dropped = e => { e.preventDefault(); leave(); open(e.dataTransfer.files[0]); };
  addEventListener('dragover', over);
  addEventListener('dragleave', leave);
  addEventListener('drop', dropped);

  metres.addEventListener('change', () => {
    measureBtn.disabled = !metres.checked;
    measureBtn.title = t(metres.checked ? 'Measure a distance' : "Tick 'The model is in metres' to measure");
    if (!metres.checked) setMeasure(false);
  });
  root.addEventListener('click', e => {
    const t = e.target.closest('[data-t]')?.dataset.t;
    if (t === 'reset') viewer?.reset();
    if (t === 'measure') setMeasure(measureBtn.getAttribute('aria-pressed') !== 'true');
    if (t === 'measure-off') setMeasure(false);
    if (t === 'full') document.fullscreenElement ? document.exitFullscreen() : vEl.requestFullscreen?.();
    if (t === 'another') input.click();
  });
  if (!document.fullscreenEnabled) vEl.querySelector('[data-t=full]').remove();
  const onKey = e => { if (e.key === 'Escape') setMeasure(false); };
  addEventListener('keydown', onKey);

  return () => {
    close();
    removeEventListener('dragover', over); removeEventListener('dragleave', leave); removeEventListener('drop', dropped);
    removeEventListener('keydown', onKey);
  };
}

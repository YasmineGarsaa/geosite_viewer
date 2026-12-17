// Site page: 3D viewer + guided tour + tools + information tabs (About / Geology / Data & licence).
import { GeoViewer } from './viewer.js';
import { miniMap } from '../map/map.js';
import { esc, toast } from '../components/ui.js';

const ICON = {
  reset: '<svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v5h5"/></svg>',
  labels: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="7"/><path d="M12 9v6"/></svg>',
  measure: '<svg viewBox="0 0 24 24"><path d="M3 17 17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/></svg>',
  full: '<svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
  share: '<svg viewBox="0 0 24 24"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
};

export async function sitePage(root, id, startStep) {
  root.innerHTML = '<p class="muted">Loading…</p>';
  const res = await fetch(`data/sites/${id}.json`);
  if (!res.ok) { root.innerHTML = `<h1>Site not found</h1><p><a href="#/sites">Back to all geosites</a></p>`; return () => {}; }
  const s = await res.json();
  const n = s.annotations.length;
  const measurable = s.model.measurable;

  root.innerHTML = `
    <p class="crumbs"><a href="#/sites">← All geosites</a> · ${esc(s.country)}</p>
    <h1 class="site-title">${esc(s.name)} ${s.name_local && s.name_local !== s.name ? `<small>${esc(s.name_local)}</small>` : ''}</h1>
    <div class="site">
      <section class="viewer-col">
        <div class="viewer" id="viewer">
          <div class="stage"></div>
          <div class="loading"><div class="bar"><i></i></div><span>Loading 3D model (${s.model.file_size_mb} MB)…</span></div>
          <div class="tools" role="toolbar" aria-label="Viewer tools">
            <button data-t="reset" title="Back to start view" aria-label="Back to start view">${ICON.reset}</button>
            <button data-t="labels" title="Hide points" aria-label="Show or hide points" aria-pressed="true">${ICON.labels}</button>
            <button data-t="measure" ${measurable ? '' : 'disabled'} aria-pressed="false"
              title="${measurable ? 'Measure a distance' : 'Measuring is not available: this model has no real scale'}" aria-label="Measure">${ICON.measure}</button>
            <button data-t="full" title="Full screen" aria-label="Full screen">${ICON.full}</button>
            <button data-t="share" title="Copy link to this view" aria-label="Copy link">${ICON.share}</button>
          </div>
          <div class="hint">${matchMedia('(pointer: coarse)').matches ? 'Drag to turn · pinch to zoom' : 'Drag to turn · scroll to zoom · right-drag to move'}</div>
          <div class="measure-bar" hidden><span>Click two points on the model.</span> <button class="btn small" data-t="measure-off">Done</button></div>
        </div>
        <div class="tour" aria-live="polite"></div>
      </section>
      <aside class="info">
        <div class="tabs" role="tablist">
          <button role="tab" data-tab="about" aria-selected="true">About</button>
          <button role="tab" data-tab="geology" aria-selected="false">Geology</button>
          <button role="tab" data-tab="data" aria-selected="false">Data &amp; licence</button>
        </div>
        <div class="tab" data-panel="about">
          <p>${esc(s.text_public)}</p>
          <dl class="kv"><dt>Where</dt><dd>${esc(s.region)}, ${esc(s.country)}</dd>
            <dt>Protected</dt><dd>${s.protection.map(esc).join('<br>')}</dd></dl>
          <div class="minimap"></div>
          <p class="muted small">${esc(s.location.note)}</p>
        </div>
        <div class="tab" data-panel="geology" hidden>
          <dl class="kv"><dt>Rock</dt><dd>${esc(s.geology.rock)}</dd><dt>Age</dt><dd>${esc(s.geology.age)}</dd>
            <dt>Type</dt><dd>${esc(s.site_type)}</dd></dl>
          <h3>How it formed</h3><p>${esc(s.geology.process)}</p>
          <h3>In more depth</h3><p>${esc(s.text_student)}</p>
        </div>
        <div class="tab" data-panel="data" hidden>
          <dl class="kv">
            <dt>3D model</dt><dd>${esc(s.credit.author)}</dd>
            <dt>Licence</dt><dd><a href="${s.credit.license.url}" target="_blank" rel="noopener">${esc(s.credit.license.name)}</a></dd>
            <dt>Original</dt><dd><a href="${s.credit.source}" target="_blank" rel="noopener">Sketchfab</a> (compressed for the web)</dd>
            <dt>Method</dt><dd>${esc(s.model.method)}</dd>
            <dt>Scale</dt><dd>${measurable ? `Real size in metres (about ${s.model.size_m.map(v => v >= 1000 ? (v / 1000).toFixed(1) + ' km' : v.toFixed(v < 10 ? 1 : 0) + ' m').join(' × ')})` : 'No real scale – measuring is switched off'}</dd>
            <dt>File size</dt><dd>${s.model.file_size_mb} MB</dd>
          </dl>
          <h3>Sources</h3>
          <ul class="sources">${s.sources.map(u => `<li><a href="${u}" target="_blank" rel="noopener">${esc(new URL(u).hostname.replace('www.', ''))}</a></li>`).join('')}</ul>
          <p class="note">Prototype: texts are drafts and locations approximate (updated ${esc(s.status.updated)}).</p>
        </div>
      </aside>
    </div>`;

  // ---- tabs
  const tabs = root.querySelectorAll('[role=tab]');
  tabs.forEach(t => t.addEventListener('click', () => {
    tabs.forEach(o => o.setAttribute('aria-selected', o === t));
    root.querySelectorAll('.tab').forEach(p => { p.hidden = p.dataset.panel !== t.dataset.tab; });
  }));
  const cleanMap = miniMap(root.querySelector('.minimap'), s);

  // ---- viewer
  const vEl = root.querySelector('#viewer');
  const bar = vEl.querySelector('.bar i'), loadText = vEl.querySelector('.loading span');
  let step = 0;
  const viewer = new GeoViewer(vEl.querySelector('.stage'), {
    onMarker: i => go(i + 1),
    onMeasure: m => { vEl.querySelector('.measure-bar span').textContent = m ? 'Click a new point to measure again.' : 'Now click the second point.'; },
  });
  const t0 = performance.now();
  viewer.load(s, (got, total) => {
    const tot = total || s.model.file_size_mb * 1e6;
    bar.style.width = `${Math.min(100, got / tot * 100)}%`;
    loadText.textContent = `Loading 3D model… ${(got / 1e6).toFixed(1)} of ${(tot / 1e6).toFixed(1)} MB`;
  }).then(() => {
    vEl.querySelector('.loading').remove();
    vEl.classList.add('ready');
    window.__geoLoadMs = Math.round(performance.now() - t0);   // for the performance tests
    if (startStep) go(startStep);
  }).catch(e => {
    loadText.textContent = 'The 3D model could not be loaded. Check the connection and reload the page.';
    console.error(e);
  });

  // ---- guided tour
  const tour = root.querySelector('.tour');
  function go(k) {
    step = Math.max(0, Math.min(n, k));
    viewer.setActive(step - 1);
    if (step === 0) {
      tour.innerHTML = `<div class="tour-head"><b>Guided tour</b><span class="muted">${n} points</span></div>
        <p>Follow ${n} numbered points on the model, or click any number on the model.</p>
        <div class="row"><span></span><button class="btn solid" data-go="1">Start tour ›</button></div>`;
    } else {
      const a = s.annotations[step - 1];
      tour.innerHTML = `<div class="tour-head"><b>${step} / ${n} · ${esc(a.title)}</b>
          <span class="dots">${s.annotations.map((_, i) => `<button class="dot ${i === step - 1 ? 'on' : ''}" data-go="${i + 1}" aria-label="Point ${i + 1}"></button>`).join('')}</span></div>
        <p>${esc(a.text)}</p>
        <div class="row"><button class="btn" data-go="${step - 1}">‹ ${step === 1 ? 'Overview' : 'Previous'}</button>
          ${step < n ? `<button class="btn solid" data-go="${step + 1}">Next ›</button>` : `<button class="btn solid" data-go="0">Finish</button>`}</div>`;
      viewer.focus(step - 1);
    }
    if (step === 0 && k === 0) viewer.reset();
    history.replaceState(null, '', `#/site/${id}${step ? '/' + step : ''}`);
  }
  tour.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) go(+b.dataset.go); });
  go(0);

  // ---- tools
  let labelsOn = true;
  const mbar = vEl.querySelector('.measure-bar');
  const setMeasure = on => {
    viewer.setMeasure(on);
    mbar.hidden = !on;
    vEl.querySelector('[data-t=measure]').setAttribute('aria-pressed', on);
    if (on) mbar.querySelector('span').textContent = 'Click two points on the model.';
  };
  vEl.addEventListener('click', e => {
    const b = e.target.closest('[data-t]');
    if (!b) return;
    const t = b.dataset.t;
    if (t === 'reset') { go(0); viewer.reset(); }
    if (t === 'labels') { labelsOn = !labelsOn; viewer.setLabels(labelsOn); b.setAttribute('aria-pressed', labelsOn); b.title = labelsOn ? 'Hide points' : 'Show points'; }
    if (t === 'measure') setMeasure(b.getAttribute('aria-pressed') !== 'true');
    if (t === 'measure-off') setMeasure(false);
    if (t === 'full') document.fullscreenElement ? document.exitFullscreen() : vEl.requestFullscreen?.();
    if (t === 'share') navigator.clipboard?.writeText(location.href).then(() => toast('Link copied'), () => toast(location.href));
  });
  if (!document.fullscreenEnabled) vEl.querySelector('[data-t=full]').remove();

  const onKey = e => {
    if (e.target.closest('input,select,textarea')) return;
    if (e.key === 'ArrowRight') go(step + 1);
    if (e.key === 'ArrowLeft') go(step - 1);
    if (e.key === 'Escape') setMeasure(false);
  };
  addEventListener('keydown', onKey);

  return () => { removeEventListener('keydown', onKey); viewer.dispose(); cleanMap(); };
}

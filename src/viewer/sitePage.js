// Site page: 3D viewer + guided tour + tools + information tabs (About / Geology / Data & licence).
import { chooseDetail } from './detail.js';
import { getSite, fileUrl } from '../data/store.js';
import { esc, toast } from '../components/ui.js';
import { t, num, lang } from '../i18n.js';
import { offlinePossible, isSaved, saveSite } from '../offline.js';

const ICON = {
  reset: '<svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v5h5"/></svg>',
  labels: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="7"/><path d="M12 9v6"/></svg>',
  measure: '<svg viewBox="0 0 24 24"><path d="M3 17 17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/></svg>',
  full: '<svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
  share: '<svg viewBox="0 0 24 24"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
};

export async function sitePage(root, id, startPart, isCurrent = () => true) {
  // the last part of the address: a tour point (2), optionally with a saved view (2@0.12,0.4,…; see viewer.getView)
  const [stepText, startView] = String(startPart).split('@');
  const startStep = parseInt(stepText) || 0;
  root.innerHTML = `<p class="muted">${t('Loading…')}</p>`;
  const s = await getSite(id);
  if (!isCurrent()) return () => {};   // the user has already moved on
  if (!s) { root.innerHTML = `<h1>${t('Site not found')}</h1><p><a href="#/sites">${t('Back to all geosites')}</a></p>`; return () => {}; }
  const n = s.annotations.length;
  const measurable = s.model.measurable;
  const version = chooseDetail(s.model);   // 'mobile' (lighter model) on phones and tablets, 'full' on computers
  const mainMb = version === 'mobile' ? s.model.mobile_size_mb : s.model.file_size_mb;

  root.innerHTML = `
    <p class="crumbs"><a href="#/sites">${t('← All geosites')}</a> · ${esc(t(s.country))}</p>
    <h1 class="site-title">${esc(s.name)} ${s.name_local && s.name_local !== s.name && !(lang === 'hu' && s.country === 'Hungary') ? `<small>${esc(s.name_local)}</small>` : ''}</h1>
    <div class="site">
      <section class="viewer-col">
        <div class="viewer" id="viewer">
          <div class="stage" role="img" aria-label="${esc(t('Interactive 3D model of {name}. The guided tour below describes the numbered points in text.', { name: s.name }))}"></div>
          <div class="loading"><img class="poster" src="${s.poster}" alt="" onerror="this.remove()">
            <div class="loading-box"><div class="bar"><i></i></div><span>${t('Loading 3D model…')}</span></div></div>
          <div class="detail-badge" hidden><span>${t('Loading more detail…')}</span><div class="bar"><i></i></div></div>
          <div class="tools" role="toolbar" aria-label="${t('Viewer tools')}">
            <button data-t="reset" title="${t('Back to start view')}" aria-label="${t('Back to start view')}">${ICON.reset}</button>
            <button data-t="labels" title="${t('Hide points')}" aria-label="${t('Show or hide points')}" aria-pressed="true">${ICON.labels}</button>
            <button data-t="measure" ${measurable ? '' : 'disabled'} aria-pressed="false"
              title="${measurable ? t('Measure a distance') : t('Measuring is not available: this model has no real scale')}" aria-label="${t('Measure')}">${ICON.measure}</button>
            <button data-t="full" title="${t('Full screen')}" aria-label="${t('Full screen')}">${ICON.full}</button>
            <button data-t="share" title="${t('Copy link to this view')}" aria-label="${t('Copy link')}">${ICON.share}</button>
          </div>
          <div class="hint">${t(matchMedia('(pointer: coarse)').matches ? 'Drag to turn · pinch to zoom' : 'Drag to turn · scroll to zoom · right-drag to move')}</div>
          <div class="measure-bar" hidden><span>${t('Click two points on the model.')}</span> <button class="btn small" data-t="measure-off">${t('Done')}</button></div>
        </div>
        <div class="tour" aria-live="polite"></div>
      </section>
      <aside class="info">
        <div class="tabs" role="tablist">
          <button role="tab" id="tab-about" aria-controls="panel-about" data-tab="about" aria-selected="true">${t('About|tab')}</button>
          <button role="tab" id="tab-geology" aria-controls="panel-geology" data-tab="geology" aria-selected="false">${t('Geology')}</button>
          <button role="tab" id="tab-data" aria-controls="panel-data" data-tab="data" aria-selected="false">${t('Data &amp; licence')}</button>
        </div>
        <div class="tab" role="tabpanel" id="panel-about" aria-labelledby="tab-about" data-panel="about">
          <p>${esc(s.text_public)}</p>
          ${offlinePossible ? `<div class="offline-box"><button class="btn small" data-offline>${t('Save for offline use')}</button>
            <span class="muted small">${t('Going to the site? Save it now ({mb} MB) to use it without internet.', { mb: num((version === 'mobile' ? s.model.mobile_size_mb : s.model.file_size_mb) + (s.model.preview_size_mb || 0)) })}</span></div>` : ''}
          <dl class="kv"><dt>${t('Where')}</dt><dd>${esc(s.region)}, ${esc(t(s.country))}</dd>
            <dt>${t('Protected')}</dt><dd>${s.protection.map(esc).join('<br>')}</dd></dl>
          ${(s.photos || []).length ? `<div class="photos">${s.photos.map(ph => `
            <figure><a href="${ph.source}" target="_blank" rel="noopener"><img src="${ph.file}" alt="${esc(ph.caption)}" loading="lazy"></a>
              <figcaption>${esc(ph.caption)}<br><small>${t('Photo')}: ${esc(ph.author)} · <a href="${ph.license_url}" target="_blank" rel="noopener">${esc(ph.license)}</a> · Wikimedia Commons</small></figcaption></figure>`).join('')}</div>` : ''}
          <div class="minimap"></div>
          <p class="muted small">${esc(s.location.note)}</p>
        </div>
        <div class="tab" role="tabpanel" id="panel-geology" aria-labelledby="tab-geology" data-panel="geology" hidden>
          <dl class="kv"><dt>${t('Rock')}</dt><dd>${esc(s.geology.rock)}</dd><dt>${t('Age')}</dt><dd>${esc(s.geology.age)}</dd>
            <dt>${t('Type')}</dt><dd>${esc(s.site_type)}</dd></dl>
          <h3>${t('How it formed')}</h3><p>${esc(s.geology.process)}</p>
          <h3>${t('In more depth')}</h3><p>${esc(s.text_student)}</p>
        </div>
        <div class="tab" role="tabpanel" id="panel-data" aria-labelledby="tab-data" data-panel="data" hidden>
          <dl class="kv">
            <dt>${t('3D model')}</dt><dd>${esc(s.credit.author)}</dd>
            <dt>${t('Licence')}</dt><dd><a href="${s.credit.license.url}" target="_blank" rel="noopener">${esc(s.credit.license.name)}</a></dd>
            <dt>${t('Original')}</dt><dd><a href="${s.credit.source}" target="_blank" rel="noopener">Sketchfab</a> ${t('(compressed for the web)')}</dd>
            <dt>${t('Method')}</dt><dd>${esc(s.model.method)}</dd>
            <dt>${t('Scale')}</dt><dd>${measurable ? t('Real size in metres (about {size})', { size: s.model.size_m.map(v => v >= 1000 ? num(v / 1000, 1) + ' km' : num(v, v < 10 ? 1 : 0) + ' m').join(' × ') }) : t('No real scale – measuring is switched off')}</dd>
            <dt>${t('File size')}</dt><dd>${num(s.model.file_size_mb)} MB${s.model.mobile ? ` (${t('phone and tablet version: {mb} MB, half the triangles, smaller textures', { mb: num(s.model.mobile_size_mb) })})<br><span class="muted small">${t('Shown on this device')}: ${t(version === 'mobile' ? 'phone and tablet version' : 'full version')}</span>` : ''}</dd>
          </dl>
          <h3>${t('QR code')}</h3>
          <p class="qr-row"><img src="${fileUrl(`qr/${s.id}.svg`)}" alt="${esc(t('QR code that opens this geosite'))}" width="96" height="96" loading="lazy">
            <span>${t('For signs at the site: the code opens this page on a phone.')}<br><a href="#/sign/${s.id}">${t('Print a sign with a QR code')}</a></span></p>
          <h3>${t('Sources')}</h3>
          <ul class="sources">${s.sources.map(u => `<li><a href="${u}" target="_blank" rel="noopener">${esc(new URL(u).hostname.replace('www.', ''))}</a></li>`).join('')}</ul>
          <p class="note">${t('Prototype: texts checked against the sources above, not yet reviewed by a geologist (updated {date}).', { date: esc(s.status.updated) })}</p>
        </div>
      </aside>
    </div>`;

  // ---- save for offline use
  const offBtn = root.querySelector('[data-offline]');
  const markSaved = () => { offBtn.disabled = true; offBtn.textContent = t('✓ Saved on this device'); offBtn.nextElementSibling.textContent = t('This site also opens without internet.'); };
  if (offBtn) {
    isSaved(s, version).then(yes => { if (yes && offBtn.isConnected) markSaved(); });
    offBtn.addEventListener('click', async () => {
      offBtn.disabled = true;
      try {
        await saveSite(s, version, (d, n) => { offBtn.textContent = t('Saving… {p} %', { p: Math.round(d / n * 100) }); });
        markSaved();
      } catch (e) {
        console.error(e);
        offBtn.disabled = false; offBtn.textContent = t('Save for offline use');
        toast(t('Saving failed. Check the internet connection and try again.'));
      }
    });
  }

  // ---- tabs
  const tabs = root.querySelectorAll('[role=tab]');
  tabs.forEach(t => t.addEventListener('click', () => {
    tabs.forEach(o => o.setAttribute('aria-selected', o === t));
    root.querySelectorAll('.tab').forEach(p => { p.hidden = p.dataset.panel !== t.dataset.tab; });
  }));
  // the page is shown first; the map library and the 3D library load right after it
  let cleanMap = () => {}, gone = false;
  const mapEl = root.querySelector('.minimap');
  import('../map/map.js').then(m => { if (!gone && isCurrent() && mapEl.isConnected) cleanMap = m.miniMap(mapEl, s); });
  const { GeoViewer } = await import('./viewer.js');
  if (!isCurrent()) { gone = true; cleanMap(); return () => {}; }

  // ---- viewer
  const vEl = root.querySelector('#viewer');
  const bar = vEl.querySelector('.bar i'), loadText = vEl.querySelector('.loading span');
  let step = 0;
  // a message over the viewer, with a button that opens this page again (no full reload, so the app stays loaded)
  const problem = text => {
    vEl.querySelector('.loading, .problem')?.remove();
    vEl.insertAdjacentHTML('beforeend', `<div class="loading problem" role="alert"><img class="poster" src="${s.poster}" alt="" onerror="this.remove()">
      <div class="loading-box"><span>${text}</span> <button class="btn small solid" data-t="retry">${t('Try again')}</button></div></div>`);
    vEl.querySelector('[data-t=retry]').onclick = () => dispatchEvent(new HashChangeEvent('hashchange'));
  };
  let viewer;
  try {
    viewer = new GeoViewer(vEl.querySelector('.stage'), {
      onMarker: i => go(i + 1),
      onMeasure: m => { vEl.querySelector('.measure-bar span').textContent = t(m ? 'Click a new point to measure again.' : 'Now click the second point.'); },
      onContextLost: () => problem(t('The 3D view stopped, probably because the device ran low on graphics memory.')),
    });
  } catch (e) {
    // no WebGL (switched off, very old device or browser): the texts, tour and photos still work
    console.error(e);
    viewer = { load: () => new Promise(() => {}), dispose() {}, focus() {}, reset() {}, setActive() {}, setLabels() {}, setMeasure() {} };
    vEl.querySelector('.loading-box').innerHTML = `<span>${t('This browser or device cannot show 3D models (WebGL is off or not supported).<br>You can still read about the site and follow the tour below.')}</span>`;
    vEl.querySelector('.tools').style.display = 'none';
    viewer.noWebGL = true;
  }
  window.__viewer = viewer;   // for automated tests
  const t0 = performance.now();
  window.__geoT0 = t0;   // for the performance tests: time from opening the page until the viewer starts
  const badge = vEl.querySelector('.detail-badge'), badgeBar = badge.querySelector('.bar i');
  const measureBtn = vEl.querySelector('[data-t=measure]');
  if (measurable) { measureBtn.disabled = true; measureBtn.title = t('Measuring is available when the full model has loaded'); }
  let shown = false;
  const firstView = () => {            // the model (preview or full) is visible: hide the loading screen
    if (shown) return;
    shown = true;
    vEl.querySelector('.loading')?.remove();
    vEl.classList.add('ready');
    window.__geoFirstViewMs = Math.round(performance.now() - t0);   // for the performance tests
    if (startView) { go(startStep, false); if (!viewer.setView(startView)) go(startStep); }   // a damaged view: normal tour point
    else if (startStep) go(startStep);
  };
  viewer.load(s, {
    onProgress: (stage, got, total) => {
      const tot = total || (stage === 'preview' ? s.model.preview_size_mb : mainMb) * 1e6;
      const pct = `${Math.min(100, got / tot * 100)}%`;
      if (!shown) { bar.style.width = pct; loadText.textContent = t('Loading 3D model… {got} of {total} MB', { got: num(got / 1e6), total: num(tot / 1e6) }); }
      else badgeBar.style.width = pct;
    },
    onPreview: () => { firstView(); badge.hidden = false; },
  }).then(() => {
    firstView();
    badge.hidden = true;
    window.__geoLoadMs = Math.round(performance.now() - t0);   // full model shown
    showTiming();
    if (measurable) { measureBtn.disabled = false; measureBtn.title = t('Measure a distance'); }
  }).catch(e => {
    console.error(e);
    if (!isCurrent()) return;
    if (shown) {   // the simpler preview is on screen, only the detailed model failed
      badge.querySelector('span').innerHTML = `${t('More detail could not be loaded.')} <button class="linkbtn" data-t="retry">${t('Try again')}</button>`;
      badge.querySelector('.bar').hidden = true;
      badge.querySelector('[data-t=retry]').onclick = () => dispatchEvent(new HashChangeEvent('hashchange'));
    } else problem(t('The 3D model could not be loaded. Check the internet connection.'));
  });

  // ?timing=1 in the address: show load times on the page (for phone tests, where the console is hard to reach)
  function showTiming() {
    if (!new URLSearchParams(location.search).has('timing')) return;
    const box = document.createElement('div');
    box.className = 'timing';
    const load = `First view ${(window.__geoFirstViewMs / 1000).toFixed(1)} s · ${version} model ${(window.__geoLoadMs / 1000).toFixed(1)} s (${mainMb} MB)`;
    vEl.appendChild(box);
    viewer.fps = null;   // start counting frames from the moment the main model is shown
    const show = () => {
      const f = viewer.fps;
      box.textContent = load + (f && f.now ? ` · ${f.now} fps (lowest ${f.low === Infinity ? '–' : f.low})` : '');
    };
    show();
    const timer = setInterval(() => { if (!box.isConnected) clearInterval(timer); else show(); }, 1000);
  }

  // ---- guided tour
  const tour = root.querySelector('.tour');
  function go(k, fly = true) {   // fly = false: only change the tour text, keep the camera
    // the tour box is redrawn below; remember whether a keyboard user was inside it
    const hadFocus = tour.contains(document.activeElement);
    step = Math.max(0, Math.min(n, k));
    viewer.setActive(step - 1);
    if (step === 0) {
      tour.innerHTML = `<div class="tour-head"><b>${t('Guided tour')}</b><span class="muted">${t('{n} points', { n })}</span></div>
        <p>${t('Follow {n} numbered points on the model, or click any number on the model.', { n })}</p>
        <div class="row"><span></span><button class="btn solid" data-go="1">${t('Start tour ›')}</button></div>`;
    } else {
      const a = s.annotations[step - 1];
      tour.innerHTML = `<div class="tour-head"><b>${step} / ${n} · ${esc(a.title)}</b>
          <span class="dots">${s.annotations.map((_, i) => `<button class="dot ${i === step - 1 ? 'on' : ''}" data-go="${i + 1}" aria-label="${t('Point {n}', { n: i + 1 })}"></button>`).join('')}</span></div>
        <p>${esc(a.text)}</p>
        <div class="row"><button class="btn" data-go="${step - 1}">‹ ${t(step === 1 ? 'Overview' : 'Previous')}</button>
          ${step < n ? `<button class="btn solid" data-go="${step + 1}">${t('Next ›')}</button>` : `<button class="btn solid" data-go="0">${t('Finish')}</button>`}</div>`;
      if (fly) viewer.focus(step - 1);
    }
    if (hadFocus) {
      // keep focus in the tour: on the main button (Next / Finish / Start tour)
      (tour.querySelector('.btn.solid') || tour.querySelector('button')).focus();
    }
    if (step === 0 && k === 0 && fly) viewer.reset();
    history.replaceState(null, '', `#/site/${id}${step ? '/' + step : ''}`);
  }
  tour.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) go(+b.dataset.go); });
  go(viewer.noWebGL ? startStep : 0);   // without 3D a shared tour link still opens its point as text

  // ---- tools
  let labelsOn = true;
  const mbar = vEl.querySelector('.measure-bar');
  const setMeasure = on => {
    viewer.setMeasure(on);
    mbar.hidden = !on;
    vEl.querySelector('[data-t=measure]').setAttribute('aria-pressed', on);
    if (on) mbar.querySelector('span').textContent = t('Click two points on the model.');
  };
  vEl.addEventListener('click', e => {
    const b = e.target.closest('[data-t]');
    if (!b) return;
    const t = b.dataset.t;
    if (t === 'reset') { go(0); viewer.reset(); }
    if (t === 'labels') { labelsOn = !labelsOn; viewer.setLabels(labelsOn); b.setAttribute('aria-pressed', labelsOn); b.title = t(labelsOn ? 'Hide points' : 'Show points'); }
    if (t === 'measure') setMeasure(b.getAttribute('aria-pressed') !== 'true');
    if (t === 'measure-off') setMeasure(false);
    if (t === 'full') document.fullscreenElement ? document.exitFullscreen() : vEl.requestFullscreen?.();
    if (t === 'share') {
      // after the user has turned the model, the link also keeps this exact view
      const url = location.href.split('#')[0].split('?')[0] + (lang === 'hu' ? '?lang=hu' : '') + `#/site/${id}` + (viewer.moved ? `/${step}@${viewer.getView()}` : step ? `/${step}` : '');
      navigator.clipboard?.writeText(url).then(() => toast(t(viewer.moved ? 'Link to this view copied' : 'Link copied')), () => toast(url));
    }
  });
  if (!document.fullscreenEnabled) vEl.querySelector('[data-t=full]').remove();

  const onKey = e => {
    if (e.target.closest('input,select,textarea')) return;
    if (e.key === 'ArrowRight') go(step + 1);
    if (e.key === 'ArrowLeft') go(step - 1);
    if (e.key === 'Escape') setMeasure(false);
  };
  addEventListener('keydown', onKey);

  return () => { gone = true; removeEventListener('keydown', onKey); viewer.dispose(); cleanMap(); };
}

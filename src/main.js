// Geosite Viewer – entry point: loads the site index and switches pages by the address (#/...).
import './style.css';
import { listSites } from './data/store.js';
import { homePage, cataloguePage } from './catalogue/catalogue.js';
import { esc } from './components/ui.js';

const root = document.getElementById('app');
let sites = [], cleanup = null, routeId = 0;

function aboutPage(root) {
  root.innerHTML = `
    <h1>About</h1>
    <div class="prose">
      <p>Geosite Viewer shows geological heritage sites as interactive 3D models in the web browser.
         It is a prototype made for a master's thesis on web-based 3D geoheritage visualisation (2026–2027).</p>
      <h2>How to use it</h2>
      <ul><li>Drag to turn the model, scroll or pinch to zoom, right-drag or two fingers to move.</li>
          <li>Numbered points explain what you see; use <b>Start tour</b> or the arrow keys.</li>
          <li>The ruler measures distances on models that have a real scale.</li>
          <li><a href="#/open">Open your own model</a> views a .glb file from your computer with the same tools; the file is not uploaded.</li></ul>
      <h2>Data and licences</h2>
      <p>All 3D models are published on Sketchfab under the Creative Commons Attribution licence (CC BY 4.0)
         and were compressed for the web without changing their shape. Map data © OpenStreetMap contributors.</p>
      <ul>${sites.map(s => `<li><a href="#/site/${s.id}">${esc(s.name)}</a></li>`).join('')}</ul>
      <p class="note">Texts and locations were checked against the sources listed on each site page (December 2026). A review by a geologist is still to come.</p>
    </div>`;
}

async function route() {
  if (cleanup) { cleanup(); cleanup = null; }
  const id_ = ++routeId;
  // a page that finishes loading after the user has already moved on is closed at once
  const keep = fn => { if (id_ === routeId) cleanup = fn; else fn?.(); };
  const [page, id, step] = location.hash.replace(/^#\/?/, '').split('/');
  document.querySelectorAll('.nav a').forEach(a => a.classList.toggle('on', a.dataset.page === (page === 'site' ? 'sites' : page || 'home')));
  document.body.classList.remove('menu-open');
  burger.setAttribute('aria-expanded', 'false');
  document.body.dataset.page = page || 'home';
  scrollTo(0, 0);
  if (page === 'sites') cataloguePage(root, sites);
  else if (page === 'map') { const m = await import('./map/map.js'); if (id_ === routeId) keep(m.mapPage(root, sites)); }   // Leaflet loads only when needed
  else if (page === 'about') aboutPage(root);
  else if (page === 'open') { const m = await import('./viewer/openPage.js'); if (id_ === routeId) keep(m.openPage(root)); }   // view your own file (nothing is uploaded)
  else if (page === 'site' && id) { const m = await import('./viewer/sitePage.js'); if (id_ === routeId) keep(await m.sitePage(root, id, step || '', () => id_ === routeId)); }   // three.js loads only when needed
  else homePage(root, sites);
  if (id_ !== routeId) return;
  const h1 = root.querySelector('h1');
  document.title = h1 && page ? `${h1.childNodes[0].textContent.trim()} – Geosite Viewer` : 'Geosite Viewer';
}

const burger = document.querySelector('.burger');
burger.addEventListener('click', () => burger.setAttribute('aria-expanded', document.body.classList.toggle('menu-open')));
// skip link: move keyboard focus to the page content (the address bar's #… is used for page switching)
document.querySelector('.skip').addEventListener('click', e => { e.preventDefault(); root.focus(); });

listSites().then(all => {
  sites = all.filter(s => !s.reserve);
  addEventListener('hashchange', route);
  route();
}).catch(() => { root.innerHTML = '<p>Could not load the site list.</p>'; });

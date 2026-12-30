// Geosite Viewer – entry point: loads the site index and switches pages by the address (#/...).
import './style.css';
import { listSites } from './data/store.js';
import { homePage, cataloguePage, setQuery } from './catalogue/catalogue.js';
import { esc } from './components/ui.js';
import { lang, setLang, t } from './i18n.js';
import { registerOffline } from './offline.js';

const root = document.getElementById('app');
let sites = [], cleanup = null, routeId = 0;

function aboutPage(root) {
  const list = `<ul>${sites.map(s => `<li><a href="#/site/${s.id}">${esc(s.name)}</a></li>`).join('')}</ul>`;
  root.innerHTML = lang === 'hu' ? `
    <h1>Névjegy</h1>
    <div class="prose">
      <p>A Geosite Viewer földtani értékeket (geotópokat) mutat be interaktív 3D modellként a böngészőben.
         Prototípus, amely egy webes 3D geoörökség-megjelenítésről szóló mesterszakos szakdolgozathoz készült (2026–2027).</p>
      <h2>Használat</h2>
      <ul><li>Húzással forgatod a modellt, görgetéssel vagy két ujjal nagyítasz, jobb gombbal vagy két ujjal mozgatod.</li>
          <li>A számozott pontok elmagyarázzák, mit látsz; használd a <b>Túra indítása</b> gombot vagy a nyílbillentyűket.</li>
          <li>A vonalzóval távolságot mérhetsz a valódi méretű modelleken.</li>
          <li>A <a href="#/open">Saját modell</a> oldalon a számítógépeden lévő .glb fájlt ugyanezekkel az eszközökkel nézheted meg; a fájl nem töltődik fel.</li></ul>
      <h2>Billentyűzet és akadálymentesség</h2>
      <ul><li><b>Tab</b>: a gombok és a számozott pontok között lép, <b>Enter</b>: megnyitja a pontot.</li>
          <li><b>←</b> és <b>→</b>: előző és következő pont a túrán, <b>Esc</b>: befejezi a mérést.</li>
          <li>Minden oldal elején az „Ugrás a tartalomra” link átugorja a menüt.</li>
          <li>Minden modellnek és pontnak van szöveges leírása képernyőolvasókhoz, és az alkalmazás követi az eszköz „kevesebb mozgás” beállítását.</li></ul>
      <h2>Adatok és licencek</h2>
      <p>Minden 3D modell a Sketchfabon, Creative Commons Nevezd meg! licenccel (CC BY 4.0) jelent meg,
         és alakjuk megváltoztatása nélkül tömörítettük őket a webre. Térképadatok © OpenStreetMap közreműködők. A térképen beírt helyneveket az OpenStreetMap Nominatim szolgáltatása keresi meg, az útvonalat az OSRM számolja ki.</p>
      ${list}
      <p class="note">A szövegeket és a helyeket az egyes oldalakon felsorolt forrásokkal vetettük össze (2026. december).</p>
    </div>` : `
    <h1>About</h1>
    <div class="prose">
      <p>Geosite Viewer shows geological heritage sites as interactive 3D models in the web browser.
         It is a prototype made for a master's thesis on web-based 3D geoheritage visualisation (2026–2027).</p>
      <h2>How to use it</h2>
      <ul><li>Drag to turn the model, scroll or pinch to zoom, right-drag or two fingers to move.</li>
          <li>Numbered points explain what you see; use <b>Start tour</b> or the arrow keys.</li>
          <li>The ruler measures distances on models that have a real scale.</li>
          <li><a href="#/open">Open your own model</a> views a .glb file from your computer with the same tools; the file is not uploaded.</li></ul>
      <h2>Keyboard and accessibility</h2>
      <ul><li><b>Tab</b> moves through the buttons and the numbered points; <b>Enter</b> opens a point.</li>
          <li><b>←</b> and <b>→</b> go to the previous and next point of the tour; <b>Esc</b> ends measuring.</li>
          <li>A “Skip to content” link at the top of every page jumps past the menu.</li>
          <li>Every model and point has a text description for screen readers, and the app follows the device's “reduce motion” setting.</li></ul>
      <h2>Data and licences</h2>
      <p>All 3D models are published on Sketchfab under the Creative Commons Attribution licence (CC BY 4.0)
         and were compressed for the web without changing their shape. Map data © OpenStreetMap contributors. Place names typed in the map search are looked up with OpenStreetMap's Nominatim service, and the route to the nearest geosite is calculated with OSRM.</p>
      ${list}
      <p class="note">Texts and locations were checked against the sources listed on each site page (December 2026).</p>
    </div>`;
}

async function route() {
  if (cleanup) { cleanup(); cleanup = null; }
  const id_ = ++routeId;
  // a page that finishes loading after the user has already moved on is closed at once
  const keep = fn => { if (id_ === routeId) cleanup = fn; else fn?.(); };
  const [page, id, step] = location.hash.replace(/^#\/?/, '').split('/');
  document.querySelectorAll('.nav a').forEach(a => a.classList.toggle('on', a.dataset.page === (page === 'site' || page === 'sign' ? 'sites' : page || 'home')));
  document.body.classList.remove('menu-open');
  burger.setAttribute('aria-expanded', 'false');
  document.body.dataset.page = page || 'home';
  scrollTo(0, 0);
  if (page === 'sites') keep(cataloguePage(root, sites));
  else if (page === 'map') { const m = await import('./map/map.js'); if (id_ === routeId) keep(m.mapPage(root, sites)); }   // Leaflet loads only when needed
  else if (page === 'about') aboutPage(root);
  else if (page === 'sign' && id) { const m = await import('./sign/signPage.js'); if (id_ === routeId) await m.signPage(root, id); }   // printable sign with a QR code
  else if (page === 'open') { const m = await import('./viewer/openPage.js'); if (id_ === routeId) keep(m.openPage(root)); }   // view your own file (nothing is uploaded)
  else if (page === 'site' && id) { const m = await import('./viewer/sitePage.js'); if (id_ === routeId) keep(await m.sitePage(root, id, step || '', () => id_ === routeId)); }   // three.js loads only when needed
  else keep(homePage(root, sites));
  if (id_ !== routeId) return;
  const h1 = root.querySelector('h1');
  document.title = h1 && page ? `${h1.childNodes[0].textContent.trim()} – Geosite Viewer` : 'Geosite Viewer';
}

// texts of the header and footer in the chosen language, and the switch to the other language
document.documentElement.lang = lang;
document.querySelector('meta[name=description]').content = t('Explore geological heritage sites from Hungary and Europe as interactive 3D models.');
document.querySelector('.skip').textContent = t('Skip to content');
document.querySelectorAll('.nav a').forEach(a => { a.textContent = t(a.textContent); });
document.querySelector('.foot').textContent = t(document.querySelector('.foot').textContent);
const other = lang === 'hu' ? 'en' : 'hu';
const switcher = Object.assign(document.createElement('button'), { className: 'lang-switch', textContent: other === 'hu' ? 'Magyar' : 'English' });
switcher.lang = other;
switcher.setAttribute('aria-label', other === 'hu' ? 'Magyar nyelvű változat' : 'English version');
switcher.addEventListener('click', () => setLang(other));
if (window.top === window) document.querySelector('.nav').after(switcher);   // in the top bar, also visible on phones; not inside the study page (English only)

// After a new version is published, a page kept from before may ask for program files that no longer exist.
// Vite reports this as 'vite:preloadError': reload once to get the new version (the flag prevents a reload loop).
addEventListener('vite:preloadError', e => {
  if (sessionStorage.getItem('geosite-reloaded')) return;
  e.preventDefault();
  sessionStorage.setItem('geosite-reloaded', '1');
  location.reload();
});
addEventListener('load', () => setTimeout(() => sessionStorage.removeItem('geosite-reloaded'), 10000));

// offline use: the app keeps what it has loaded; a note tells the visitor when there is no connection
registerOffline();
const offlineNote = Object.assign(document.createElement('div'), { className: 'offline-note', hidden: navigator.onLine });
offlineNote.setAttribute('role', 'status');
offlineNote.textContent = t('No internet connection – sites you have opened or saved still work.');
document.body.prepend(offlineNote);
addEventListener('online', () => { offlineNote.hidden = true; });
addEventListener('offline', () => { offlineNote.hidden = false; });

// search box in the top bar, on every page: typing opens the Geosites list and filters it as you type
const search = document.querySelector('.top-search');
const small = matchMedia('(max-width: 1100px)');
const hint = () => { search.q.placeholder = small.matches ? t('Search…') : t('Search sites, rocks, countries…'); };
hint(); small.addEventListener('change', hint);   // short hint on narrow screens
search.q.setAttribute('aria-label', t('Search geosites by name, country, rock type or model creator'));
search.q.addEventListener('input', () => {
  setQuery(search.q.value);
  if (location.hash.startsWith('#/sites')) dispatchEvent(new Event('geosearch'));
  else if (search.q.value.trim()) location.hash = '#/sites';
});
search.addEventListener('submit', e => {
  e.preventDefault();
  search.q.blur();   // closes the phone keyboard so the results can be seen
  if (!location.hash.startsWith('#/sites')) location.hash = '#/sites';
});

const burger = document.querySelector('.burger');
burger.setAttribute('aria-label', t('Menu'));
burger.addEventListener('click', () => burger.setAttribute('aria-expanded', document.body.classList.toggle('menu-open')));
// skip link: move keyboard focus to the page content (the address bar's #… is used for page switching)
document.querySelector('.skip').addEventListener('click', e => { e.preventDefault(); root.focus(); });

listSites().then(all => {
  sites = all.filter(s => !s.reserve);
  addEventListener('hashchange', route);
  route();
}).catch(() => { root.innerHTML = `<p>${t('Could not load the site list.')}</p>`; });

// Map page (Leaflet + OpenStreetMap) and the small location map on each site page.
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { esc, shortRegion } from '../components/ui.js';
import { t } from '../i18n.js';
import { matches } from '../catalogue/catalogue.js';

const TILES = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
const ATTR = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';

const pin = hu => L.divIcon({ className: '', html: `<span class="pin ${hu ? 'hu' : ''}"></span>`, iconSize: [22, 22], iconAnchor: [11, 22] });

export function mapPage(root, sites) {
  root.innerHTML = `
    <h1>${t('Map')}</h1>
    <p class="legend"><span class="pin hu small"></span> ${t('Hungary')} <span class="pin small"></span> ${t('other countries')}
      <span class="muted">${t('· pins show the site or the nearest access point')}</span></p>
    <div class="bigmap"><div id="map"></div>
      <form class="map-search" role="search">
        <input type="search" name="q" autocomplete="off" spellcheck="false" placeholder="${t('Search on the map…')}" aria-label="${t('Search geosites on the map')}">
        <span class="map-found" aria-live="polite"></span>
      </form>
      <div class="sheet" hidden></div></div>`;
  const map = L.map(root.querySelector('#map'), { scrollWheelZoom: true });
  L.tileLayer(TILES, { maxZoom: 18, attribution: ATTR }).addTo(map);
  const sheet = root.querySelector('.sheet');
  const open = s => {   // info card for one pin
      sheet.hidden = false;
      sheet.innerHTML = `<button class="close" aria-label="${t('Close')}">×</button>
        <img src="${s.thumbnail}" alt="" onerror="this.remove()">
        <h3>${esc(s.name)}</h3><p class="muted">${esc(t(s.country))} · ${esc(shortRegion(s))}</p>
        <p>${esc(s.site_type)} · ${esc(t(s.rock_group))}</p>
        <a class="btn solid" href="#/site/${s.id}">${t('Open 3D model')}</a>`;
      sheet.querySelector('.close').onclick = () => { sheet.hidden = true; };
  };
  const markers = sites.map(s => L.marker([s.location.lat, s.location.lon], { icon: pin(s.country === 'Hungary'), title: s.name, alt: s.name })
    .addTo(map).on('click', () => open(s)));
  const all = L.featureGroup(markers).getBounds().pad(0.15);
  map.fitBounds(all);

  // search inside the map: only the matching pins stay, and the map zooms to them
  const form = root.querySelector('.map-search'), found = form.querySelector('.map-found');
  let hits = sites;
  form.q.addEventListener('input', () => {
    const q = form.q.value.trim();
    hits = sites.filter(s => !q || matches(s, q));
    markers.forEach((m, i) => (hits.includes(sites[i]) ? m.addTo(map) : m.remove()));
    found.textContent = q ? (hits.length ? t('{n} found', { n: hits.length }) : t('Nothing found')) : '';
    sheet.hidden = true;
    if (!q) map.fitBounds(all);
    else if (hits.length) map.fitBounds(L.featureGroup(markers.filter((m, i) => hits.includes(sites[i]))).getBounds().pad(0.3), { maxZoom: 11 });
  });
  form.addEventListener('submit', e => {   // Enter with one result opens it
    e.preventDefault();
    form.q.blur();
    if (hits.length === 1 && form.q.value.trim()) open(hits[0]);
  });
  return () => map.remove();
}

export function miniMap(el, site) {
  const map = L.map(el, { zoomControl: true, scrollWheelZoom: false, attributionControl: true })
    .setView([site.location.lat, site.location.lon], 9);
  L.tileLayer(TILES, { maxZoom: 18, attribution: ATTR }).addTo(map);
  L.marker([site.location.lat, site.location.lon], { icon: pin(site.country === 'Hungary'), alt: site.name, interactive: false, keyboard: false }).addTo(map);
  return () => map.remove();
}

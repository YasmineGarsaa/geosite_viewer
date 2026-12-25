// Map page (Leaflet + OpenStreetMap) and the small location map on each site page.
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { esc, shortRegion } from '../components/ui.js';
import { t, lang } from '../i18n.js';
import { matches } from '../catalogue/catalogue.js';

const TILES = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
const ATTR = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';

// distance in km between two points on the Earth
const km = (a, b) => {
  const r = Math.PI / 180, dLat = (b.lat - a.lat) * r, dLon = (b.lon - a.lon) * r;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLon / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
};

// place names (cities, villages, mountains) are looked up with OpenStreetMap's Nominatim, only when Enter is pressed
async function findPlace(q) {
  const url = `https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&accept-language=${lang}&q=${encodeURIComponent(q)}`;
  const res = await fetch(url, { headers: { Accept: 'application/json' } });
  if (!res.ok) throw new Error(res.status);
  const [p] = await res.json();
  return p && { lat: +p.lat, lon: +p.lon, name: p.display_name.split(',')[0] };
}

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

  // search inside the map: geosites first (only the matching pins stay); if none matches, Enter looks up the place name
  const form = root.querySelector('.map-search'), found = form.querySelector('.map-found');
  let hits = sites, placeMark = null, busy = false;
  const show = list => markers.forEach((m, i) => (list.includes(sites[i]) ? m.addTo(map) : m.remove()));
  form.q.addEventListener('input', () => {
    const q = form.q.value.trim();
    placeMark?.remove(); placeMark = null;
    hits = sites.filter(s => !q || matches(s, q));
    show(hits.length ? hits : sites);   // no geosite matches: keep all pins, the place search may be next
    found.textContent = !q ? '' : hits.length ? t('{n} found', { n: hits.length }) : t('No geosite – press Enter to find this place');
    sheet.hidden = true;
    if (!q) map.fitBounds(all);
    else if (hits.length) map.fitBounds(L.featureGroup(markers.filter((m, i) => hits.includes(sites[i]))).getBounds().pad(0.3), { maxZoom: 11 });
  });
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const q = form.q.value.trim();
    if (!q || busy) return;
    form.q.blur();
    if (hits.length === 1) return open(hits[0]);   // one geosite: open its card
    if (hits.length) return;
    busy = true; found.textContent = t('Searching…');
    try {
      const p = await findPlace(q);
      if (form.q.value.trim() !== q) return;   // the user typed something else meanwhile
      if (!p) { found.textContent = t('Place not found'); return; }
      const near = sites.map(s => ({ s, d: km(p, s.location) })).sort((a, b) => a.d - b.d)[0];
      placeMark = L.circleMarker([p.lat, p.lon], { radius: 8, color: '#fff', weight: 3, fillColor: '#c0392b', fillOpacity: 1 })
        .addTo(map).bindTooltip(p.name, { permanent: true, direction: 'top', offset: [0, -8] });
      map.fitBounds(L.latLngBounds([[p.lat, p.lon], [near.s.location.lat, near.s.location.lon]]).pad(0.3), { maxZoom: 11 });
      found.innerHTML = `${esc(t('Nearest geosite:'))} <button type="button" class="linkish">${esc(near.s.name)}</button> · ${Math.round(near.d)} km`;
      found.querySelector('button').onclick = () => open(near.s);
    } catch {
      found.textContent = navigator.onLine ? t('Place search is not available right now') : t('Place search needs an internet connection');
    } finally { busy = false; }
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

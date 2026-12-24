// Map page (Leaflet + OpenStreetMap) and the small location map on each site page.
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { esc, shortRegion } from '../components/ui.js';
import { t } from '../i18n.js';

const TILES = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
const ATTR = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';

const pin = hu => L.divIcon({ className: '', html: `<span class="pin ${hu ? 'hu' : ''}"></span>`, iconSize: [22, 22], iconAnchor: [11, 22] });

export function mapPage(root, sites) {
  root.innerHTML = `
    <h1>${t('Map')}</h1>
    <p class="legend"><span class="pin hu small"></span> ${t('Hungary')} <span class="pin small"></span> ${t('other countries')}
      <span class="muted">${t('· pins show the site or the nearest access point')}</span></p>
    <div class="bigmap"><div id="map"></div><div class="sheet" hidden></div></div>`;
  const map = L.map(root.querySelector('#map'), { scrollWheelZoom: true });
  L.tileLayer(TILES, { maxZoom: 18, attribution: ATTR }).addTo(map);
  const sheet = root.querySelector('.sheet');
  const markers = sites.map(s => L.marker([s.location.lat, s.location.lon], { icon: pin(s.country === 'Hungary'), title: s.name, alt: s.name })
    .addTo(map)
    .on('click', () => {
      sheet.hidden = false;
      sheet.innerHTML = `<button class="close" aria-label="${t('Close')}">×</button>
        <img src="${s.thumbnail}" alt="" onerror="this.remove()">
        <h3>${esc(s.name)}</h3><p class="muted">${esc(t(s.country))} · ${esc(shortRegion(s))}</p>
        <p>${esc(s.site_type)} · ${esc(t(s.rock_group))}</p>
        <a class="btn solid" href="#/site/${s.id}">${t('Open 3D model')}</a>`;
      sheet.querySelector('.close').onclick = () => { sheet.hidden = true; };
    }));
  map.fitBounds(L.featureGroup(markers).getBounds().pad(0.15));
  return () => map.remove();
}

export function miniMap(el, site) {
  const map = L.map(el, { zoomControl: true, scrollWheelZoom: false, attributionControl: true })
    .setView([site.location.lat, site.location.lon], 9);
  L.tileLayer(TILES, { maxZoom: 18, attribution: ATTR }).addTo(map);
  L.marker([site.location.lat, site.location.lon], { icon: pin(site.country === 'Hungary'), alt: site.name, interactive: false, keyboard: false }).addTo(map);
  return () => map.remove();
}

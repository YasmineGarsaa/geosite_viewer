// Map page (Leaflet + OpenStreetMap) and the small location map on each site page.
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { esc, shortRegion } from '../components/ui.js';
import { t, lang } from '../i18n.js';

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

// the map list matches only short fields (name, place, country, rock type, creator), from the start of a word
const fold = x => String(x ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const short = s => fold([s.name, s.region, s.country, t(s.country), s.site_type, s.rock_group, t(s.rock_group), s.creator,
  s.hu?.name, s.hu?.region, s.hu?.site_type].join(' '));
const words = s => short(s).split(/[^a-z0-9]+/).filter(Boolean);   // each typed word must start one of these words
const mapMatches = (s, q) => fold(q).split(/[^a-z0-9]+/).filter(Boolean).every(w => words(s).some(x => x.startsWith(w)));

// road route from a place to a geosite (free OSRM demo server of OpenStreetMap data); null if not available
async function findRoute(a, b) {
  const url = `https://router.project-osrm.org/route/v1/driving/${a.lon},${a.lat};${b.lon},${b.lat}?overview=simplified&geometries=geojson`;
  const res = await fetch(url);
  if (!res.ok) return null;
  const r = (await res.json()).routes?.[0];
  return r && { line: r.geometry.coordinates.map(([lon, lat]) => [lat, lon]), km: r.distance / 1000, min: r.duration / 60 };
}
const duration = m => m < 60 ? `${Math.round(m)} min` : `${Math.floor(m / 60)} h ${String(Math.round(m % 60)).padStart(2, '0')} min`;

const pin = hu => L.divIcon({ className: '', html: `<span class="pin ${hu ? 'hu' : ''}"></span>`, iconSize: [22, 22], iconAnchor: [11, 22] });

export function mapPage(root, sites) {
  root.innerHTML = `
    <h1>${t('Map')}</h1>
    <p class="legend"><span class="pin hu small"></span> ${t('Hungary')} <span class="pin small"></span> ${t('other countries')}
      <span class="muted">${t('· pins show the site or the nearest access point')}</span></p>
    <div class="bigmap"><div id="map"></div>
      <form class="map-search" role="search">
        <input type="search" name="q" autocomplete="off" spellcheck="false" placeholder="${t('Search on the map…')}" aria-label="${t('Search geosites on the map')}"
          role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="map-list">
        <button type="submit" class="map-go" aria-label="${t('Search')}">${t('Search')}</button>
        <ul class="map-list" id="map-list" role="listbox" hidden></ul>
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

  // search inside the map: while typing, a list of our geosites narrows down (the map does not move);
  // Enter or the Search button shows the matches on the map, or, if no geosite matches, looks up the place name
  const form = root.querySelector('.map-search'), found = form.querySelector('.map-found'), list = form.querySelector('.map-list');
  let hits = sites, placeMark = null, route = null, busy = false, cur = -1;
  const show = l => markers.forEach((m, i) => (l.includes(sites[i]) ? m.addTo(map) : m.remove()));
  const closeList = () => { list.hidden = true; form.q.setAttribute('aria-expanded', 'false'); form.q.removeAttribute('aria-activedescendant'); cur = -1; };
  const pick = s => {   // a site chosen from the list: zoom to it and open its card
    closeList(); form.q.value = s.name; hits = [s]; show(sites); placeMark?.remove(); placeMark = null; route?.remove(); route = null;
    found.textContent = '';
    map.setView([s.location.lat, s.location.lon], Math.max(map.getZoom(), 9)); open(s);
  };
  const fillList = () => {
    const q = form.q.value.trim();
    hits = sites.filter(s => !q || mapMatches(s, q));
    cur = -1;
    list.innerHTML = hits.length ? hits.map((s, i) => `<li role="option" id="ml-${i}" data-i="${sites.indexOf(s)}">
        <b>${esc(s.name)}</b><span>${esc(shortRegion(s))} · ${esc(t(s.country))}${s.creator ? ` · ${esc(t('model by {c}', { c: s.creator }))}` : ''}</span></li>`).join('')
      : `<li class="none">${esc(t('No geosite – press Enter to find this place'))}</li>`;
    list.hidden = false; form.q.setAttribute('aria-expanded', 'true');
    list.querySelectorAll('li[data-i]').forEach(li => li.addEventListener('mousedown', e => { e.preventDefault(); pick(sites[+li.dataset.i]); }));
  };
  const move = d => {
    const items = [...list.querySelectorAll('li[data-i]')];
    if (!items.length) return;
    cur = (cur + d + items.length) % items.length;
    items.forEach((li, i) => li.classList.toggle('on', i === cur));
    form.q.setAttribute('aria-activedescendant', items[cur].id);
    items[cur].scrollIntoView({ block: 'nearest' });
  };
  form.q.addEventListener('focus', fillList);
  form.q.addEventListener('input', () => {
    placeMark?.remove(); placeMark = null; route?.remove(); route = null; found.textContent = ''; sheet.hidden = true;
    if (!form.q.value.trim()) { show(sites); map.fitBounds(all); }
    fillList();
  });
  form.q.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); if (list.hidden) fillList(); move(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
    else if (e.key === 'Escape') closeList();
    else if (e.key === 'Enter' && cur >= 0) { e.preventDefault(); pick(sites[+list.querySelectorAll('li[data-i]')[cur].dataset.i]); }
  });
  form.q.addEventListener('blur', () => setTimeout(closeList, 150));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const q = form.q.value.trim();
    if (!q || busy) return;
    closeList(); form.q.blur();
    hits = sites.filter(s => mapMatches(s, q));
    if (hits.length === 1) return pick(hits[0]);   // one geosite: zoom to it and open its card
    if (hits.length) {   // several geosites: only their pins stay, the map shows all of them
      show(hits); sheet.hidden = true;
      map.fitBounds(L.featureGroup(markers.filter((m, i) => hits.includes(sites[i]))).getBounds().pad(0.3), { maxZoom: 11 });
      found.textContent = t('{n} found', { n: hits.length });
      return;
    }
    show(sites);
    busy = true; found.textContent = t('Searching…');
    try {
      const p = await findPlace(q);
      if (form.q.value.trim() !== q) return;   // the user typed something else meanwhile
      if (!p) { found.textContent = t('Place not found'); return; }
      const near = sites.map(s => ({ s, d: km(p, s.location) })).sort((a, b) => a.d - b.d)[0];
      placeMark = L.circleMarker([p.lat, p.lon], { radius: 8, color: '#fff', weight: 3, fillColor: '#c0392b', fillOpacity: 1 })
        .addTo(map).bindTooltip(p.name, { permanent: true, direction: 'top', offset: [0, -8] });
      const to = near.s.location;
      const dirs = `https://www.openstreetmap.org/directions?engine=fossgis_osrm_car&route=${p.lat},${p.lon};${to.lat},${to.lon}`;
      const say = extra => {
        found.innerHTML = `${esc(t('Nearest geosite:'))} <button type="button" class="linkish">${esc(near.s.name)}</button> · ${extra}
          · <a href="${dirs}" target="_blank" rel="noopener">${esc(t('Directions'))}</a>`;
        found.querySelector('button').onclick = () => open(near.s);
      };
      // first a dashed straight line, replaced by the road route when it arrives
      route = L.polyline([[p.lat, p.lon], [to.lat, to.lon]], { color: '#c0392b', weight: 3, dashArray: '6 8' }).addTo(map);
      map.fitBounds(route.getBounds().pad(0.3), { maxZoom: 11 });
      say(`${Math.round(near.d)} km ${esc(t('in a straight line'))}`);
      try {
        const r = await findRoute(p, to);
        if (r && form.q.value.trim() === q) {
          route.remove();
          route = L.polyline(r.line, { color: '#c0392b', weight: 4, opacity: .85 }).addTo(map);
          map.fitBounds(route.getBounds().pad(0.2), { maxZoom: 12 });
          say(`${Math.round(r.km)} km ${esc(t('by road'))}, ${esc(t('about {t} by car', { t: duration(r.min) }))}`);
        }
      } catch { /* keep the straight line */ }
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

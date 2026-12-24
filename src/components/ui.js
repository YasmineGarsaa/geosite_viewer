// Small shared helpers for building the pages.
import { t } from '../i18n.js';

export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const COUNTRY = { Hungary: 'HU', 'United Kingdom': 'UK', Greece: 'GR', Germany: 'DE' };

export const shortRegion = s => s.region.split(',')[0];

/** Catalogue card for one site (index entry from sites.json). */
export function card(s) {
  return `<a class="card" href="#/site/${s.id}">
    <img src="${s.thumbnail}" alt="" loading="lazy" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'noimg',textContent:'3D'}))">
    <div class="card-body">
      <h3>${esc(s.name)}</h3>
      <p class="muted">${COUNTRY[s.country] || esc(s.country)} · ${esc(shortRegion(s))}</p>
      <p><span class="chip">${esc(s.site_type.split('/')[0].trim())}</span><span class="chip">${esc(t(s.rock_group))}</span><span class="chip">${esc(t(s.era))}</span></p>
    </div>
  </a>`;
}

/** Short message at the bottom of the screen (e.g. "Link copied"). */
export function toast(msg) {
  const t = document.createElement('div');
  t.className = 'toast';
  t.setAttribute('role', 'status');
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 2600);
}

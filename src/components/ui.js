// Small shared helpers for building the pages.
import { t, lang } from '../i18n.js';

export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const shortRegion = s => s.region.split(',')[0];

/** Catalogue card for one site (index entry from sites.json). */
// What the three tags on each card mean (shown when pointing at a tag, or tapping it on a phone).
const TIPS = {
  'cave': 'Type of site: a natural underground space, here with dripstones made by dripping water.',
  'karst landform': 'Type of site: a landform made when water slowly dissolves limestone.',
  'rock shelter': 'Type of site: a shallow cave under an overhanging cliff.',
  'quarry wall': 'Type of site: the wall of an old quarry, where the rock layers can be seen.',
  'folds and thrusts in a sea cliff': 'Type of site: rock layers that were bent (folds) and pushed over each other (thrusts), seen in a sea cliff.',
  'tectonic window': 'Type of site: a place where erosion has cut through a rock sheet pushed over other rocks, so the older rocks below can be seen.',
  'pillow lava': 'Type of site: round lava “pillows” that form when lava erupts under water.',
  'erosion landform': 'Type of site: a shape carved out of the rock by water, wind and frost.',
  'columnar basalt': 'Type of site: lava that cracked into tall columns as it cooled.',
  'Limestone': 'Rock type: a sedimentary rock made mostly of calcite, often from the shells of sea animals.',
  'Sandstone & shale': 'Rock type: sedimentary rocks made of sand grains (sandstone) or fine mud (shale).',
  'Metamorphic': 'Rock type: rocks changed by heat and pressure deep in the Earth.',
  'Volcanic': 'Rock type: rocks formed from lava that cooled at or near the surface.',
  'Cenozoic': 'Age: Cenozoic era, from 66 million years ago until today.',
  'Mesozoic': 'Age: Mesozoic era, 252–66 million years ago, the time of the dinosaurs.',
  'Palaeozoic': 'Age: Palaeozoic era, 539–252 million years ago.',
  'Palaeozoic–Mesozoic': 'Age: from the Palaeozoic to the Mesozoic era, about 539–66 million years ago.',
};
const tag = (label, key) => `<span class="chip" data-tip="${esc(TIPS[key] ? t(TIPS[key]) : '')}">${esc(label)}</span>`;

export function card(s) {
  const type = s.site_type.split('/')[0].trim();
  const typeLabel = lang === 'hu' && s.hu?.site_type ? s.hu.site_type.split('/')[0].trim() : type;
  return `<a class="card" href="#/site/${s.id}">
    <img src="${s.thumbnail}" alt="" loading="lazy" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'noimg',textContent:'3D'}))">
    <div class="card-body">
      <h3>${esc(s.name)}</h3>
      <p class="muted">${esc(t(s.country))} · ${esc(shortRegion(s))}</p>
      <p class="tags">${tag(typeLabel, type)}${tag(t(s.rock_group), s.rock_group)}${tag(t(s.era), s.era)}</p>
    </div>
  </a>`;
}

// Tapping a tag shows its meaning instead of opening the site (phones have no mouse to point with).
addEventListener('click', e => {
  const chip = e.target.closest?.('.chip[data-tip]');
  document.querySelectorAll('.chip.show').forEach(c => c !== chip && c.classList.remove('show'));
  if (!chip || !chip.dataset.tip) return;
  e.preventDefault(); chip.classList.toggle('show');
});

/** Short message at the bottom of the screen (e.g. "Link copied"). */
export function toast(msg) {
  const t = document.createElement('div');
  t.className = 'toast';
  t.setAttribute('role', 'status');
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 2600);
}

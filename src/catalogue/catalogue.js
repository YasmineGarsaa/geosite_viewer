// Home page and Geosites catalogue (search + filters).
import { card, esc } from '../components/ui.js';
import { t } from '../i18n.js';

export function homePage(root, sites) {
  // Home picture: a real photo (not a model view, which the cards already show), Wikimedia Commons, CC BY-SA 4.0
  const featured = sites.find(s => s.id === 'teufelstisch') || sites[0];
  const photo = { file: 'photos/teufelstisch_1.jpg', author: 'Steffen 962', license: 'CC BY-SA 4.0',
    url: 'https://commons.wikimedia.org/wiki/File:2013_Pf%C3%A4lzerwald_336_Hinterweidenthal_Teufelstisch_lmnr1.jpg' };
  root.innerHTML = `
    <section class="hero">
      <figure class="hero-img">
        <a href="#/site/${featured.id}" aria-label="${esc(t('Open {name}', { name: featured.name }))}"><img src="images/home_720.jpg" srcset="images/home_480.jpg 480w, images/home_720.jpg 720w" sizes="(max-width: 900px) 100vw, 46vw" alt="${esc(featured.name)}" width="960" height="720" fetchpriority="high"></a>
        <figcaption>${esc(featured.name)} · <a href="${photo.url}" target="_blank" rel="noopener">${esc(photo.author)}</a>, ${photo.license}</figcaption>
      </figure>
      <div class="hero-text">
        <h1>${t('Explore geosites in 3D')}</h1>
        <p>${t('Turn real rock formations from Hungary and Europe in your browser, follow short guided tours and find out how they formed. Nothing to install.')}</p>
        <p><a class="btn solid" href="#/sites">${t('Browse geosites')}</a> <a class="btn" href="#/map">${t('Open the map')}</a></p>
      </div>
    </section>
    ${filterForm(sites)}
    <p id="count"></p>
    <section data-group="hu"><h2>${t('Hungary')}</h2><div class="grid"></div></section>
    <section data-group="other"><h2>${t('Elsewhere in Europe')}</h2><div class="grid"></div></section>
    <div class="empty" id="none" hidden>${t('No geosite matches these filters.')} <button class="btn" id="clear">${t('Clear filters')}</button></div>
    <h2>${t('How it works')}</h2>
    <ol class="steps">
      <li>${t('<b>Choose a site</b> on the map or in the list.')}</li>
      <li>${t('<b>Turn the 3D model</b>: drag to rotate, scroll or pinch to zoom.')}</li>
      <li>${t('<b>Follow the numbered points</b> of the guided tour.')}</li>
      <li>${t('<b>Read the geology</b> and where the data comes from.')}</li>
    </ol>`;
  // the same filters as on the Geosites page; both pages share them
  const form = root.querySelector('form.filters');
  setForm(form);
  const render = () => {
    const hits = filtered(sites, form);
    countLine(root, hits.length, sites.length);
    root.querySelector('[data-group=hu] .grid').innerHTML = hits.filter(s => s.country === 'Hungary').map(card).join('');
    root.querySelector('[data-group=other] .grid').innerHTML = hits.filter(s => s.country !== 'Hungary').map(card).join('');
    root.querySelectorAll('[data-group]').forEach(g => { g.hidden = !g.querySelector('.card'); });
    root.querySelector('#none').hidden = hits.length > 0;
  };
  wire(root, form, render);
  return () => removeEventListener('geosearch', render);
}

const state = { q: '', country: '', rock: '', era: '' };

// Search from the top bar: every word must appear in the site's name, place, country, rock type, age or model creator.
// Accents and capitals are ignored, so "csevi" finds "Csévi".
const fold = x => String(x ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const haystack = s => fold([s.name, s.region, s.country, t(s.country), s.site_type, s.reserve, s.rock, s.rock_group, t(s.rock_group),
  s.era, t(s.era), s.age, s.creator, ...(s.hu ? Object.values(s.hu) : [])].join(' '));
export const matches = (s, q) => fold(q).split(/\s+/).filter(Boolean).every(w => haystack(s).includes(w));
export function setQuery(q) { state.q = q.trim(); }

// ---- shared by the home page and the Geosites page
const filterForm = sites => {
  const opts = (key, label) => `<option value="">${label}</option>` +
    [...new Set(sites.map(s => s[key]))].sort().map(v => `<option value="${esc(v)}">${esc(t(v))}</option>`).join('');
  return `<form class="filters" role="search" onsubmit="return false">
      <select name="country" aria-label="${t('Country')}">${opts('country', t('All countries'))}</select>
      <select name="rock" aria-label="${t('Rock type')}">${opts('rock_group', t('All rock types'))}</select>
      <select name="era" aria-label="${t('Age')}">${opts('era', t('Any age'))}</select>
      <a class="btn" href="#/map">${t('Show on map')}</a>
    </form>`;
};
const setForm = form => { form.country.value = state.country; form.rock.value = state.rock; form.era.value = state.era; };
const filtered = (sites, form) => {
  Object.assign(state, { country: form.country.value, rock: form.rock.value, era: form.era.value });
  return sites.filter(s =>
    (!state.q || matches(s, state.q)) &&
    (!state.country || s.country === state.country) &&
    (!state.rock || s.rock_group === state.rock) &&
    (!state.era || s.era === state.era));
};
const countLine = (root, n, total) => {
  root.querySelector('#count').innerHTML = t('{n} of {total} geosites', { n: `<b>${n}</b>`, total })
    + (state.q ? ' · ' + esc(t('search: “{q}”', { q: state.q })) : '')
    + (n ? ` <span class="muted">· ${t('Point at or tap a tag to see what it means.')}</span>` : '');
};
const wire = (root, form, render) => {
  form.addEventListener('input', render);
  addEventListener('geosearch', render);   // typing in the top bar while this page is open
  root.addEventListener('click', e => {
    if (!e.target.closest('#clear')) return;
    form.reset(); setQuery('');
    const top = document.querySelector('.top-search input'); if (top) top.value = '';
    render();
  });
  render();
};

export function cataloguePage(root, sites) {
  root.innerHTML = `
    <h1>${t('Geosites')}</h1>
    ${filterForm(sites)}
    <p id="count"></p>
    <h2 class="sr-only">${t('Results')}</h2>
    <div class="grid" id="results"></div>`;
  const form = root.querySelector('form');
  setForm(form);
  const render = () => {
    const hits = filtered(sites, form);
    countLine(root, hits.length, sites.length);
    root.querySelector('#results').innerHTML = hits.length ? hits.map(card).join('')
      : `<div class="empty">${t('No geosite matches these filters.')} <button class="btn" id="clear">${t('Clear filters')}</button></div>`;
  };
  wire(root, form, render);
  return () => removeEventListener('geosearch', render);
}

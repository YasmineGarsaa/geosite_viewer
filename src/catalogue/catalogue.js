// Home page and Geosites catalogue (search + filters).
import { card, esc, COUNTRY } from '../components/ui.js';

export function homePage(root, sites) {
  const featured = sites.find(s => s.id === 'baradla_dragonhead') || sites[0];
  const hu = sites.filter(s => s.country === 'Hungary');
  const other = sites.filter(s => s.country !== 'Hungary');
  root.innerHTML = `
    <section class="hero">
      <a class="hero-img" href="#/site/${featured.id}" aria-label="Open ${esc(featured.name)}"><img src="${featured.thumbnail}" alt="" width="1000" height="750"></a>
      <div class="hero-text">
        <h1>Explore geosites in 3D</h1>
        <p>Turn real rock formations from Hungary and Europe in your browser, follow short guided tours
           and find out how they formed. Nothing to install.</p>
        <p><a class="btn solid" href="#/sites">Browse geosites</a> <a class="btn" href="#/map">Open the map</a></p>
      </div>
    </section>
    <h2>Hungary</h2>
    <div class="grid">${hu.map(card).join('')}</div>
    <h2>Elsewhere in Europe</h2>
    <div class="grid">${other.map(card).join('')}</div>
    <h2>How it works</h2>
    <ol class="steps">
      <li><b>Choose a site</b> on the map or in the list.</li>
      <li><b>Turn the 3D model</b>: drag to rotate, scroll or pinch to zoom.</li>
      <li><b>Follow the numbered points</b> of the guided tour.</li>
      <li><b>Read the geology</b> and where the data comes from.</li>
    </ol>`;
}

const state = { q: '', country: '', rock: '', era: '' };

export function cataloguePage(root, sites) {
  const opts = (key, label) => `<option value="">${label}</option>` +
    [...new Set(sites.map(s => s[key]))].sort().map(v => `<option>${esc(v)}</option>`).join('');
  root.innerHTML = `
    <h1>Geosites</h1>
    <form class="filters" role="search" onsubmit="return false">
      <input type="search" name="q" placeholder="Search by name or place" aria-label="Search">
      <select name="country" aria-label="Country">${opts('country', 'All countries')}</select>
      <select name="rock" aria-label="Rock type">${opts('rock_group', 'All rock types')}</select>
      <select name="era" aria-label="Age">${opts('era', 'Any age')}</select>
      <a class="btn" href="#/map">Show on map</a>
    </form>
    <p class="muted" id="count"></p>
    <h2 class="sr-only">Results</h2>
    <div class="grid" id="results"></div>`;
  const form = root.querySelector('form');
  form.q.value = state.q; form.country.value = state.country; form.rock.value = state.rock; form.era.value = state.era;

  const render = () => {
    Object.assign(state, { q: form.q.value.trim().toLowerCase(), country: form.country.value, rock: form.rock.value, era: form.era.value });
    const hits = sites.filter(s =>
      (!state.q || `${s.name} ${s.region} ${s.country} ${s.site_type} ${s.rock}`.toLowerCase().includes(state.q)) &&
      (!state.country || s.country === state.country) &&
      (!state.rock || s.rock_group === state.rock) &&
      (!state.era || s.era === state.era));
    root.querySelector('#count').textContent = `${hits.length} of ${sites.length} geosites`;
    root.querySelector('#results').innerHTML = hits.length ? hits.map(card).join('')
      : `<div class="empty">No geosite matches these filters. <button class="btn" id="clear">Clear filters</button></div>`;
    root.querySelector('#clear')?.addEventListener('click', () => { form.reset(); render(); });
  };
  form.addEventListener('input', render);
  render();
}

export { COUNTRY };

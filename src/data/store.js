// Where the app gets its data and files.
// Every page asks this module, never the server directly. Today the files come with the website (GitHub Pages).
// A server, for example a faculty server that stores uploaded models, can later replace this one file
// (same functions, same results) without changing the pages or the 3D viewer.

import { lang } from '../i18n.js';

const BASE = './';   // folder or server address that the paths in the data files are relative to

/** Full address of a file named in the data (model, picture, photo). */
export const fileUrl = path => (/^(https?:|blob:|data:)/.test(path) ? path : BASE + path);

async function getJson(path) {
  const res = await fetch(fileUrl(path));
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`${path}: ${res.status}`);
  return res.json();
}

/** Short entries of all geosites (catalogue, map, home page). */
export async function listSites() {
  const sites = await getJson('data/sites.json');
  if (!sites) throw new Error('site list missing');
  return sites.map(s => ({ ...s, ...(lang === 'hu' ? s.hu : null), thumbnail: fileUrl(s.thumbnail) }));
}

/** Everything about one geosite, with file addresses ready to use; null if there is no such site. */
export async function getSite(id) {
  const s = await getJson(`data/sites/${encodeURIComponent(id)}.json`);
  if (!s) return null;
  localize(s);
  const m = { ...s.model };
  for (const k of ['file', 'preview', 'mobile']) if (m[k]) m[k] = fileUrl(m[k]);
  return {
    ...s,
    model: m,
    poster: fileUrl(`images/${s.id}.jpg`),
    photos: (s.photos || []).map(p => ({ ...p, file: fileUrl(p.file) })),
  };
}

/** Hungarian texts from the "hu" part of a site file replace the English ones (names, texts, tour, captions). */
function localize(s) {
  const h = lang === 'hu' && s.hu;
  if (!h) return;
  for (const k of ['name', 'region', 'site_type', 'protection', 'text_public', 'text_student']) if (h[k]) s[k] = h[k];
  if (h.geology) s.geology = { ...s.geology, ...h.geology };
  if (h.location_note) s.location = { ...s.location, note: h.location_note };
  if (h.method) s.model = { ...s.model, method: h.method };
  (h.annotations || []).forEach((a, i) => { if (s.annotations[i]) s.annotations[i] = { ...s.annotations[i], ...a }; });
  (h.photos || []).forEach((c, i) => { if (s.photos?.[i]) s.photos[i] = { ...s.photos[i], caption: c }; });
}

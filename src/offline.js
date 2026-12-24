// Offline use: register the service worker (public/sw.js) and save a whole geosite in advance,
// so it opens at the site even without mobile coverage.
import { fileUrl } from './data/store.js';

const CACHE = 'geosite-v1';   // the same name as in public/sw.js

export const offlinePossible = 'serviceWorker' in navigator && 'caches' in window;

export function registerOffline() {
  if (offlinePossible && import.meta.env.PROD) navigator.serviceWorker.register('./sw.js').catch(e => console.warn('offline mode not available', e));
}

const abs = u => new URL(u, location.href).href;

/** Files of one site: its data, the model version shown on this device, pictures and the app code already loaded. */
function filesOf(s, version) {
  const m = s.model;
  const code = performance.getEntriesByType('resource').map(r => r.name)
    .filter(u => u.startsWith(location.origin) && /\.(js|css|wasm)(\?|$)/.test(u));
  return [...new Set([
    fileUrl(`data/sites/${s.id}.json`), fileUrl('data/sites.json'), './', './index.html',
    m.preview, version === 'mobile' ? m.mobile : m.file, s.poster, ...(s.photos || []).map(p => p.file),
    ...code,
  ].filter(Boolean).map(abs))];
}

/** Is the site's main model already stored on this device? */
export async function isSaved(s, version) {
  if (!offlinePossible) return false;
  const m = version === 'mobile' ? s.model.mobile : s.model.file;
  return !!(await caches.match(abs(m)));
}

/** Store all files of the site; onProgress(done, total) after each file. */
export async function saveSite(s, version, onProgress = () => {}) {
  const cache = await caches.open(CACHE);
  const files = filesOf(s, version);
  let done = 0;
  for (const u of files) {
    if (!(await cache.match(u))) {
      const res = await fetch(u, { cache: 'reload' });
      if (!res.ok) throw new Error(`${u}: ${res.status}`);
      await cache.put(u, res);
    }
    onProgress(++done, files.length);
  }
}

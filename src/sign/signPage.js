// Printable sign for a geosite: name, short text and a QR code that opens the 3D model on a phone.
// The QR images are made by platform_tests/testbench/tools/make_qr.py (public/qr/<id>.svg).
import { getSite, fileUrl } from '../data/store.js';
import { esc } from '../components/ui.js';
import { t } from '../i18n.js';

const APP = 'yasminegarsaa.github.io/geosite_viewer';

export async function signPage(root, id) {
  const s = await getSite(id);
  if (!s) { root.innerHTML = `<h1>${t('Site not found')}</h1><p><a href="#/sites">${t('Back to all geosites')}</a></p>`; return; }
  root.innerHTML = `
    <p class="no-print row"><a href="#/site/${s.id}">${t('← Back to the site')}</a>
      <button class="btn solid" data-print>${t('Print')}</button></p>
    <article class="sign">
      <p class="sign-kicker">Geosite Viewer</p>
      <h1>${esc(s.name)}</h1>
      <p class="sign-text">${esc(s.text_public)}</p>
      <img class="sign-qr" src="${fileUrl(`qr/${s.id}.svg`)}" alt="${esc(t('QR code that opens this geosite'))}" width="260" height="260">
      <p class="sign-scan">${t('Scan to see this geosite in 3D on your phone')}</p>
      <p class="sign-url">${APP}/#/site/${s.id}</p>
      <p class="sign-credit">${t('3D model')}: ${esc(s.credit.author)} · ${esc(s.credit.license.name)}</p>
    </article>`;
  root.querySelector('[data-print]').addEventListener('click', () => print());
}

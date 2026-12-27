// Quick check before a push: opens every page of the app in headless Chrome and reports JS errors,
// console errors and failed requests. No extra packages (DevTools protocol, like shoot.mjs).
// Usage:  node smoke_test.mjs [base URL]     default http://127.0.0.1:8160/  (serve dist/ first)
// Exit code 1 if any page has a problem.
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const BASE = (process.argv[2] || 'http://127.0.0.1:8160/').replace(/\/?$/, '/');
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
// a local server answers at once; the live site depends on the connection, so wait up to 2 minutes there
const WAIT = /127\.0\.0\.1|localhost/.test(BASE) ? 120 : 480;   // steps of 250 ms
const here = dirname(fileURLToPath(import.meta.url));
const sites = JSON.parse(readFileSync(join(here, '../../../public/data/sites.json'), 'utf8')).filter(s => !s.reserve);

// [label, path, JS that is true when the page is ready, phone?]
const pages = [
  ['home', '?lang=en#/', "document.querySelectorAll('.card').length > 0"],
  ['catalogue', '?lang=en#/sites', "document.querySelectorAll('.card').length > 0"],
  ['map', '?lang=en#/map', "document.querySelectorAll('.leaflet-marker-icon').length > 0"],
  ['open own model', '?lang=en#/open', "!!document.querySelector('input[type=file]')"],
  ['about', '?lang=en#/about', "document.querySelector('main, #app')?.innerText.length > 50"],
  ...sites.map(s => [`site ${s.id}`, `?lang=en#/site/${s.id}`, "window.__geoLoadMs != null"]),
  ['site in Hungarian', '?lang=hu#/site/teufelstisch', "window.__geoLoadMs != null"],
  ['site on a phone', '?lang=en#/site/baradla_dragonhead', "window.__geoLoadMs != null", true],
  ['catalogue on a phone', '?lang=en#/sites', "document.querySelectorAll('.card').length > 0", true],
  ['QR sign', `?lang=en#/sign/${sites[0].id}`, "!!document.querySelector('canvas, svg, img')"],
  ['study page', 'study.html?pilot', "!!document.querySelector('button')"],
];

const port = 9400 + Math.floor(Math.random() * 400);
const profile = mkdtempSync(join(tmpdir(), 'smoke-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  '--no-first-run', '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

let page;
for (let i = 0; i < 50 && !page; i++) {
  try { page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch {}
  if (!page) await sleep(200);
}
if (!page) { console.error('Chrome did not start'); process.exit(2); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let id = 0; const pending = new Map(); let problems = [];
ws.addEventListener('message', ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
  if (m.method === 'Runtime.exceptionThrown') problems.push('JS error: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).split('\n')[0]);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') problems.push('console.error: ' + m.params.args.map(a => a.value ?? a.description ?? '').join(' ').slice(0, 200));
  if (m.method === 'Network.loadingFailed' && !m.params.canceled) problems.push('request failed: ' + m.params.errorText + ' ' + (reqs.get(m.params.requestId) || ''));
  if (m.method === 'Network.requestWillBeSent') reqs.set(m.params.requestId, m.params.request.url);
  if (m.method === 'Network.responseReceived' && m.params.response.status >= 400) problems.push(`HTTP ${m.params.response.status}: ${m.params.response.url}`);
});
const reqs = new Map();
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const evalJs = async expr => (await send('Runtime.evaluate', { expression: expr, returnByValue: true })).result?.result?.value;

await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
let bad = 0;
for (const [label, path, ready, phone] of pages) {
  problems = [];
  await send('Emulation.setDeviceMetricsOverride', phone ? { width: 390, height: 844, deviceScaleFactor: 3, mobile: true } : { width: 1366, height: 800, deviceScaleFactor: 1, mobile: false });
  await send('Emulation.setTouchEmulationEnabled', { enabled: !!phone, maxTouchPoints: phone ? 5 : 0 });
  await send('Page.navigate', { url: 'about:blank' }); await sleep(100);
  const t0 = Date.now();
  await send('Page.navigate', { url: BASE + path });
  let ok = false;
  for (let i = 0; i < WAIT && !ok; i++) { await sleep(250); try { ok = !!(await evalJs(ready)); } catch {} }
  await sleep(1500);   // let late errors show up
  const secs = ((Date.now() - t0) / 1000).toFixed(1);
  if (!ok) problems.push('page did not become ready: ' + ready);
  if (problems.length) bad++;
  console.log(`${problems.length ? 'FAIL' : 'ok  '}  ${label.padEnd(28)} ${secs} s` + problems.map(p => '\n        ' + p).join(''));
}
console.log(bad ? `\n${bad} page(s) with problems` : `\nAll ${pages.length} pages fine`);
ws.close(); chrome.kill(); await sleep(400);
try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(bad ? 1 : 0);

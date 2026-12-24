// Test of the offline mode: save a site, stop the web server, open the site again.
// Usage (project folder, after `npx vite build`): node platform_tests/testbench/tools/offline_test.mjs [site id]
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const SITE = process.argv[2] || 'steinerne_rose';
const WEB = 8300 + Math.floor(Math.random() * 300), DBG = 9900 + Math.floor(Math.random() * 300);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python', ['-m', 'http.server', String(WEB), '--bind', '127.0.0.1', '--directory', 'dist'], { stdio: 'ignore' });
const profile = mkdtempSync(join(tmpdir(), 'offline-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${DBG}`, `--user-data-dir=${profile}`, '--no-first-run',
  '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11', 'about:blank'], { stdio: 'ignore' });

let page;
for (let i = 0; i < 50 && !page; i++) { try { page = (await (await fetch(`http://127.0.0.1:${DBG}/json`)).json()).find(t => t.type === 'page'); } catch {} if (!page) await sleep(200); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let n = 0; const wait = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++n; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async expr => (await send('Runtime.evaluate', { expression: `(async () => { ${expr} })()`, awaitPromise: true, returnByValue: true })).result?.result?.value;
const until = async (expr, secs) => { for (let i = 0; i < secs * 4; i++) { if (await js(`try { return !!(${expr}); } catch { return false; }`)) return true; await sleep(250); } return false; };
const open = async url => { await send('Page.navigate', { url }); await sleep(800); };

const url = `http://127.0.0.1:${WEB}/#/site/${SITE}`;
const result = {};
await send('Page.enable');
await open(url);
result.serviceWorker = await until('navigator.serviceWorker.controller || (await navigator.serviceWorker.ready, false)', 15);
await open(url);   // second visit: now controlled by the service worker
result.controlled = await until('navigator.serviceWorker.controller', 10);
result.firstLoad = await until("document.querySelector('#viewer.ready')", 60);
await js("document.querySelector('[data-offline]').click(); return 1");
result.saved = await until("document.querySelector('[data-offline]').textContent.startsWith('✓')", 60);

server.kill();   // no more network
await sleep(1000);
result.serverDown = !(await fetch(`http://127.0.0.1:${WEB}/`).then(() => true, () => false));
await open('about:blank');
await open(url);
result.offlineSiteOpens = await until("document.querySelector('#viewer.ready')", 60);
result.offlineTitle = await js("return document.querySelector('h1')?.textContent");
result.offlineMeasureOn = await until("!document.querySelector('[data-t=measure]').disabled", 20);

console.log(JSON.stringify(result, null, 2));
ws.close(); chrome.kill(); await sleep(500);
try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(result.offlineSiteOpens ? 0 : 1);

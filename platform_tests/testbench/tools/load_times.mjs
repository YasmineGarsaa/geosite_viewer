// Loading times of the built app at three download speeds (2.5, 10, 20 Mbit/s), full and phone versions of every site.
// Usage (from project/, after `npx.cmd vite build`):  node platform_tests/testbench/tools/load_times.mjs [out.csv]
// Each load: new speed-limited server, browser cache and service worker bypassed, times measured from opening the page.
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const ROOT = new URL('../../../', import.meta.url).pathname.replace(/^\/(\w:)/, '$1');
const DAY = new Date().toISOString().slice(0, 10);
const OUT = process.argv[2] || join(ROOT, `platform_tests/results/load_times_${DAY}.csv`);
const SPEEDS = [2.5, 10, 20];
const sites = JSON.parse(readFileSync(join(ROOT, 'dist/data/sites.json'), 'utf8')).map(s => s.id).filter(id => id !== 'blauer_stein');
const sleep = ms => new Promise(r => setTimeout(r, ms));

const dbg = 9700 + Math.floor(Math.random() * 200);
const profile = mkdtempSync(join(tmpdir(), 'load-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${dbg}`, `--user-data-dir=${profile}`, '--window-size=1280,800',
  '--no-first-run', '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11', 'about:blank'], { stdio: 'ignore' });
let page;
for (let i = 0; i < 60 && !page; i++) { try { page = (await (await fetch(`http://127.0.0.1:${dbg}/json`)).json()).find(t => t.type === 'page'); } catch {} await sleep(250); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let id = 0; const pend = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true })).result?.result?.value;
await send('Network.enable');
await send('Network.setCacheDisabled', { cacheDisabled: true });
await send('Network.setBypassServiceWorker', { bypass: true });

const rows = [];
let port = 8600 + Math.floor(Math.random() * 300);
for (const mbit of SPEEDS) for (const version of ['full', 'mobile']) for (const site of sites) {
  port++;
  const srv = spawn('python', ['platform_tests/testbench/tools/slow_server.py', 'dist', String(port), String(mbit)], { cwd: ROOT, stdio: 'ignore' });
  await sleep(700);
  await send('Page.navigate', { url: `http://127.0.0.1:${port}/?detail=${version}#/site/${site}` });
  const t = Date.now(); let r;
  while (Date.now() - t < 180000) {
    await sleep(500);
    r = await ev('window.__geoLoadMs ? [window.__geoT0, window.__geoFirstViewMs, window.__geoLoadMs] : null').catch(() => null);
    if (r) break;
  }
  const [t0, first, main] = r || [];
  const row = { site, version, mbit, first_view_s: r ? ((t0 + first) / 1000).toFixed(2) : '', main_s: r ? ((t0 + main) / 1000).toFixed(2) : 'timeout' };
  rows.push(row); console.log(Object.values(row).join(','));
  await send('Page.navigate', { url: 'about:blank' }); srv.kill(); await sleep(300);
}
writeFileSync(OUT, `# Loading times of the built app, ${DAY}. Headless Chrome on the laptop (Intel UHD graphics), window 1280x800.\n` +
  `# Speed-limited local server (slow_server.py), cache and service worker bypassed, one load per row. Times from opening the page.\n` +
  `# first_view_s = preview model visible and can be turned; main_s = full or phone version shown.\n` +
  'site,version,mbit,first_view_s,main_s\n' + rows.map(r => Object.values(r).join(',')).join('\n') + '\n');
console.log('wrote', OUT);
ws.close(); chrome.kill(); await sleep(500); try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(0);

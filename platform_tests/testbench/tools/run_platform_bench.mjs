// Repeatable platform benchmark: same models, same window, 3 runs each, headless Chrome with the laptop GPU.
// Usage (from project/):  node platform_tests/testbench/tools/run_platform_bench.mjs [out.csv]
// Starts its own range server on the project folder and writes one CSV row per run.
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, statSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const ROOT = new URL('../../../', import.meta.url).pathname.replace(/^\/(\w:)/, '$1');
const OUT = process.argv[2] || join(ROOT, 'platform_tests/results/platform_bench_' + new Date().toISOString().slice(0, 10) + '.csv');
const TESTS = 'threejs:medium,threejs:large,threejs:rhyolite,threejs:points,threejs:lidar,modelviewer:medium,modelviewer:large,modelviewer:rhyolite,potree:points';
const FILES = { medium: 'outcrop_medium.glb', large: 'outcrop_large.glb', rhyolite: 'real/rhyolite_outcrop.glb',
  points: 'outcrop_points.ply', lidar: 'real/grandcanyon_points.ply' };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const httpPort = 8300 + Math.floor(Math.random() * 300), dbg = 9400 + Math.floor(Math.random() * 300);

const server = spawn('python', ['platform_tests/testbench/tools/range_server.py', String(httpPort), '.'], { cwd: ROOT, stdio: 'ignore' });
const profile = mkdtempSync(join(tmpdir(), 'bench-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${dbg}`, `--user-data-dir=${profile}`, '--window-size=1280,800',
  '--no-first-run', '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11', 'about:blank'], { stdio: 'ignore' });
let page;
for (let i = 0; i < 60 && !page; i++) { try { page = (await (await fetch(`http://127.0.0.1:${dbg}/json`)).json()).find(t => t.type === 'page'); } catch {} await sleep(250); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let id = 0; const pend = new Map();
ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if (pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true })).result?.result?.value;

await send('Network.enable'); await send('Network.setCacheDisabled', { cacheDisabled: true });
await sleep(1500);
await send('Page.navigate', { url: `http://127.0.0.1:${httpPort}/platform_tests/testbench/runner.html?reps=3&tests=${TESTS}` });
const t0 = Date.now();
while (!(await ev('window.__done')) && Date.now() - t0 < 30 * 60000) await sleep(3000);
const res = await ev('window.__results') || [];
const gpu = await ev('(()=>{const g=document.createElement("canvas").getContext("webgl");const e=g.getExtension("WEBGL_debug_renderer_info");return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):"?"})()');
const cols = ['platform', 'model', 'run', 'file_mb', 'load_ms', 'fps_median', 'p95_frame_ms', 'first_frame_hitch_ms', 'stalls_over_100ms', 'status'];
const rows = res.map(r => {
  const f = FILES[r.model]; const mb = f && r.platform !== 'Potree' ? (statSync(join(ROOT, 'platform_tests/testbench/models', f)).size / 1e6).toFixed(1) : '';
  return cols.map(c => c === 'file_mb' ? mb : (r[c] ?? '')).join(',');
});
writeFileSync(OUT, `# Platform benchmark, ${new Date().toISOString().slice(0, 10)}. Headless Chrome, window 1280x800, GPU: ${gpu}. Local range server, cache disabled, 3 runs per test.\n# load_ms = page start until the model is drawn; fps_median over 8 s after 1 s warm-up (browser frame rate is capped at 60).\n` + cols.join(',') + '\n' + rows.join('\n') + '\n');
console.log('wrote', OUT, rows.length, 'rows; GPU', gpu);
ws.close(); chrome.kill(); server.kill(); await sleep(500); try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(0);

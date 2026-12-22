// Sharp screenshots for the thesis: drives a headless Chrome through the DevTools protocol (no extra packages).
// Usage: node shoot.mjs shots.json
//   shots.json: [{ "url": "...", "out": "file.png", "width": 1280, "height": 800, "scale": 2, "mobile": false,
//                  "waitFor": "JS expression that becomes true", "run": "JS to run before the shot (may be async)",
//                  "clip": "CSS selector to crop to (optional)", "delay": 800 }]
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const shots = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const port = 9333 + Math.floor(Math.random() * 500);
const profile = mkdtempSync(join(tmpdir(), 'shoot-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  '--no-first-run', '--hide-scrollbars', '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11', 'about:blank'],
  { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function target() {
  for (let i = 0; i < 50; i++) {
    try { const l = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const p = l.find(t => t.type === 'page'); if (p) return p; } catch {}
    await sleep(200);
  }
  throw new Error('Chrome did not start');
}

const page = await target();
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let id = 0; const pending = new Map();
ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const evalJs = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || 'JS error');
  return r.result?.result?.value;
};

await send('Page.enable'); await send('Runtime.enable');
for (const s of shots) {
  const scale = s.scale || 2;
  await send('Emulation.setDeviceMetricsOverride', { width: s.width || 1280, height: s.height || 800, deviceScaleFactor: scale, mobile: !!s.mobile });
  await send('Emulation.setTouchEmulationEnabled', { enabled: !!s.mobile, maxTouchPoints: s.mobile ? 5 : 0 });
  await send('Page.navigate', { url: s.url });
  await sleep(500);
  if (s.waitFor) {
    let ok = false;
    for (let i = 0; i < 240 && !ok; i++) { try { ok = !!(await evalJs(s.waitFor)); } catch {} if (!ok) await sleep(250); }
    if (!ok) console.warn('timeout waiting for', s.waitFor, 'in', s.out);
  }
  if (s.run) console.log(s.out, 'run ->', await evalJs(`(async () => { ${s.run} })()`));
  await sleep(s.delay ?? 800);
  const params = { format: 'png', captureBeyondViewport: false };
  if (s.clip) {
    const rect = await evalJs(`(() => { const r = document.querySelector(${JSON.stringify(s.clip)}).getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, width: r.width, height: r.height }; })()`);
    params.clip = { ...rect, scale: 1 };
  }
  const shot = await send('Page.captureScreenshot', params);
  writeFileSync(s.out, Buffer.from(shot.result.data, 'base64'));
  console.log('saved', s.out);
}
ws.close(); chrome.kill();
await sleep(500);
try { rmSync(profile, { recursive: true, force: true }); } catch {}

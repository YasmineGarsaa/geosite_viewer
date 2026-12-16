// Shared benchmark helper: identical measurements on every test page.
// Results end up in window.__bench and in a small overlay panel.
window.__bench = { platform: document.title, model: new URLSearchParams(location.search).get('model') || 'medium', status: 'loading' };

const panel = document.createElement('div');
panel.id = 'bench';
panel.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:99;background:rgba(0,0,0,.72);color:#fff;font:12px/1.45 monospace;padding:8px 10px;border-radius:6px;white-space:pre;pointer-events:none';
document.addEventListener('DOMContentLoaded', () => document.body.appendChild(panel));

function show() {
  const b = window.__bench;
  panel.textContent = Object.entries(b).filter(([k]) => k !== 'platform').map(([k, v]) => `${k}: ${v}`).join('\n');
}

// Call when the model is visible on screen.
window.benchLoaded = function (extra = {}) {
  const b = window.__bench;
  b.load_ms = Math.round(performance.now());
  Object.assign(b, extra);
  if (performance.memory) b.js_heap_mb = +(performance.memory.usedJSHeapSize / 1e6).toFixed(0);
  b.status = 'measuring fps';
  show();
  if (window.benchAfterFrame) requestAnimationFrame(() => requestAnimationFrame(() => { Object.assign(b, window.benchAfterFrame()); show(); }));
  // first frames include GPU upload: record the hitch, then measure FPS over 6 s after 1 s warm-up
  let frames = 0, hitch = 0, t0 = null, last = performance.now();
  const dts = [];
  const start = last;
  function tick(now) {
    const dt = now - last;
    last = now;
    if (now - start < 1000) { hitch = Math.max(hitch, dt); return requestAnimationFrame(tick); }
    if (t0 === null) t0 = now;
    frames++;
    dts.push(dt);
    if (now - t0 < 8000) return requestAnimationFrame(tick);
    dts.sort((x, y) => x - y);
    const med = dts[Math.floor(dts.length / 2)], p95 = dts[Math.floor(dts.length * 0.95)];
    b.first_frame_hitch_ms = Math.round(hitch);
    b.fps_avg = +(frames / ((now - t0) / 1000)).toFixed(1);
    b.fps_median = +(1000 / med).toFixed(1);       // robust to one-off stalls
    b.p95_frame_ms = +p95.toFixed(1);
    b.stalls_over_100ms = dts.filter(d => d > 100).length;
    if (performance.memory) b.js_heap_mb = +(performance.memory.usedJSHeapSize / 1e6).toFixed(0);
    b.status = 'done';
    show();
    console.log('[BENCH]', JSON.stringify(b));
  }
  requestAnimationFrame(tick);
};
window.benchError = function (e) {
  window.__bench.status = 'error: ' + e;
  show();
  console.log('[BENCH]', JSON.stringify(window.__bench));
};

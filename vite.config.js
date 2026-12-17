import { defineConfig } from 'vite';
import fs from 'node:fs';

// Dev-only helper: tools/thumbnails.html sends JPEG snapshots here; they are saved to public/images/<id>.jpg
function saveThumbnails() {
  return {
    name: 'save-thumbnails',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/__thumb', (req, res) => {
        const id = new URL(req.url, 'http://localhost').searchParams.get('id') || '';
        if (req.method !== 'POST' || !/^[a-z0-9_]+$/.test(id)) { res.statusCode = 400; return res.end('bad request'); }
        const parts = [];
        req.on('data', c => parts.push(c));
        req.on('end', () => {
          fs.mkdirSync('public/images', { recursive: true });
          fs.writeFileSync(`public/images/${id}.jpg`, Buffer.concat(parts));
          res.end('saved');
        });
      });
    },
  };
}

export default defineConfig({
  base: './',                                   // works on GitHub Pages under /<repo>/
  plugins: [saveThumbnails()],
  optimizeDeps: { entries: ['index.html'] },    // do not scan the platform test pages
  server: { host: '127.0.0.1', port: 5173, watch: { ignored: ['**/platform_tests/**', '**/public/models/**'] } },
  build: { outDir: 'dist', chunkSizeWarningLimit: 900 },
});

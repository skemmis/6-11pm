// node tools/render_still.js OUT.png [rel]  (run from this folder; serves tools/ over http and renders the still)
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const dir = path.join(__dirname); const out = process.argv[2]; const rel = process.argv[3] || '10';
const srv = http.createServer((q, s) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.statusCode = 404; s.end(); } else s.end(d); }); }).listen(8765);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1520, height: 1520 } });
  p.on('console', m => console.log('page:', m.text()));
  await p.goto(`http://localhost:8765/render_still.html?rel=${rel}`);
  await p.waitForFunction(() => window.DONE, null, { timeout: 180000 });
  const d = await p.evaluate(() => window.DONE);
  if (d.startsWith('ERR')) console.log(d); else fs.writeFileSync(out, Buffer.from(d.split(',')[1], 'base64'));
  await b.close(); srv.close();
})();

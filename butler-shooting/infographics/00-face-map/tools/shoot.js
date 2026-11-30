// node tools/shoot.js OUTDIR  : screenshots of the page at several scroll positions, laptop and phone, light and dark
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const root = (process.env.ROOT || path.join(__dirname, '..', process.env.SUB || '')), out = process.argv[2];
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.statusCode = 404; s.end(); } else { if (f.endsWith('.html')) s.setHeader('content-type', 'text/html'); if (f.endsWith('.webp')) s.setHeader('content-type', 'image/webp'); s.end(d); } }); }).listen(8766);
(async () => {
  const b = await chromium.launch();
  const sizes = (process.argv[3] || 'laptop:1280x720,phone:390x844').split(',');
  const ps = (process.argv[4] || '0,0.17,0.26,0.35,0.44,0.6,0.7,0.84,1').split(',').map(Number);
  const scheme = process.argv[5] || 'light';
  for (const sz of sizes) {
    const [name, dim] = sz.split(':'); const [w, h] = dim.split('x').map(Number);
    const p = await b.newPage({ viewport: { width: w, height: h }, colorScheme: scheme });
    p.on('console', m => { if (m.type() === 'error') console.log(name, 'console:', m.text()); }); p.on('pageerror', e => console.log(name, 'pageerror:', e.message));
    await p.goto('http://localhost:8766/index.html'); await p.waitForTimeout(1500);
    for (const f of ps) {
      await p.evaluate(f => scrollTo(0, f * (document.documentElement.scrollHeight - innerHeight)), f); await p.waitForTimeout(250);
      await p.screenshot({ path: `${out}/${name}-${scheme}-${String(Math.round(f * 100)).padStart(3, '0')}.png` });
    }
    await p.close();
  }
  await b.close(); srv.close();
})();

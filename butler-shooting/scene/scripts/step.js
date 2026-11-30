// usage: node step.js url outdir T1,T2,... [w h]
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const fs = require('fs');
(async () => {
  const [,, url, outdir, ts0, w, h, off] = process.argv; const ts = ts0.startsWith('@') ? fs.readFileSync(ts0.slice(1), 'utf8') : ts0;
  fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: +(w||1280), height: +(h||720) } });
  await p.route('**/three.min.js', r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/three.min.js'), contentType: 'application/javascript' }));
  await p.route('**/GLTFLoader.js', r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/GLTFLoader.js'), contentType: 'application/javascript' }));
  await p.route('**/OrbitControls.js', r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/OrbitControls.js'), contentType: 'application/javascript' }));
  await p.route('https://fonts.**', r => r.abort());
  p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('console:', m.text()); });
  p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto(url);
  await p.waitForFunction(() => window.__at, null, { timeout: 60000 });
  let i = +(off || 0);
  for (const T of ts.split(',').map(Number)) {
    const t = Date.now();
    await p.evaluate(T => window.__at(T), T);
    await p.screenshot({ path: `${outdir}/f${String(i++).padStart(4, '0')}.png` });
    if (i < 4) console.log('T', T, 'ms', Date.now() - t);
  }
  await b.close();
})();

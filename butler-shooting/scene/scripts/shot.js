const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const fs = require('fs');
(async () => {
  const [,, url, out, wait, w, h] = process.argv;
  const b = await chromium.launch({ args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: +(w||1920), height: +(h||1080) } });
  await p.route('**/three.min.js', r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/three.min.js'), contentType: 'application/javascript' }));
  await p.route('**/GLTFLoader.js', r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/GLTFLoader.js'), contentType: 'application/javascript' }));
  await p.route('https://fonts.**', r => r.abort());
  p.on('console', m => console.log('console:', m.text()));
  p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto(url);
  if (/#(still|aerial|mid)/.test(url)) await p.waitForFunction(() => document.body.dataset.drawn === '1', null, { timeout: 240000 });
  const shots = (process.env.SHOTS || '').split(',').filter(Boolean).map(Number);
  if (shots.length) { let t0 = 0; for (const s of shots) { await p.waitForTimeout(s - t0); t0 = s; await p.screenshot({ path: out.replace('.png', '_' + s + '.png') }); } }
  else { await p.waitForTimeout(+(wait||3000)); await p.screenshot({ path: out }); }
  await b.close();
})();

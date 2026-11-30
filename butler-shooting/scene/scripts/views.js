const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  for (const f of ['three.min.js','GLTFLoader.js','OrbitControls.js']) await p.route('**/' + f, r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/' + f), contentType: 'application/javascript' }));
  await p.route('https://fonts.**', r => r.abort());
  p.on('pageerror', e => console.log('pageerror:', e.message));
  p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  await p.goto('http://localhost:8765/explore.html');
  await p.waitForFunction(() => !document.getElementById('status'), null, { timeout: 120000 });
  fs.mkdirSync('chk/ex', { recursive: true });
  for (let i = 0; i < 6; i++) { await p.evaluate(i => window.__view(i), i); await p.waitForTimeout(2500); await p.screenshot({ path: `chk/ex/v${i}.png`, timeout: 120000 }); console.log('view', i); }
  await b.close();
})();

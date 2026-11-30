// usage: node fit.js out.png '{"json overrides"}'  -> model edges (red) over the frozen frame, plus the porion (cyan)
const { chromium } = require('/opt/node22/lib/node_modules/playwright'); const fs = require('fs');
(async () => {
  const [,, out, fit] = process.argv;
  const b = await chromium.launch({ args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  for (const f of ['three.min.js','GLTFLoader.js']) await p.route('**/'+f, r => r.fulfill({ body: fs.readFileSync('/tmp/claude-0/work/vendor/'+f), contentType: 'application/javascript' }));
  await p.route('https://fonts.**', r => r.abort());
  await p.addInitScript(f => { window.FIT = JSON.parse(f || '{}'); }, fit || '{}');
  p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto('http://localhost:8765/index.html#test'); await p.waitForFunction(() => window.__at, null, { timeout: 60000 });
  await p.evaluate(() => window.__at(5.2));
  const r = await p.evaluate(() => {
    const crowd = []; world.traverse(o => { if (o.isInstancedMesh && o.visible) { crowd.push(o); o.visible = false; } });
    rW.render(world, cam); rO.render(over, cam); crowd.forEach(o => o.visible = true);
    const c = document.createElement('canvas'); c.width = cWorld.width; c.height = cWorld.height; const x = c.getContext('2d'); x.drawImage(cWorld, 0, 0); x.drawImage(cOver, 0, 0);
    const pr = ARRIVAL.clone().project(cam); return { over: cOver.toDataURL(), url: c.toDataURL(), por: [(pr.x + 1) / 2, (1 - pr.y) / 2], zoom: $('zoom').style.transform };
  });
  fs.writeFileSync('/tmp/claude-0/work/fit_model.png', Buffer.from(r.url.split(',')[1], 'base64'));
  fs.writeFileSync('/tmp/claude-0/work/fit_over.png', Buffer.from(r.over.split(',')[1], 'base64'));
  console.log(JSON.stringify({ por: r.por, zoom: r.zoom }));
  await b.close();
})();

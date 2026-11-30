// usage: node render.js pose.json outprefix scale
const { chromium } = require('/opt/node22/lib/node_modules/playwright'); const fs = require('fs');
const [,, poseF, out, scale = '2', jobsF] = process.argv;
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 400, height: 300 } }); p.on('pageerror', e => console.log('err', e.message)); p.on('console', m => console.log('log', m.text()));
  await p.goto('http://localhost:8765/photo.html'); console.log(await p.evaluate(() => window.ready));
  const pose = JSON.parse(fs.readFileSync(poseF)); const jobs = JSON.parse(fs.readFileSync(jobsF));
  const W = Math.round(pose.W * +scale), H = Math.round(pose.H * +scale);
  for (const j of jobs) {
    const r = await p.evaluate(({ pose, W, H, j }) => { const r = window.render(Object.assign({ pose, W, H }, j)); return { r, url: document.querySelector('canvas').toDataURL('image/png') }; }, { pose, W, H, j });
    fs.writeFileSync(`${out}_${j.name}.png`, Buffer.from(r.url.split(',')[1], 'base64')); console.log(j.name, JSON.stringify(r.r));
  }
  await b.close();
})();

// Renders one teaser clip from a render copy of a page, stepping virtual time 1/30 s per frame.
const { chromium } = require('playwright');
const [,, clip, outdir, mode] = process.argv;
const seed = s => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const C = {
  'sight-shots': { page: 'ear-render', secs: 5, ready: () => document.getElementById('loading').hidden,
    at: (t, i) => `(${JSON.stringify(t)} >= 0.5 && Math.abs(((${t} - 0.5) / 0.26) - Math.round((${t} - 0.5) / 0.26)) < 0.06 && ${t} <= 4.6) ? fire() : 0` },
  'turn-fire': { page: 'target-render2', secs: 5, ready: () => window.__ready && window.__ready(),
    at: t => `window.__T = -15.6 + ${t}; (${t} >= 0.4 && Math.abs(((${t} - 0.4) / 0.3) - Math.round((${t} - 0.4) / 0.3)) < 0.06 && ${t} <= 4.7) ? window.__fire() : 0` },
  'margin-path': { page: 'margin-render', secs: 4, ready: () => window.__ready && window.__ready(),
    at: t => `{ const P = window.__path, t = ${t}, e = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3);
      const g = Math.max(0.0001, e((t - 0.3) / 1.2)); P.pathMesh.scale.y = g;
      P.pathMesh.position.copy(P.p0).addScaledVector(P.pd, g * P.pathLen / 2 - 200);
      window.__T = -202.2 + Math.max(0, Math.min(2.5, t - 1.5)); }` },
}[clip];
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, colorScheme: 'dark' });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.addInitScript(() => { let s = 20241013; Math.random = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; });
  await p.goto(`http://localhost:8767/sections/${C.page}/index.html`, { waitUntil: 'commit' });
  const t0 = Date.now(); while (!(await p.evaluate(C.ready).catch(() => false))) { if (Date.now() - t0 > 90000) throw new Error('not ready'); await p.evaluate(() => window.__step && window.__step(16)).catch(() => 0); await new Promise(r => setTimeout(r, 300)); }
  await p.evaluate(() => document.querySelectorAll('video').forEach(v => { v.pause(); v.muted = true; }));
  const N = C.secs * 30, pick = mode === 'test' ? [0, Math.round(N * .35), Math.round(N * .65), N - 1] : null;
  for (let i = 0; i < N; i++) {
    const t = i / 30;
    await p.evaluate(C.at(t, i)); await p.evaluate(() => window.__step(1000 / 30));
    if (!pick || pick.includes(i)) await p.screenshot({ path: `${outdir}/f${String(pick ? pick.indexOf(i) : i).padStart(4, '0')}.png` });
  }
  await b.close();
})();

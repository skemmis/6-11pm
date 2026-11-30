const { chromium } = require('playwright');
const [,, mode, outdir] = process.argv; // mode: test | all
// keyframes from the measured track (Moving Target data.json), smoothed: rel degrees, + = short of the rifle, - = past it toward the chart screen
const K = [[0, 21], [0.6, 21], [1.8, -26], [3.4, -24], [4.8, 10], [6, 10]];
const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const relAt = t => { for (let i = 0; i < K.length - 1; i++) { const [a, ra] = K[i], [b, rb] = K[i + 1]; if (t <= b) return ra + (rb - ra) * ease((t - a) / (b - a)); } return K[K.length - 1][1]; };
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, colorScheme: 'dark' });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8767/sections/target-render/index.html', { waitUntil: 'commit' });
  await p.waitForFunction(() => window.__ready && window.__ready(), null, { timeout: 90000 });
  const N = mode === 'test' ? 4 : 180;
  for (let i = 0; i < N; i++) {
    const t = mode === 'test' ? [0, 1.8, 3.4, 6][i] : i / 30;
    await p.evaluate(r => window.__draw(r), relAt(t));
    await p.screenshot({ path: `${outdir}/f${String(i).padStart(4, '0')}.png` });
  }
  await b.close();
})();

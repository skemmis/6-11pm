// A word lifts out of a dimmed chart and scales up to fill the centre column (teaser keyword pulls).
const { chromium } = require('playwright');
const [,, page, containerSel, word, anchorSel, anchorY, outdir, mode] = process.argv;
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5, colorScheme: 'dark' });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://localhost:8767/sections/${page}/index.html`, { waitUntil: 'commit' });
  await p.waitForTimeout(9000);
  await p.addStyleTag({ content: 'html,body{background:#0b0b0c!important} #soundbar,#mute,.soundbar{display:none!important} *{animation:none!important;transition:none!important}' });
  const info = await p.evaluate(async ([containerSel, word, anchorSel, anchorY]) => {
    await document.fonts.load('900 200px "Libre Franklin"');
    const a = document.querySelector(anchorSel); window.scrollTo(0, a.getBoundingClientRect().top + scrollY - +anchorY);
    await new Promise(r => setTimeout(r, 1500));
    const el = document.querySelector(containerSel), re = new RegExp('(^|[^A-Za-z])(' + word.replace(/ /g, '\\s') + ')([^A-Za-z]|$)', 'i');
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n, m;
    while ((n = w.nextNode())) if ((m = re.exec(n.data))) break;
    if (!m) return null;
    const rg = document.createRange(), st = m.index + m[1].length; rg.setStart(n, st); rg.setEnd(n, st + m[2].length);
    const span = document.createElement('x-pull'); rg.surroundContents(span); span.id = 'pullSrc';
    const r = span.getBoundingClientRect(), cs = getComputedStyle(span);
    const ov = document.createElement('div'); ov.id = 'pullOv'; ov.style.cssText = 'position:fixed;inset:0;background:#0b0b0c;opacity:0;z-index:2147483600';
    const A = document.createElement('div'); A.id = 'pullA'; A.textContent = span.textContent;
    A.style.cssText = `position:fixed;left:0;top:0;white-space:pre;z-index:2147483601;font-family:${cs.fontFamily};font-size:${cs.fontSize};font-weight:${cs.fontWeight};font-style:${cs.fontStyle};letter-spacing:${cs.letterSpacing};color:${cs.color};line-height:normal;transform-origin:50% 50%`;
    const B = document.createElement('div'); B.id = 'pullB'; B.textContent = span.textContent;
    B.style.cssText = 'position:fixed;left:0;top:0;white-space:pre;z-index:2147483602;font-family:"Libre Franklin";font-weight:900;font-size:200px;color:#fff;line-height:1;opacity:0;transform-origin:50% 50%;letter-spacing:-0.01em';
    document.body.append(ov, A, B);
    const ra = A.getBoundingClientRect(), rb = B.getBoundingClientRect();
    return { r: { x: r.x, y: r.y, w: r.width, h: r.height }, aw: ra.width, ah: ra.height, bw: rb.width, bh: rb.height, text: span.textContent };
  }, [containerSel, word, anchorSel, anchorY]);
  if (!info) { console.log('word not found'); await b.close(); return; }
  console.log(JSON.stringify(info));
  // freeze the page into two stills (word in place, word lifted out), then animate over them on a blank page
  await p.evaluate(async () => { window.requestAnimationFrame = () => 0; document.querySelectorAll('video').forEach(v => v.pause()); await new Promise(r => setTimeout(r, 300)); for (const id of ['pullOv', 'pullA', 'pullB']) document.getElementById(id).style.display = 'none'; });
  info.r = await p.evaluate(() => { const r = document.getElementById('pullSrc').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; }); // after the freeze, in case the page moved
  await p.screenshot({ path: `${outdir}/bg1.png` });
  await p.evaluate(() => { document.getElementById('pullSrc').style.color = 'transparent'; });
  await p.screenshot({ path: `${outdir}/bg0.png` });
  const font = (await p.evaluate(() => document.getElementById('pullA').style.cssText)).replace(/display:\s*none;?/, '');
  await p.close();
  const q = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  await q.goto(`http://localhost:8767/sections/${page}/index.html`, { waitUntil: 'commit' }); // same origin, for the fonts
  const fs = require('fs'), b64 = f => 'data:image/png;base64,' + fs.readFileSync(`${outdir}/${f}`).toString('base64');
  await q.setContent(`<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Franklin:ital,wght@0,500;0,600;0,700;0,800;0,900;1,800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@500;600&display=swap"><style>html,body{margin:0;background:#0b0b0c;overflow:hidden}img{position:fixed;left:0;top:0;width:1280px;height:720px}</style></head><body>
    <img id="bg1" src="${b64('bg1.png')}"><img id="bg0" src="${b64('bg0.png')}" style="opacity:0">
    <div id="pullOv" style="position:fixed;inset:0;background:#0b0b0c;opacity:0"></div>
    <div id="pullA" style="position:fixed;left:0;top:0;width:${info.r.w + 6}px;height:${info.r.h}px;background:url(${b64('bg1.png')}) ${-info.r.x + 3}px ${-info.r.y}px / 1280px 720px no-repeat;transform-origin:50% 50%"></div>
    <div id="pullB" style="position:fixed;left:0;top:0;white-space:pre;font-family:'Libre Franklin';font-weight:900;font-size:200px;color:#fff;line-height:1;opacity:0;transform-origin:50% 50%;letter-spacing:-0.01em">${info.text}</div></body></html>`);
  await q.evaluate(async () => { await document.fonts.load('900 200px "Libre Franklin"'); await document.fonts.load(getComputedStyle(document.getElementById('pullA')).font); await document.fonts.ready; });
  info.aw = info.r.w + 6; info.ah = info.r.h; // the clone is the word's own pixels, cut from the still
  const m2 = await q.evaluate(() => { const a = document.getElementById('pullA').getBoundingClientRect(), b = document.getElementById('pullB').getBoundingClientRect(); return [a.width, a.height, b.width, b.height]; });
  console.log('measures', m2, 'vs', info.aw, info.ah, info.bw, info.bh);
  const cx0 = info.r.x + info.r.w / 2, cy0 = info.r.y + info.r.h / 2;
  const sB0 = info.r.w / info.bw, sB1 = Math.min(560 / 1.5 / info.bw, 340 / 1.5 / (info.bh * 0.75));
  const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const N = mode === 'test' ? 4 : 90;
  for (let i = 0; i < N; i++) {
    const t = mode === 'test' ? [0, 0.8, 1.2, 2.9][i] : i / 30;
    const k = ease((t - 0.4) / 1.2), x = cx0 + (640 - cx0) * k, y = cy0 + (360 - cy0) * k;
    const sB = sB0 * Math.pow(sB1 / sB0, k), sA = sB * info.bw / info.r.w, fade = ease((t - 0.5) / 0.5);
    await q.evaluate(([x, y, sA, sB, k, fade, aw, ah, bw, bh, t]) => {
      document.getElementById('bg0').style.opacity = t >= 0.4 ? '1' : '0';
      document.getElementById('pullOv').style.opacity = String(0.8 * k);
      const A = document.getElementById('pullA'), B = document.getElementById('pullB');
      A.style.transform = `translate(${x - aw / 2}px, ${y - ah / 2}px) scale(${sA})`; A.style.opacity = t >= 0.4 ? String(1 - fade) : '0'; // before the lift the still itself shows the word
      B.style.transform = `translate(${x - bw / 2}px, ${y - bh / 2}px) scale(${sB})`; B.style.opacity = String(fade);
    }, [x, y, sA, sB, k, fade, info.aw, info.ah, info.bw, info.bh, t]);
    await q.screenshot({ path: `${outdir}/f${String(i).padStart(4, '0')}.png` });
  }
  await b.close();
})();

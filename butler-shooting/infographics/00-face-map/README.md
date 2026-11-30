# The ear by area (face map)

Sam's idea (October 15, 2026): a picture of Trump's face, coloured by what a bullet would do, whose colours then form a pie chart, to show how small the ear is as a target before the rest of the Butler series complicates it. It sets up the card "What are the chances he would get hit in the ear?" in the joined page. The "Face map" thread owns this folder.

- `template.html` is the page (since v4, Sam's "one or two things" rule: the sight fills the screen on night ground, one zone lit at a time, a pie with one label; `template-v3-paper.html` keeps the earlier paper layout); `prep.py` fills it from the 3D thread's files and writes `index.html` and `face.webp`. Rebuild with `python3 prep.py`.
- `face_raw.png` is the fitted shortlan head and hair rendered at the shot (face 10 degrees short of the rifle, head level) in the exact frame of `assets/dashboard/face_map_rel10.png`, by `tools/render_still.js` (run `NODE_PATH=$(npm root -g) node tools/render_still.js face_raw.png 10`; it needs `tools/head_model.glb.txt` and `tools/hair.glb.txt`, copies of `assembly/shared/`).
- Every number comes from `results/speech_luck.json`, `quoted.three_outcomes.area_circle_19cm` (Sam, 2026-10-16: three outcomes; skin grazes count as a serious wound): ear only 1.5%, serious wound or death 36.8%, miss 61.7%. v6 was rebuilt with `tools/rebuild_from_live.py` (prep.py not rerun, so face.webp is unchanged). The four-slice v5 is kept as `template-v5-four-slices.html` and `index-v5-four-slices.html`.
- These are shares of area, not odds (RESULTS.md, "The ear by surface area"). The page says so on its last caption.
- The page is a scroll section (assembly/CONTRACT.md): it loads `../../section.js` and `../../tokens.css` and registers `kind: 'scroll'`. It loads about 150 KB. Credits for the sources panel are in `sources-for-panel.md`.
- `tools/shoot.js OUTDIR [sizes] [scroll fractions] [light|dark]` takes screenshots in Chromium.

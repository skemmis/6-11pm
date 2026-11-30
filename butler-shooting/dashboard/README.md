# Butler shot one: dashboard source

The video thread's dashboard, published at https://claude.ai/artifact/NaNgJruoszXD4zpSHHrZka. One file, index.html: plain JavaScript and Three.js 0.160 from a CDN. Reuse any part.

## Files

- `index.html`: the whole page.
- `data.json`: every number the page shows, built by `build/dash_prep.py` from `../assets/dashboard/` and `../video/`.
- `head_model.glb.txt`, `hair.glb.txt`: the 3D models in base64, because the artifact host refuses `.glb` files. The page decodes them with `atob` and `GLTFLoader.parse`.
- `hitmaps/`: shooter's-eye hit maps, one per head angle. `overlay_*.png` is the picture; `codes_*.png` stores an outcome code per pixel, so one pixel read classifies a shot.
- The video (`rsbn.webm`, `rsbn.mp4`, 9 MB each) lives only with the published artifact. The clip runs 22 seconds; the first bullet passes his head at 12.000 s.
- `build/`: the scripts behind the data (head angle, cleaning, smoothing, `dash_prep.py`).

## Components worth reusing (functions in index.html)

- **Rifle-sight view.** `pose()` turns the head model to a given angle; the orthographic camera looks along the fire direction (`D.model.fire_dir_torso`). `drawShooterOverlay()` lays the hit map for the nearest angle over the render.
- **Shot cloud.** `fire()` draws shots from the spread model in `D.dispersion` (aim point plus a normal spread in mm). `codeAt()` reads the outcome of each shot from the code PNG, using `D.hitmaps.half_width_mm` and `centre_below_skull_mm`. A click-to-shoot infographic needs only `fire()`, `codeAt()` and one hit map.
- **Top-down view.** The second renderer looks down the +y axis with screen-up = +z. Skin is see-through, hair and suit are hidden, and `earZoneUV()` places the bullet path through the middle of the ear-only zone.
- **Odds by angle.** `rowAt()` and `interp0()` read `D.outcomes` (the 3D thread's `outcomes_by_turn.json`, 3 mm rule); `drawCurve()` and `drawBars()` draw them.
- **Video sync.** `relAt(t)` gives his face angle at clip time t; `boxAt(t)` gives the crop for the close-up.

Angles follow the 3D thread's convention: `rel` is the face angle to the rifle, 0 = facing the rifle, negative = turned past it to his right, 90 = right ear toward the rifle.

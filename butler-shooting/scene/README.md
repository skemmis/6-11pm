# Opening scene: the broadcast becomes a model of the show grounds

The "Opening scene" thread owns this folder. It builds the article's opening page. On that page the Right Side Broadcasting Network (RSBN) live stream of the Butler rally slows as the first shot nears and pauses on the frame where the bullet reaches Donald Trump's ear. A 3D model of the Butler Farm Show grounds then fades in over the frame, seen from the same camera position and lens. Finally the view pulls back to show where Thomas Crooks lay on the roof of an AGR International building.

**Opening page:** https://claude.ai/artifact/1B7vZ6Sq6uXeL6fVtG1ZHU ("Butler, 6:11 p.m.")

**Explore page:** https://claude.ai/artifact/Ug1cMXSG1RNybmDGjAq6Q7 ("Butler Grounds Model"). Readers can turn and zoom the model freely and jump to six viewpoints: the whole scene, the broadcast camera, Crooks's line of sight, the podium, overhead and the counter-sniper's roof.

Both pages build the model with the same script, `page/grounds.js`. The opening page draws the world solid on one canvas and the annotations (the see-through head, the bullet's path and the markers) on a second canvas above it. One clock drives the video, captions, labels and camera, so they cannot drift apart. In a local copy, `#test` and `window.__at(T)` hold the page at any moment, and `scripts/step.js` uses them to render frames.

## Files

| File | What it is |
|---|---|
| `camera_solve.json` | Positions of the RSBN camera, the podium and the rifle in metres, with uncertainties and a note on how they were checked. The rifle bearing is 18.8 degrees, 139.4 metres from the head, and 88 degrees to the right of the stage's facing. The camera stood on the press riser, 32 metres out from the podium. |
| `impact_frame_overlay.png` | The first still: the project's head model drawn over RSBN main frame 15039. |
| `scene_model_stills.png` | Four panels: the broadcast frame, a half blend, the model alone, and an aerial view. |
| `model_vs_frame_blend.png` | The current model (the suited body and the crowd) blended half and half with the impact frame. |
| `site/` | The site research: the layout of the stage, bleachers and riser, with overlays on the July 28, 2024 aerial photograph. |
| `page/` | Page source: `index.html` (opening), `explore.html`, `grounds.js` (shared model builder), `scene.glb` (ground buildings, trees and rally structures), `crowd.glb` and `crowd_lo.glb` (crowd figures, full and simplified for the distant field), `ground.jpg` (ground texture) and `rows.json` (bleacher rows). The published page also carries `opening.mp4` and `opening.webm`, an 18-second clip cut from the 1080p broadcast (video/speech-1080p.webm) starting at 486.333 s, and base64 copies of the GLB files. |
| `models/` | `Suit_Male.glb` is the stand-in suited body. `trump_body_candidates.png` shows four Sketchfab Trump bodies that Sam can download. |
| `scripts/` | The build scripts. `ept_fetch.py` and `rasters.py` fetch the lidar and build height grids. `buildings.py`, `osm_bld.py` and `scene_perm.py` extract buildings and trees. `ortho*.py` fetch the imagery. `make_glb.py` uses `layout.json` to write the scene. `make_crowd.py` writes the crowd. `fit.py` and `fit0.json` hold the camera fit. `shot.js` is the headless screenshot tool. |

## Sources

- **Ground and buildings.** The U.S. Geological Survey's 3DEP lidar (Western Pennsylvania, 2019) is read straight from the public point-cloud store and gridded at 0.5 metres. Building footprints come from OpenStreetMap.
- **Ground texture.** The Maxar aerial photograph of July 28, 2024 comes through Esri's Wayback archive. Esri's 2025 image fills its gaps. A pole barn built in 2025 now covers the stage site, so the current imagery could not be used.
- **Rally structures.** The stage, bleachers, press riser and screens were placed from the House Task Force's drone photograph and the Senate committee's site figure. Their sizes are estimates.
- **People.** The crowd uses Quaternius's "Posed Background Characters" and the suited body uses Quaternius's "Ultimate Animated Character Pack", both public domain and downloaded from OpenGameArt. The figures are placed at random and do not match the real people. Trump's head is the 3D thread's `head_model.glb`.
- **Counter-sniper position.** Marker H1 on page 26 of the Senate Homeland Security committee's report puts the Secret Service counter-sniper on the west end of the south barn roof.

## Open items

- Sam was asked to download "Donald Trump" by entropy9ine from Sketchfab (https://sketchfab.com/3d-models/2da060b16a7a4995913c78b059bfc341). When it arrives it replaces `Suit_Male.glb`. In `index.html`, set the `RIG` bone names and materials for the new model.
- Where on the 9-metre riser the RSBN camera stood is unknown. That uncertainty adds about 8 degrees to the camera bearing.

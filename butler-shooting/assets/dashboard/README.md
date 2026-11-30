# Dashboard inputs from the 3D head model

The "3D head model and simulation" thread made these files for the dashboard. `python model/export_dashboard.py` on the project branch regenerates them, so don't edit them by hand; ask that thread for changes.

## The coordinate frame

Every mesh and every direction below uses the same head frame.

- Units are millimetres. In three.js, scale by 0.001 if the scene uses metres.
- x points toward Trump's **left** ear, y points up, and z points out through his face.
- The origin is the midpoint between his two ear canals.
- The meshes are stored in the neutral pose: head facing straight ahead over the torso, which faces the crowd.

**Posing the head.** The simulation turns the head about the top of the second neck vertebra, at (0, −30, −15) mm. A head turn of `yaw` degrees to his right is a rotation of −yaw about the +y axis through that point. Pitch (chin up positive) is a rotation of −pitch about +x, and roll is +roll about +z. They are applied in the order yaw · pitch · roll, as in `head_rotation()` in `model/sim3d.py`. The torso, suit and arms do not turn with the head.

**Head turn relative to the rifle (`rel`).** This is the angle the dashboard should key on.

- `rel` = 0 means his face points straight at the rifle.
- `rel` = 90 means his right ear points at the rifle, which is roughly how he stood when facing the crowd.
- A negative `rel` means he has turned his face further right than the rifle line.
- The video thread's `pose_handoff.json` yaw uses the same sign as `rel`.

**The rifle.** The simulation puts the rifle at 90° to his right of the way his torso faces, and has the bullet descending 0.8° as it arrives. In the torso frame, the bullet travels along (0.9999, −0.014, 0.0), from his right toward his left. The head yaw for a given `rel` is 90 − `rel`.

The camera solve (`scene/camera_solve.json`) puts the rifle 88° to the right of the stage's facing, close to the simulated 90°. Every head result is keyed to `rel`, so the difference touches only how his shoulders sit in the shooter's view.

## Files

| File | What it is |
|---|---|
| `head_model.glb` | The model as one file with named nodes. `skin` (textured face and scalp), `ear_right`, `ear_left`, `suit` (textured), `skull`, `jaw_teeth`, `spine` (C1–C7, discs, hyoid), `brain`, `vessels` (carotid and vertebral arteries, jugular veins), `airway` (larynx, trachea, oesophagus) and `eyes`. It has about 120,000 triangles in 4.6 MB. The bones and organs are plain coloured materials. |
| `hair.glb` | The hair, thinned to a random 12% of its strands (74,000 triangles, 3.2 MB) so it loads quickly. Hair is not tissue: a bullet that touches only hair counts as a miss. |
| `hitmaps/` | The shooter's-eye outcome maps, one set per head turn from −60° to 180° at pitch 0. Details below. |
| `outcomes_by_turn.json` | The chance of each outcome for one shot aimed at the centre of his head, for every simulated pose. See the warning below. |
| `dispersion.json` | The shot-spread model, its parameters, the sampling recipe and its sources, so the dashboard can draw a live shot cloud. |
| `margin_by_turn.json` | How slim the margin was. For the real bullet path from `top_down_view.json`, held fixed in the torso frame, the gap in mm from the bullet's edge (it is 5.7 mm across) to the nearest bone and to the nearest tissue that counts as killed or seriously wounded, at every head turn from −60° to 180°. A negative gap means the bullet's edge would cut that far into the structure; −2.85 means the centreline itself enters it. The file's `fields` entry explains each column. Made by `model/margin.py`. |
| `real_path_by_moment.json` | What the real bullet's line would have done at each measured moment of the speech: ear only, grazed, deeper or missed. `frames` has one row per measured frame: seconds before the shot, head turn, the old four-outcome class, gap to the skull, gap to the old 3 mm line, gap to the skin, and the three-outcome class (ear_only, serious_wound_or_death, miss) that pages now use. `by_rel_deg3`, `gap_by_rel_deg` and `skin_by_rel_deg` give the same at every whole degree of turn, for smoothed frames. Since 2026-10-16 the skin gap is the margin to a serious wound. Negative gaps mean the bullet's edge cuts that far in. It is the trace behind the quoted shares (20% ear only, 72% serious wound or death, 8% miss). Made by `model/path_share.py`. |
| `face_map_rel10.png`, `face_map_rel10.json` | The shooter's-eye outcome codes at the shot (face 10° short of the rifle, head level), 0.5 mm per pixel, centred on the aim point, with the 19 cm circle that holds half of all shots. Pixel value = index into `codes`; `groups` maps each code to ear_only, skin_graze, serious, arm or miss. Areas and shares are in `results/face_areas.json`. Made by `model/face_areas.py`. |
| `charts/` | The data behind each figure: `head_turn_inference.json` (video estimate, wound likelihood and combined estimate, by head turn), `outcome_by_turn_curve.json`, `shot_density.json` (the heat map grid), `summary.json` and `sweep_v1.json`. |

### Hit maps

Each head turn has three images, plus an index.

- `render_relNNN.png` is the likeness as seen through the rifle sight.
- `codes_relNNN.png` is an 8-bit image. Each pixel's value is the outcome code for a bullet passing through that pixel. Look the code up in the `codes` list in `index.json`.
- `overlay_relNNN.png` is a transparent overlay that paints those codes in the article's colours: blue for ear only, green for a skin graze, orange for torso, and other colours for each vital structure.

All three images share one orthographic view along the line of fire.

- The view is 300 mm wide at 420 pixels, so each pixel is 0.71 mm.
- The image centre sits 25 mm below the centre of the skull.
- `index.json` gives each map's half-width and the aim point in the same image-plane coordinates: u is the shooter's right and v is up, both in mm.

To place a shot from the shot cloud, convert its minutes of angle to millimetres (1 MOA is 40.4 mm at 139 m). Add it to the aim point, then read the pixel at that spot.

## Outcome definitions

There are four outcomes. Sam defined the headline category on 2026-10-13.

- **Grazed, not lethal (the headline).** The bullet touches only the ear, or only the outer 3 mm of skin anywhere on the head or neck, and goes no deeper. The codes are `ear_only_right`, `ear_only_left` and `graze_skin`. The actual wound, an ear-only hit, is reported as its own subset.
- **Killed or seriously wounded.** The bullet reaches the brain, a major vessel, bone, the airway, an eye or the torso, or goes deeper than 3 mm into the soft tissue of the face, scalp or neck. The code for that last case is `deep_soft`.
- **Arm.** The bullet hits only an arm.
- **Miss.** The bullet touches no tissue. A bullet that only touches hair is coded `miss_hair` and counts as a miss.

## Which run these files hold

Every file here comes from the full head-aim run under the 3 mm graze rule, which Sam approved on 2026-10-13. The `source` field in `outcomes_by_turn.json` reads "3 mm graze rule, head aim (current)", and the hit maps were redrawn at 3 mm. The head-turn estimate uses one camera, the RSBN broadcast, as Sam decided. `charts/sweep_v1.json` is the earlier ear-only run, kept for comparison.

## The top-down view

Sam picked the top-down figure (`top_down_bullet_path.png`) as the benchmark for the dashboard. `top_down_view.json` holds everything needed to rebuild it live:

- the camera and its orientation
- which layers are opaque and which are see-through, with their colours (the skin is drawn at 30% opacity over opaque anatomy, and hair and torso are hidden)
- the lighting
- the first bullet's path as a line segment, in both the torso frame and the head frame

The path runs through the middle of the right-ear-only zone with his face 10° short of the rifle, as the camera shows at the shot. Pages quote that angle. The 8° combined estimate from the video and the wound only weights the odds at his turn. At that turn the bullet's edge passes 6.1 mm from his skull and 1.6 mm from the 3 mm depth at which a graze becomes a serious wound (`margin_by_turn.json`).

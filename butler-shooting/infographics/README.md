# Butler infographic series

Sam asked on October 13, 2026 for the project's findings to be told as a series of interactive news graphics, one idea per page, instead of one dashboard. Each piece is its own published Artifact page. The "Infographic series" thread builds them and owns this folder.

| Piece | Folder | Published page |
|---|---|---|
| 1. Keep firing until a bullet hits only his ear | `01-ear-shot/` | https://claude.ai/artifact/JGEfKhHho4XZzHSed5YfBg (v2 renders the 3D head live with three.js; needs head_model.glb.txt and hair.glb.txt published beside it) |

Each folder holds a `template.html`, a `build.py` that reads the 3D thread's exports in `assets/dashboard/` and writes `index.html`, and the published `index.html`. Rebuild with `python3 build.py` from inside the folder.

Piece 1 uses the head turned to face the rifle (rel 0), where the model gives an ear-only hit 1.045% of the time (1 in 96). The page quotes the RESULTS.md headline of 0.90% (about 1 in 110) as the true odds and explains the difference. A 3-million-shot check of the page's own maps gives graze 1.85%, ear only 1.04%, killed or seriously wounded 29.4% and miss 68.7%, matching the outcome table.

| 2. The Margin (was "The Turn"): the top-down view of his head turning through the speech under the first bullet's fixed path, with the speech timeline; gunman's view and zone panels cut (Sam, 21:50); head motion smoothed with track_smooth.py; shares ear 28%, graze 12%, deeper 47%, miss 13%; margin from assets/dashboard/margin_by_turn.json (6.1 mm to skull, 2.2 mm to a serious wound at rel 0) shown as a live readout, a label on the path and a bottom panel on the timeline | `02-speech/` | https://claude.ai/artifact/5WaijmmetS7uG2dVGBsheb |

Piece 2 notes. `prep.py` builds `data.json` and `zones/` from the video thread's `video/pose_track.csv` (shifted by the 3D thread's wound-based camera correction, +9.9 degrees, read from `results/speech_luck.json`) and the 3D thread's hit maps. The video is the RSBN broadcast (Internet Archive item youtube-vDxodBcJNgQ), cut from 119.30 s to 507.30 s of that file, so the first bullet's crack falls at 382.017 s of `speech.mp4` and `speech.webm`. The first bullet's path is held fixed in the torso frame while the head turns about the dens. Before the shot, that path would have hit only an ear 28% of the time, grazed 13%, missed 14% (mostly through hair), and gone deeper than a graze 46% (rebuilt 21:45 on the video thread's fixed track) (nearly all of it more than 3 mm into the back or side of the scalp, rarely bone).

| 3. Moving Target: fire at his head while it turns through the speech | `03-fire-while-turning/` | https://claude.ai/artifact/97TVEKUAy91vTmbmpXCyzn |

Piece 3 notes. `prep.py` copies the 3D thread's hit maps for every head turn into `maps/` and writes `data.json` (the corrected head-turn track from piece 2, the shot-spread model, and the coarse torso and arm map from piece 1). `index.html` is the page; it needs `speech.mp4`, `speech.webm` and the two `.glb.txt` models from piece 2 published beside it. Each shot is aimed at the middle of the head as posed at the video's current moment and classified with the nearest head-turn map. The reveal quotes 0.16% (speech average) from speech_luck.json and the RESULTS.md headline of 0.90% (1 in 110) for the turn at the shot.

| 4. The Bump: Butler's jump in Trump's betting odds, compared with the debate and Biden's exit | `04-the-bump/` | https://claude.ai/artifact/6mqn5mzxwPv78qwL8KAzJh |

Piece 4 notes. `prep.py` reads the gaps thread's 10-minute Polymarket series (open-questions/election-effect/data, read-only) and one-minute series around the debate, the shooting and Biden's exit, fetched 2026-10-13 into `raw/`. The minute series match the write-up's quoted prices (59.5% at the shot, 66.5% an hour later, 69.5% five hours later, a low of 58.5% at 6:26 p.m.). Butler's +10-point rise at exactly five hours (59.5% to 69.5%; it peaked at +11 a few hours later) is the largest in the series; the debate's +9 is next. On July 18 his chance fell to 60.5% that evening and was 62.5% during the acceptance speech (UTC 02:30-03:30 on July 19), so about 1 to 3 points of the gain remained, and the page says "most of the gain was gone" (2026-10-15 number check).

All head pages (Sam, 19:19): the torso is no longer drawn. Every model part is clipped 140 mm below the ear canals, at the bottom of the neck skin; torso hits still count as killing or seriously wounding him, and the captions say so.

2026-10-14 rebuild (solved camera, 139 m range). `sh rebuild_123.sh [STAGE_DIR]` rebuilds pieces 1-3 in order (02 prep writes `02-speech/track_raw.json`, the unsmoothed track that piece 3 smooths; piece 2's data.json holds the smoothed one). Every quoted figure is now read from the 3D thread's files at build or page time, so a change in RESULTS.md's sources needs only a rerun and republish: piece 1 poses the head at `top_down_view.json` pose.rel_deg (now 10 degrees short of the rifle) and quotes `results/summary.json` "headline" (1 in 135 ear only, 1 in 64 graze, 28.5% / 69.9%) and its 90% turn range; piece 2 quotes `margin_by_turn.json` real_pose (6.1 mm skull, 1.6 mm serious wound) and the range from `dispersion.json`; piece 3 quotes speech_luck.json's quoted section (1 in 990, 1 in 105, 4%) and summary.json for the still head (1 in 135; half of readers need about 690 moving, 92 still). Shares on the new track for piece 2: ear 20%, graze 17%, deeper 54%, miss 10%.

| 5. The Chart Minute: scroll-driven page showing the broadcast, an overhead drawing of his head against the lines to Crooks and to the chart screen, and a timeline that zooms from the whole speech to the last 3 seconds (built by the "The final head turn" thread under open-questions/final-turn/) | `open-questions/final-turn/` | https://claude.ai/artifact/4WAhWVqreAhn28htr9EcpB |

Shooter's-eye views (Sam, 2026-10-14): every view through the gunman's eyes sits inside a red-dot sight, the kind Crooks used. A black tube housing surrounds a round lens, with a glowing red dot and a faint red ring at the aim point, which is the centre of the view. Shots that land outside the lens show as grey dots at its rim. The drawing code is the `drawScope` function in pieces 1 and 3. Piece 3's sight follows the middle of his head as he turns, a shift of a centimetre or two.

Sound (Sam, 2026-10-14): every page with video plays it with sound by default. Browsers block sound until the reader taps or clicks, so each such page opens with one red "This page plays sound" bar. The bar stays at the top while the reader scrolls. Pressing "Turn on sound", or the first tap or key press anywhere on the page, turns the sound on and hides the bar. A "Mute sound" button then sits beside the speed buttons. Pieces 2 and 3 carry the bar; pieces 1 and 4 have no video.

2026-10-15 (Sam, by comment on the plan doc): Moving Target no longer has the whole-speech timeline. The Margin keeps that chart for the series, because it will be the first page.

2026-10-15, joined to the spine (assembly/CONTRACT.md). All four pages:
- load `../../section.js` and register as scroll sections;
- link `../../tokens.css`, with a copy of the tokens inline for when the page is opened alone;
- keep every line of text in one `CONTENT` block.
Inside the spine:
- each page switches to the paper ground;
- pieces 2 and 3 hide their own sound bar and play video only while on screen.
On the first screen:
- a still of the 3D view (`view_still.jpg` or `sight_still.jpg`) and a video poster (`poster.jpg`) show while the head loads;
- shaders compile before the head appears.
The anatomy and zones are muted. The Bump's Trump line is ink, not red. Each page folder now holds every file its page loads, including the head and the video. Re-render a still after any pose or camera change. Spine screenshots: `spine-check/`.

Copy pass, 2026-10-15: every page now carries the copy deck's edited lines (Copy deck and edit thread). The network is named only in the video credit of The Margin and Moving Target; elsewhere it is "the camera". The Margin's title quotes `quoted.real_path_over_speech` from results/speech_luck.json (20% ear only, 58% deeper); its timeline strip is coloured from the 3D thread's trace, assets/dashboard/real_path_by_moment.json (prep.py: nearest measured frame within 0.15 s, else the trace's by_rel_deg at the smoothed turn), so strip and title agree; the readout and mm graph still use the page's own maps.

## Pending copy cuts (deck sweep for Sam's 16:13 cut rule, 2026-10-16), each rides on that page's next republish
- The Margin, optional at its next republish: prep.py could read real_path_by_moment.json's new three-outcome columns (outcome3, skin_mm; by_rel_deg3, skin_by_rel_deg) instead of its own grazed->kill mapping; same 20/72/8. skin_mm would allow a live mm-to-skin readout again if Sam wants one. Name it in the report.
- The Margin: dek -> "Seen from above, the bullet's path, in blue, stays fixed as Trump's head turns through the speech. When it arrived, our model puts its edge {skull} from his skull and {lethal} from a serious wound, assuming he held his head level."; "How this works" -> "Methodology", folded shut.
- Moving Target: top block goes with the pinned-sight change (as Only the Ear v17); deck keeps "For a bullet to hit only his ear, his head had to be turned so the ear stood clear of his skull, which happened only in brief stretches, and the bullet had to land on that small target." Methodology folded.
- The Bump: dek cut whole; market paragraph opens "On Polymarket, the largest betting market on the 2024 election, a contract that paid a dollar if Trump won sold for what traders thought that outcome was worth, so a price of 59.5 cents meant a 59.5 percent chance. Because the price moves within minutes of news, it isolates one event better than any poll."; compare paragraph drops "The chart starts all three at the same moment and shows how far Trump's chance moved."; "About the data" -> "Methodology", folded shut.
- sources-for-panel.md: method text sits after a "Methodology:" marker (Assembly folds it).
- Sticky-sight patch for Moving Target: `python3 tools/sticky.py 03-fire-while-turning/index.html target`, title "Can you hit him in the ear while he turns?" (deck).

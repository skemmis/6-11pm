# Head angle from the video

Files named here sit in /mnt/project-files/butler-shooting/video/ unless a path says otherwise.

## The answer

When the first bullet reached Trump, his face pointed about 10 degrees short of the rifle: he had not quite turned to face it. The 90 percent range runs from 10 degrees past the rifle to 30 degrees short (rel +9.6, sd 12.2). The wound alone puts his face about 7 degrees short, so the video and the wound agree.

His chin was raised about 8 degrees (90 percent range 0 to 16, if his head was not tilted more than 10 degrees toward a shoulder).

Over the six minutes before the shot, his face was turned at the shot-1 angle or better for an ear-only graze in only 1 frame in 1,600.

`pose_handoff.json` and `pose_at_shot1.json` hold these numbers for the 3D model. `pose_track.csv` holds the angle for the whole speech.

## Sources

Five broadcasts carry the shooting with usable sound. YouTube, Rumble and C-SPAN block downloads from this machine, so every copy came from the Internet Archive.

| Recording | What it shows | Frame treated as shot 1 |
|---|---|---|
| RSBN live broadcast (YouTube vDxodBcJNgQ), called **the camera** below | A close shot from a riser 32 m in front of the stage, 30 fps, 1920x1080 | 15039 |
| ABC News | The pool camera on the same riser, 1280x720 | 252 |
| C-SPAN | The same pool camera, 528x480 | 16586 |
| RSBN wide shot | The stage from behind the crowd, 60 fps | 396 |
| Wall Street Journal | Pool footage whose sound does not match its picture; not used | |

Every usable recording carries the podium microphone. Each shot makes two sounds on it: the crack of the bullet passing the microphone, a few inches from his head, and the muzzle report 0.221 seconds later. I found the first crack in each file (`scripts/onsets.py`) and cut 22-second clips with it at exactly 12.000 seconds, so frame 360 of each clip is the moment the bullet passed his head, to within half a frame. I matched the camera's and ABC's frame numbers to the clips pixel for pixel; I did not check C-SPAN's and the wide shot's.

Only the camera is used for the angle. The pool camera's picture is smaller, the microphone hid his face near the shot, and one of its readings pointed his face backward (Sam's decision, 2026-10-13). The wide shot shows him a few pixels tall.

## Measuring the turn

6DRepNet360 (Hempel and others, 2024), a head-pose network trained on heads seen from every side, reads how far his face turned from the camera. Four other methods failed in profile: MediaPipe locked onto crowd faces, 6DRepNet and the FAN landmark network gave unstable answers once the cap and microphone hid their landmarks, and fitting the bust to hand-marked points or to his outline could not settle the angle.

For each frame I crop his head around his red cap, run the network on three to nine slightly shifted crops, and take the median. When the crops disagree by more than 12 degrees, the network is guessing, and I drop the frame. Renders of the bust at known turns confirm the network reads the direction of turn correctly (`signcheck_renders.png`).

At the arrival frame the camera saw his face turned 80.1 degrees, from a smoothed fit through the neighbouring frames (`scripts/smooth_track.py`).

## From the camera to the rifle

The Opening scene thread built a model of the grounds from the state's 2019 lidar, aerial photos and the House Task Force's drone photo, then solved where the camera stood (`scene/camera_solve.json`). Seen from his head, the camera sat at a compass bearing of 289 degrees, give or take 9 (mostly from where on the 9 m riser it stood), and the rifle at 18.8 degrees, give or take 2.5, 139 m away. A Monte Carlo of 200,000 draws joins those bearings with the network's error (`scripts/combine.py`).

The camera's bearing is the largest error. It shifts every frame by the same amount, so it moves the shot-1 angle and the whole-speech track together.

Before the solve I had assumed bearings of 294 and 3, which put his face 11 degrees past the rifle. Every angle moved by 20.7 degrees when the solve arrived.

## Chin-up

The network cannot read nod or tilt once his face turns 45 degrees or more from the camera: on bust renders of known pose its readings stopped following the truth (`scripts/nodcheck.py`). Three other measures bound the nod at shot 1.

1. **Nose-to-ear line.** In profile, a nod tips the line from nose tip to ear. In frame 15039 his ear sits level with his nose tip or slightly below it. The head model, seen through the solved camera with a level head, has its ear 5 degrees above the nose. Matching the frame takes a chin-up of 6 to 11 degrees, depending on where one puts the centre of the blurred ear (`scripts/pitchfit.py`; `chin_up_overlay_15039.png` shows the model at four nods).
2. **The catch.** A tilt toward a shoulder also moves the ear up or down, and nothing in the footage separates the two. A 10-degree tilt changes the estimate by about 7 degrees. The cap shades his forehead and the microphone covers his chin, so the profile line cannot settle it.
3. **Support.** The US-flag patch on his cap shows his nod at the shot matched his usual nod whenever he faced that way, within about 3 degrees (`scripts/flagpatch.py`, `scripts/flag_run.py`). The chart screen he had turned toward stood about 26 m away with its centre about 3 m above his eyes, about 7 degrees up.

Best estimate: chin up 8 degrees, sd 5.

## The whole speech

`pose_track.csv` gives his face-to-rifle angle at five frames per second for the 6.3 minutes before the shot (`scripts/long_pose.py`, `scripts/long_clean.py`). Columns: seconds from the shot, angle (rel), its sd (12.2, mostly the shared camera-bearing error), a blank pitch column, and the source.

- **Coverage.** 1,602 of 2,010 frames give a reading. Cutaways take 9 percent, unsure readings 7 percent, faces away from the podium sign 2 percent, and spectators 2 percent (dropped when no red cap sits over the face).
- **Accuracy.** I judged 48 random frames by eye before seeing the readings. On the 46 that showed him, the network agreed to a median of 9 degrees, 90 percent within 21.
- **Back-of-head frames.** When he looked back toward the chart, the network read the back of his head as a face turned the other way. If it reads a turn beyond -45 degrees while his cap extends to the right of the face, the frame is turned 180 degrees (14 frames, all checked by eye). A mirror-image rule was dropped: a red sign behind him fooled it on 17 frames, 3:31 to 3:19 before the shot (`flipcheck_3min25.png`).
- **Last 12 seconds.** He turned repeatedly between the crowd and the chart. Each turn blurs 0.3 to 0.8 seconds, which the network cannot read (`last12s_frames.png`). `scripts/clip_clean.py` re-measures these seconds at 30 fps.

With the 3D model's 3 mm outcome table and a level head:

- His face sat inside the right-ear-only zone (-15 to +35 degrees) 20 percent of the time.
- The median angle was 66 degrees (quartiles 40 and 86).
- The ear-only chance at the shot-1 angle, 0.50 percent, is nearly the best any angle gives. It was 8 times the speech average of 0.06 percent, and only 1 frame in 1,600 beat it.
- Any graze averaged 0.95 percent over the speech, against 1.67 percent at the shot.

These use the 3D model's outcome table as updated on 2026-10-14 for the new rifle bearing.

## Dashboard

The dashboard is at https://claude.ai/artifact/NaNgJruoszXD4zpSHHrZka; its source is in `../dashboard/`. `scripts/dash_prep.py` builds its data from this folder and from the 3D model's exports in `../assets/dashboard/`.

## Files

- `pose_handoff.json`: the shot-1 pose for the 3D model, with definitions, head-frame vectors to the rifle and camera, and bearings.
- `pose_at_shot1.json`: the shot-1 angle with 2,000 samples.
- `pose_track.csv`: the whole-speech angle.
- `head_pose_shot1.json`, `head_pose_series.csv`: the Monte Carlo summary and per-frame readings around the shot.
- `side_by_side_shot1.mp4`, `side_by_side_stills.png`: the footage beside the bust at quarter speed. These were made before the camera solve and show the old angle.
- `frames/`: the shot-1 frames from each recording.
- `scripts/`: the code named above.

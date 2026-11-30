# The see-through skull on the fist-raised photo

Outputs (in /mnt/project-files/design/snowfall-open/):
- fist-skull.png: 1952 x 1098, the photo upscaled 2x with the skull and the bullet path.
- fist-skull-976.png: the same at the photo's own 976 x 549.
- fist-skull-layer-bone.png, fist-skull-layer-path.png: transparent 1952 x 1098 layers (skull at 50%, path).

How it was made:
- solve.py: seven landmarks on the photo (both eyes, nose tip, right ear top and lobe, mouth corners) matched to the bust (head_model.glb) with OpenCV solvePnP; about 3 px error. The lens is long, so the focal length (4000 px at 976 wide) barely matters. pose.json holds the result; r1_ov.png is the fit check.
- photo.html + render.js: the bust's skull and jaw (jaw opened 10 deg to match his open mouth; no spine, eyes, brain) rendered in the photo's camera; the path is drawn in the head frame at rel 10, level head (the opening's EARPT and dirShot), so it shows where the bullet went relative to his head, not the world.
- comp.py: skull over the photo at 50%; the path at full strength until it enters his ear, then faint for 70 mm behind it.

Larger photo: scale the landmark pixels in solve.py (or re-mark them), set W,H, re-run solve.py, render.js with the new pose, then comp.py.
Run render.js with page/ served on port 8765 (photo.html beside head_model.glb.txt).

Refit 2026-10-16 00:50 (Sam: "the skull isn't quite lined up"; the path is dropped). solve2.py re-marks the landmarks at 9x zoom and adds both outer eye corners and the upper lip; the result is pose2.json. The jaw is now opened 18 deg so the lower teeth land on his visible lower teeth (jobsfit18.json). The output is fist-skull-nopath*.png.

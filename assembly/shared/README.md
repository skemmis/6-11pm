# Shared files

One copy of each file that more than one section loads, so the reader downloads it once. Sections load them from `../../shared/` inside the spine. They are not switched over yet: the page owners switch after Sam's review round on the joined page (coordinator, October 15).

| File | What it is | Copied from | Used by |
|---|---|---|---|
| `head_model.glb.txt` | The fitted shortlan bust head with skull, brain and vessels (6.3 MB) | infographics/01-ear-shot (identical in 02 and 03) | Only the Ear, The Margin, Moving Target |
| `hair.glb.txt` | Its hair (4.4 MB) | infographics/01-ear-shot (identical in 02, 03 and the opening) | the same three, and the opening |
| `speech.mp4`, `speech.webm` | The broadcast of the whole speech (12.7 and 12.6 MB) | infographics/03-fire-while-turning (same video and audio streams as 02-speech's copy; only the file metadata differs) | The Margin, Moving Target |
| `head_model_light.glb.txt` | The same head, with its two textures saved as JPEG instead of PNG (4.0 MB) | butler-shooting/scene/page/head_model.glb.txt | the opening |

The two head files have identical geometry in all eleven parts; only the textures differ, so no quoted number depends on which one a page loads (3D thread, October 15). The full PNG file serves the three head pages, where the camera comes close to the face; the light file serves the opening.

The 3D thread owns the head and hair, and the infographics thread owns the speech video. When either changes, its owner tells the spine thread, which refreshes this folder.

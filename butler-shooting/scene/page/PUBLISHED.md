# The opening's published files

This folder holds every file the opening page publishes (https://claude.ai/artifact/1B7vZ6Sq6uXeL6fVtG1ZHU), kept in step with it, so the spine can copy from here.
Publish set: index.html, grounds.js, poster.jpg, opening.mp4, opening.webm, trump.glb.txt, cap.glb.txt, head_model.glb.txt, hair.glb.txt, scene.glb.txt, crowd.glb.txt, crowd_lo.glb.txt, rows.json, chart.jpg, ground.jpg.
The .glb files beside them are older working copies and are not published. fit.js, fitov.py, realtrace.py, seg.py and explore.html are tools.
Version 28, October 15, 2026: joined the spine (section.js, tokens.css, CONTENT block, spine hooks). Download before the model plays is about 25 MB (was 45).
Version 33, October 16, 2026: Sam's pick, his head, hair and hands in the model's warm grey (TRUMP.look in grounds.js) and the cap toned down (half saturation, x0.85). Only grounds.js changed.
Versions 34-35, October 16, 2026: no text at the top; captions clamp(24px, 3vw, 42px), 30ch, clear of the scrub bar (v34); the broadcast starts on "that's a little bit old, that chart" (START -7.39), the hit itself starts the white-out cut to the model with no hold, caption -1.2 for 6:11, new poster (v35).
Version 36, October 16, 2026: copy deck cuts: caption 4.6 now 'The same instant, in our model.'; 18.6 is a blank caption (nothing shows from 18.6 to 27.6); 22.4 removed.
Version 37, October 16, 2026: caption 27.6 now begins 'The bullet's edge passed'.
Version 38, October 16, 2026: caption 27.6 now begins 'The first bullet's edge passed' (copy deck).
Version 39, October 16, 2026: caption 27.6 margin now 'less than 1 millimetre from his scalp' (RESULTS.md margin_at_his_turn_mm 0.7).
Version 40, October 17, 2026: opening.webm/mp4 re-cut from video/speech-1080p.webm (486.333 s + 18 s, frame-matched; webm 5.6 MB, mp4 7.4 MB) and a new poster.jpg. index.html and grounds.js unchanged.

## v41 (id 1792266570-cc31, 2026-10-17)
Declutter per scene/design/PLAN.md, on Sam's go for the demo. index.html only. Captions lose their box and sit in a narrow left column over a darker bottom gradient; map labels and red marker dots gone; the red path draws over the wide view of the grounds (story 22 to 25 s, about clock 12.8 s) instead of at the ear; scrub bar hidden until the pointer moves or the screen is tapped; the sources note becomes a quiet end screen after the last frame (standalone only), and its first sentence now names the video source because the on-screen credit has been hidden since v34. Captions unchanged. Dateline stays hidden (Sam, 2026-10-16).

## v42 (id 1792272102-0362, 2026-10-17)
Sam: captions too small and gone too fast. index.html only. Captions 28 px on phones up to 54 px (was 24 to 42), weight 500, 28ch column, taller bottom gradient on phones. After the cut the reader's clock runs slower than the scene clock (SLOW_N/SLOW_S monotone cubic), so each caption holds about 3.8 to 7 s; the opening now ends at 53.6 s instead of 39.4 s. Wording unchanged.

## v43 (id 1792272318-22da, 2026-10-17)
Sam's copy pass (via the deck): captions -7.0, 11.6 and 27.6 reworded; 4.6, 8.0 and 15.0 cut (kept as blank keys so the previous line still ends on time); 33.4 held at the live wording pending Sam; range label "139 meters" (labels hidden since v41). Retimed: uncaptioned stretches back to scene speed; ends at 46.6 s (v42: 53.6). index.html only.

## v44 (id 1792272709-071f, 2026-10-17)
Sam: keep the original length, just hold captions longer. Slow clock removed; ends at 39.4 s again. Caption keys moved: 8.0 and 15.0 blanks dropped (shooter line holds 11.6 to 18.6), bullet-edge line 23.6 to 30.0, crowd line 30.0, last line 33.2 with Sam's wording. index.html only.

## v45 (id 1793311057-ceea, 2026-10-29)
Sam: the zooms took too long. Flyover after the cut runs about twice as fast (FLY_NEW), ends at 33.0 s (was 39.4); total 40.4 s with the 7.4 s lead. Captions re-keyed: shooter 8.0, bullet edge 15.0, crowd 21.0, last line 27.0 (each 6 s or more); wording unchanged. index.html only.

## v46 (id 1793311266-313a, 2026-10-29)
Sam: the last head turn was too slow. Turn now about 1.2 s (tk ss 47.2-48.7 story; FLY tail 49.4->22.6, 50.2->23.4); the second bullet pass and the hit dot move to story 54.4-56.1 (clock about 27.8-29.4) so they land under the last caption. End 33.0 s unchanged; captions unchanged. index.html only.

## v47 (id 1793485650-5ef7, 2026-10-31)
Sam: end on the live broadcast. After the last caption the model camera flies back to the press riser (33.0 to 35.4 s), the head turns back to the chart, the skull and path fade, and a white-out at 35.8 s cuts to the broadcast from the hit: 8.6 s of the ear grab, the duck and the agents. Ends at 44.4 s (was 33.0); 51.8 s in all with the 7.4 s lead. Clip recut from speech-1080p.webm at 486.3 s for 23.7 s (frame-checked against v40, impact still at 15.016 s). Changed: index.html, opening.webm, opening.mp4 (the mount stamps the mp4 with C2PA, so its hash will differ from the artifact).

## v48 (id 1793989553-45fb), 2026-11-06
- Music under the model: music.mp3, "Rewound" by Chris Zabriskie (CC BY 3.0), track 12.0 to 41.6 s, -20 LUFS, fades baked in. Plays on the model clock from SWAP (4.6) to RET1; silent when sound is off; unlocked inside the sound tap for iPhones.
- Flight back 1.2 s (RET0 33.0, RET1 34.2); skin, cap and hair snap back in 0.25 s (no half-faded face); white-out 0.1 s up, 0.25 s down.
- Live clip AFTER 2.8 s (was 8.6): fade to black from 2.2 s, once he is down. END_T 37.0 (44.4 s with the 7.4 s lead).
- Credit added to the end note. Files changed: index.html, music.mp3 (new).

## v49 (id 1793989998-2a75), 2026-11-06
- Sam's copy pass: the 21.0 caption now reads "For most of the speech he faced the crowd. The same bullet would have blown through his skull in a forward-facing position." and the 27.0 caption is cut, so 21.0 holds to 33.0. File changed: index.html. End time unchanged (37.0; 44.4 s with lead).

## v50 (id 1794167032-3a12), 2026-11-08
- Music swapped (Sam: "Rewound" sounded medieval): "Interloper" by Kevin MacLeod (incompetech.com), CC BY 4.0, track 1.5 to 31.1 s, -20 LUFS, fades baked in. Same placement and sound switch. Files changed: index.html (credit), music.mp3.

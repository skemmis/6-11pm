# The loop explainer: three concepts

Sam asked on October 16, 2026 for a New York Times-style graphic that makes the loop clear: Trump relives July 13 until a bullet hits only his ear. These are stills of three ways to show it, each in two scroll beats, at laptop (1440 by 900) and phone (390 by 844) size. `concepts-sheet.jpg` shows all twelve. Nothing is built yet; the copy is a draft.

Every concept uses two quoted numbers from `butler-shooting/results/RESULTS.md`: a shot at a random moment of the speech hits only his ear about 1 time in 990, and it takes about 690 tries for an even chance of one such hit.

## A. The ring (recommended)

The day is drawn as a ring. It starts at the 6:00 clock at the top and runs clockwise to the shot at 6:11 p.m. at the bottom. Misses, deaths and scalp grazes carry on around the ring and back to 6:00. One red hairline, the ear-only shot, leaves the ring and runs off the screen to July 14. On the second beat the ring tilts and 690 faint laps stack into a column, with the red line leaving the top lap. The section would end on the camera's frame of the fist raise.

Files: `A1-laptop.png`, `A1-phone.png`, `A2-laptop.png`, `A2-phone.png`.

## B. The wall of days

The first screen is the camera's frame of Trump turned toward the chart, in grey, stamped "Day 1". As the reader scrolls, the frame shrinks and multiplies until 690 identical grey frames fill the screen. One frame, somewhere in the wall, is in colour with a red edge.

Files: `B1-*.png`, `B2-*.png`.

## C. The diary

A typed log of the same day, one line per day: the day number, "6:00, Butler, 6:11 p.m." and the result with a return arrow. Lines shrink and fade as the days run on, until "Day 690 ... His ear" in red. The results shown on the lines before day 690 are made up for the mock; a built version would need the 3D thread to supply the split between misses and deaths at a random moment.

Files: `C1-*.png`, `C2-*.png`.

`mock/mock.html` draws all three (`?c=A&b=1` and so on).

## D. Two timelines (Sam, October 16: "for us, time progresses linearly, but Trump is trapped in looping periods in which he becomes more and more capable")

Our time is a thin grey line along the bottom. Trump's line runs beside it until July 13, 2024, where it winds into a coil and climbs. It leaves the coil higher and thicker than it went in. On the first beat, the Butler coil fills the screen, and the caption says that he lived the day about 690 times (RESULTS.md). On the second beat, the view widens to show earlier coils, each one leaving him higher. Those coils are marked with question marks until Sam names the periods. The number of laps drawn is symbolic: the coil does not show all 690.

Files: `D1-laptop.png`, `D1-phone.png`, `D2-laptop.png`, `D2-phone.png`, `concept-D-sheet.jpg`; drawn by `mock/mock-d.html?b=1` and `?b=2`.

## E. Vertical loops with power-up panels (Sam, October 16: "growing in power with each one ... a little anime illustration of him ... going super saiyan, in the same black and white style"; "the loops should go directly vertical", with "a parallel line under his timeline that is 'the rest of us'")

"The rest of us" is the grey line along the bottom. Trump's line runs parallel just above it. At each loop his line rises straight up in a coil, then carries on level at the new height, thicker than before. A black-and-white manga panel sits beside each coil and shows the power-up: a faint aura after the first loop, flames and spiky hair after the second, and full Super Saiyan at Butler (fist raised, hair, aura, lightning).

The panels are real photographs run through `tools/powerup.py`: rembg's person mask, an ink-line and screentone filter, then a flame aura, spiky hair and speed lines that grow with the level. Sources: Gage Skidmore's Phoenix 2016 photograph and his Turning Point 2020 photograph (both CC BY-SA, Flickr), and the camera's frame of the fist raise. Output in `panels/power-1.jpg` to `power-3.jpg`. The two earlier loops are marked "?" until Sam names them.

Files: `E1-laptop.png`, `E1-phone.png`, `E2-laptop.png`, `E2-phone.png`, `concept-E-sheet.jpg`; drawn by `mock/mock-e.html?b=1` and `?b=2`.

Update, October 16, 17:45: Sam asked for the panels to be generated with Gemini. `panels/power-1.jpg` to `power-3.jpg` are now images from Google's gemini-3-pro-image model, made by `tools/gemini_panel.py` from the same reference photographs; the panel for the third loop also used the second panel as a style reference. `power-3-alt.jpg` is a second take on the third. The earlier photo-filter versions are `panels/filter-*.jpg`. The API key is read from the environment and is not stored anywhere in this folder.

Update, October 16, 17:55: Sam found the Super Saiyan hair too silly and asked for alternatives, and asked that the outcome be clear: he made himself President of the United States, the most powerful person in the world. `butler-alternatives.jpg` shows four Gemini takes on the Butler panel with his own hair: a windswept, glowing take (`power-3-a-windswept`), white glowing eyes before a column of light (`power-3-b-glowing-eyes`, now used as `power-3.jpg`), a wave of energy (`power-3-c-wave`) and a shockwave from the fist (`power-3-d-shockwave`). The original is `power-3-saiyan.jpg`. His line now ends in a dot labelled "President of the United States", and a third beat (`E3-*.png`) shows that end with a fourth panel, the 2025 oath of office (`power-4.jpg`, from the public-domain inaugural photograph; `power-4-desk.jpg` is an Oval Office alternative). `loop-explainer-review.jpg` puts the alternatives and the three beats on one sheet.

## The built section (October 16, 18:30)

Sam picked panel B for Butler (18:01). `index.html` is the scroll section, following assembly/CONTRACT.md: it loads `../../section.js` and `../../tokens.css`, keeps all words in a `CONTENT` block, and registers `kind: 'scroll'`. The reader scrolls through six beats: two straight lines; the 2016 coil and panel; the 2020 coil and panel; the Butler coil, with a day counter running to 690 and the glowing-eyes panel; a pull-back that shows the whole staircase ending at "President of the United States"; and the oath panel as the calm last frame. The earlier loops are labelled 2016 and 2020 by default until Sam says otherwise. Images: `loop-1.webp` to `loop-4.webp` (about 700 KB in all). Credits for the sources panel are in `sources-for-panel.md`. The page is not in the joined page; its place in the outline is the plan thread's and Sam's call.

## Second build (October 16, evening)

Sam found the text unreadable: the published page could not load `../../tokens.css` on its own, so captions fell back to black. The tokens are now inlined (the link stays for the joined page), and `Spine.register` runs only when the spine is present. The Butler loop now leads straight into the presidency: the line runs on to a dot labelled "President of the United States" with the oath panel beside it, and the separate pull-back and closing screen are cut. On Sam's ask, the Butler panel is now a glowing-eyes version of the bloody-ear moment (Gemini level 35, from the camera's frame and the glowing-eyes panel): `panels/power-3-e-bloody-ear.jpg`, used as `loop-3.webp`; `panels/power-3-f-bloody-ear-alt.jpg` is a more frontal take.
Update, 20:15: Sam asked for a clearly bloody ear and no agents' arms. The prompt (level 35) now draws him alone; `panels/power-3-g-bloody-ear-alone.jpg` is the one used as `loop-3.webp`, `power-3-h-bloody-ear-alone-alt.jpg` the other take (`bloody-ear-c-d.jpg`).

Update, October 29: Sam asked for "For most of us" in the first caption and for time to move visibly along the grey line. A light pulse with a fading trail now runs left to right along "the rest of us" line, crossing the screen every 7 seconds on a laptop and 5 on a phone, through the whole section. It is a requestAnimationFrame loop, started on enter() in the spine and at load when standalone, and stopped on leave(). With reduced motion it rests mid-line. The label on the line still reads "The rest of us".

Update, October 29, 22:00: Sam asked that our light track Trump: it stands still while he loops and moves only as he moves forward. The timed pulse is gone. The light now sits on the grey line directly under the tip of his line, driven by scroll (no animation loop), and the grey line brightens behind it. His first run now enters from just off the left edge, so the light is on screen from the first scroll.

Update, November 6: Sam's copy from All the copy (rev 211): caption 3 "He lost in 2020. Just another loop."; caption 4 "July 13, 2024. Trump is shot in the ear. Random chance, or the result of loop-based practice?" The 690 now appears only on the day counter; the credit line still explains it.

Update, November 8: Sam asked for the panels to look less crisp and less AI-made, like the teaser montage. `tools/rough.py` softens them, lifts the blacks, warms the tone, and adds chroma shift, two tear bands, scan lines, a vignette, grain and JPEG crunch. The clean originals are in `clean/` (to undo: copy clean/loop-N.webp back). In the page, the panel border is a dim warm grey, a soft bright band rolls down each panel and the frame flickers now and then (CSS, off under reduced motion).

Update, November 8, 19:40: the baked-in tear bands cut through the oath panel oddly, so `rough.py` no longer bakes tears. The page now plays the tape: the picture jitters, two strips tear sideways for a frame or two on different clocks, and a band of tracking noise wanders up the panel, all CSS (three decorative children per panel), off under reduced motion.

# Was Trump's last turn toward the chart unusual?

Written by the "Final turn" thread on October 14, 2026, in answer to Sam's question of the same day. Sam noticed on the "Moving Target" page that Trump rarely turned his face toward the gunman during the speech, then faced him for almost the whole run-up to the shot, and that his last turn toward the screen seemed to go further than his earlier looks that way.

## The answer

Sam is right on both counts, and the track supports it. The cause is the chart itself.

1. **The last 51 seconds were unlike the rest of the speech.** For the first five and a half minutes, Trump's face pointed within 35 degrees of the rifle only 10% of the time, and he never turned closer to it than about 10 degrees. In the last 51 seconds his face pointed within 35 degrees of the rifle 96% of the time. Those 51 seconds are 13% of the speech, but they hold 71% of the speech's whole chance of an ear-only hit: a head-aimed shot fired at a random moment in them had an average ear-only chance of 0.50%, against 0.031% in the earlier minutes, about 16 times as much. These are the 3D thread's figures (results/RESULTS.md, "The chart minute"), which apply its 1 degree wound correction to my first count.

2. **The reason is the chart.** The broadcast audio shows what changed. About 65 seconds before the shot, Trump went off his teleprompter and asked his staff, "Do you guys have access to that chart that I love so much?" The chart of border crossings appeared on the big screen about 51 seconds before the shot ("Oh, there it is. Wow. You guys are doing it"). He spent the rest of the speech pointing at it and talking about it. The Opening scene thread's camera solve (`scene/camera_solve.json`, under "screens") puts that screen behind the right-hand bleacher, 26.5 metres from his head at a compass bearing of 44.0 degrees. Thomas Crooks lay at 18.8 degrees, so the screen sat about 25 degrees past the gunman's line, in the same direction. Every time Trump looked from the crowd to the chart, his face swept toward and across the rifle.

3. **His last turn did go further than his earlier looks.** Between 9 and 3 seconds before the shot, as he said "that chart's a couple of months old", the track reads his face 15 to 34 degrees past the rifle. These are the only readings in the whole speech with his face past the rifle, and they point almost exactly at the screen (about 25 degrees past). During the earlier 40 seconds of the chart he faced the crowd while pointing back at the screen, and his face never went past the rifle. In the last nine seconds he turned to read the chart itself.

4. **The bullet came as he swung back.** At "take a look at what happened", about two seconds before the shot, he turned back toward the crowd (about 28 degrees short of the rifle). He was turning toward the chart again when the bullet arrived, with his face about 10 degrees short of the rifle. That is close to the best angle for an ear-only hit: the 3D thread's model gives about 0.84% at that angle, against a peak of 0.99% with his face square to the rifle. The deeper turn, straight at the screen, would actually have made an ear-only hit less likely (about 0.3%), because it put the rifle 25 degrees to the left of his nose.

So the satirical reading ("exactly what you would do if you wanted to be shot in the ear") has a real pattern behind it, but a plain cause: he asked, off script, for a chart that happened to stand just beyond the gunman.

## How sure this is

- **The shared camera error does not matter here.** The track's main uncertainty is where the camera stood. That shifts every reading by the same amount, about 9 degrees either way, so it cannot make the last minute differ from the rest or one turn look deeper than another. It would move the angle at the shot, which the wound puts independently at about 7 degrees short of the rifle, so the two agree.
- **Single readings are rough.** The video thread found the track within about 9 degrees of hand estimates on a median frame. The difference between the chart minute and the rest of the speech (a median angle of 16 degrees against 70) is far larger than that.
- **The deepest readings are the least tested.** All 14 readings past the rifle are views of the back of his head, which the video thread corrected for the network's front-back confusion. To check them, I pulled full-resolution frames from the Internet Archive copy of the broadcast and compared them with the project's 3D head turned to the same angles (`figures/broadcast_vs_model.png`, `figures/chart_minute_head_crops.png`). By eye, the frames from 9 to 3 seconds before the shot show more of the back of his head and no nose or lips, while the earlier chart frames show his nose and mouth in profile. The deeper turn is real. By eye, the frame of the shot looks a little more turned than the track's 10 degrees short, nearer to square with the rifle, which fits the wound.
- **The screen's position is the weakest input.** The Opening scene thread placed it from a dark trailer in the House Task Force's drone photograph and from a wide shot in the broadcast, which shows the screen at the moment of the first shot. It puts the screen's centre 25.2 degrees past the rifle and rates the position good to about 3 metres, or about 6 degrees as seen from the podium. The 7.5-metre-wide panel spans about 17 degrees. The match with the deepest readings is a good sign but not proof.
- **About a fifth of the chart minute is unread.** The network could not read blurred frames during fast turns. Those frames fall between readings on either side of the rifle, so they would not change the picture.
- **The transcript is a machine transcript** (`transcript_last90s.txt`), made with the faster-whisper speech-recognition model on the broadcast audio. I checked its timing against the frames: he starts pointing to his right about 48 seconds before the shot.

## Where the numbers live

The 3D thread checked this folder's figures on October 14, 2026, and added them to `results/RESULTS.md` under "The chart minute" and to the quoted section of `results/speech_luck.json`. Pages and write-ups should quote those files. My first count, before the wound correction, gave 11%, 97% and 70%; the 3D thread's recount gives 10%, 96% and 71%. RESULTS.md's separate figure that his face was in the ear-only zone for about 20% of the speech counts the whole speech; the 10% counts only the minutes before the chart.

## Files

- `chart.py` draws `figures/final_turn.png`, the two-panel chart of his face angle over the speech and over the last minute.
- `broadcast_vs_model.py` draws `figures/broadcast_vs_model.png`, six broadcast frames above the 3D head turned to the angles the track reads. The broadcast itself is not stored here; the script expects frames pulled from the Internet Archive item youtube-vDxodBcJNgQ.
- `figures/chart_minute_head_crops.png` shows his head at 14 moments of the chart minute with the track's reading for each.
- `transcript_last90s.txt` is the machine transcript of the last 90 seconds.

## The scrolling page, "The chart minute" (October 14, 2026)

Sam asked for a scroll-driven infographic of this finding. It is published at https://claude.ai/artifact/4WAhWVqreAhn28htr9EcpB. The source is in `page/`: `prep.py` reads the infographic pages' track files and the quoted figures in `results/speech_luck.json` into `data.json`, and `build.py` writes `index.html` from `template.html`. The page needs the `speech_end` clip (MP4 and WebM) beside it. (`speech_all`, the whole speech, is no longer used.) `speech_end` is the last 80 seconds, taken from the full-resolution Internet Archive copy with a keyframe every fourth frame so that scrolling can scrub it. To republish, run prep.py, then build.py, then publish index.html with the two speech_end clips to the same link.

On the evening of October 14, 2026, Sam asked for sound on by default on every page with video. The page now opens with a "Turn on sound" prompt. `speech_end` carries the broadcast audio, which plays when the clip plays through the shot. The whole-speech clip stays silent, because scrolling scrubs it rather than playing it.

On October 15, 2026, Sam asked in a comment for the page to match the series style and to scrub the video without playing it. The page now uses the series' typefaces (Libre Franklin and Newsreader), palette and layout. The broadcast only follows the reader's scrolling and never plays. The sound prompt is gone, and `speech_end` is silent again.

Later on October 15, Sam decided that only The Margin keeps the timeline of his head angle across the whole speech. The chart minute now plots only the last 70 seconds. One step covers the minutes before the chart in words, quoting the 10% figure. The page uses only `speech_end`, so `speech_all` is no longer published with it, and `prep.py` keeps only the last 80 seconds of the track.

Also on October 15, the page joined the piece's single scrolling page (the spine), following `assembly/CONTRACT.md`. It loads `../../section.js` and `../../tokens.css` and registers as a scroll section, stopping its animation loop when it leaves the screen. Opened on its own, those two files are missing and the page works as before, with the tokens repeated in its own CSS. It uses the shared type sizes and paper ground, and goes dark only when opened alone. Red now marks only the line to Crooks and the moment of the shot: the head-angle line is ink, his right ear on the overhead drawing is blue, and the chart screen is grey. Every line of text sits in one `CONTENT` object at the top of the page script. Chart labels are at least 13 pixels on screen. The timeline places its band labels where no reading, line or event mark runs under them, and hides a label rather than let it collide; its event labels sit in two rows with the shot placed first. The note on dots and line moved from the chart into the caption.

Sam asked on October 15 that the broadcast camera be called "the camera". The page and these notes no longer say "RSBN"; only the sources line names the network. Inside the joined page, two fixes followed. On phones the overhead drawing labels the screen "Screen", left of its bar, outside the top right corner the joined page keeps for its sound switch. The methods and sources are hidden, and the last card scrolls away, so the section ends on the stage's final picture. The methods text stays in `CONTENT.method` for the piece's sources panel.

The copy deck's edited lines went onto the page on October 15, word for word. The "about 1 in 135" they add is read from RESULTS.md by `prep.py`, which checks it against the 0.75% in `speech_luck.json`.

On the evening of October 15, Sam asked for the page to open zoomed out, because its point is that his ear was barely open to Crooks until the very end. The timeline now opens on the whole speech, sweeps across the minutes before the chart, then closes in on the last minute; the closing step zooms back out. The whole-speech view shows the readings alone, without the smoothed line. The small whole-speech clip (`speech_all`) is back and loads in full only when the reader scrolls before the last 80 seconds. One copy line changed with it: "over the last 70 seconds" became "over the whole speech".

## v12 (2026-10-16): one picture per screen (Sam approved 00:37 UTC)
- A full-screen sticky stage shows one picture at a time: the setup head (screen 0, turns from facing the crowd into the ±30° ear-only wedge), the timeline (screens 1, 2, 4, 7), the broadcast (3, 6; words on a dark scrim), and the overhead view (5).
- Each screen has a heading and one line, or a big figure and one line (4: 96%, 7: 71%). The other lines are parked in the copy deck.
- Removed: the readout row, stage caption, corner tags, camera and crowd labels, y axis, and every timeline label but the band, Shot, and (screen 4) "Asks for the chart". The whole-speech clip is no longer used (the last-80 s clip covers both video screens).
- "The shooter" everywhere; no name, no "gunman", no age.
- New lines for the deck: screen 0 heading and line; screen 1's line is now "In the blue band, a bullet could hit only his ear." (the planned line repeated screen 0's); screen 6 heading is the quote "Take a look at what happened"; screen 4's label "of the last 51 seconds, he faced within 35° of the rifle".
- In spine: steps pad 40vh after the last screen (was 105vh for the old last card).

- Screen 0 heading -> "...hit his ear alone" (deck, 00:52 UTC); published in v13.

## v13 (2026-10-16 16:30 UTC, version id 1792167734-d456): copy cuts only
- The copy deck's sweep for Sam's cut rule: the dek is cut (CONTENT.dek empty, element hidden); screen 6 keeps only "The bullet struck as he swung back to about 10 degrees short of the rifle."; "How we measured it" becomes "Methodology", folded shut in a details element (still hidden in-spine).

## v14 (2026-10-17 15:51 UTC, version id 1792252247-4ad5): sharper broadcast clip (Sam's call, 15:34)
- speech_end is now cut from video/speech-1080p.webm: crop 800x600 at (600, 0), the same framing as before, at native resolution (was 480x360). Crack at 80.0 s; frame-matched to the old clip (the mp4 starts at 421.317 s, the webm at 421.284 s because libvpx drops one frame).
- Keyframe every 8 frames (was 4) to fit the 15 MB per-file publish limit: webm 12,904,070 bytes (VP9 crf 40), mp4 13,920,748 bytes (H.264 crf 26). The old 480x360 files are in the session scratchpad only.
- No code or copy change.

## v15 (2026-10-17 21:3x UTC, version id 1792272376-7042): Sam's copy pass
- Screen 0 heading: "His ear was only exposed in a narrow range of head orientation"; screen 1 heading: "When the bullet struck, he faced about 10° from the rifle". Nothing else changed.

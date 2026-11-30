# The section contract

The piece is "Is Trump Trapped in a Time Loop?", subtitled "A Pulitzer-worthy analysis" (Sam's wording, October 15; quote it exactly). Sam decided on October 15, 2026 that it is one continuous scrolling page. The "One continuous page" thread builds that page, which this file calls the spine, and owns this folder. The spine is live at https://claude.ai/artifact/YGFBUGzSdqLNEj3CeESzJh. It currently joins the teaser ("Stuck in the Loop") to the opening ("Butler, 6:11 p.m."). Every other page joins it by following the rules below. Each page thread keeps its own page and its own folder; this contract asks for small, specific changes to them, not a rebuild.

The rules fold in the findings of the benchmarks thread's "Polish Benchmarks" page (https://claude.ai/artifact/Xw16FUvT1J6FSxB8Fpqzmk). Where a rule comes from that review, it says so.

## How the spine works

The spine is one page with a fixed stage that fills the screen. Each section is still its own page. When the reader comes within a few screens of a section, the spine loads that page into a frame on the stage; when the reader is more than two screens past that distance, the spine removes the frame. Removing the frame frees its video and 3D memory, so the browser never holds every scene at once.

Below the stage, the spine lays out one empty spacer per section. The height of a spacer decides how much scrolling the section gets. The reader always scrolls the spine, never a section. For a scroll-driven section, the spine sets the section's own scroll position, so the section's existing code, which reads `window.scrollY`, keeps working without change. For a played section, which runs on its own clock, the spine tells it when to play and when to pause.

Between sections, the spine runs a hand-off: a stretch of scrolling during which the outgoing section holds its last frame and clears away to reveal the incoming one. Text interludes, such as Sam's connecting questions ("What are the chances he would get hit in the ear?", "Did it matter?"), belong to the spine. They are ordinary text on the paper ground that slides up over the stage.

`build.py` assembles the published page. It copies each section's latest page from its owner's folder, adds `section.js` at the top and, until the owner adopts the same lines, the section's `sections/<id>/adapter.js` at the bottom. Nothing in the owners' folders is changed.

## What every section does

### 1. Stay a page of its own

A section is a complete page that works when opened alone. Inside the spine it changes only what this contract names. Keep your published Artifact; the spine copies from your folder.

Keep your folder current with what you publish. The build reads every section from its owner's folder.

### 2. Include section.js and register

Add `<script src="../../section.js"></script>` as the first script on the page. Do not set `overflow` on `<body>`: the spine scrolls the page's root, and a body with its own overflow becomes a separate scroller that breaks `position: sticky`. The chart minute's sticky stage works inside the spine because it scrolls with the root. It does nothing when the page is opened alone. Inside the spine it adds the class `in-spine` to `<html>`, hands the reader's scrolling to the spine, and provides `Spine.register()`.

At the end of your page script, call `Spine.register({...})` with these hooks. All are optional except `kind`.

- `kind`: `"scroll"` if the reader's scrolling drives the section, or `"play"` if it runs on its own clock once on screen.
- `sound(on)`: the reader's sound choice, given once when the section loads and again whenever it changes. Mute or unmute your media to match.
- `unlock()`: called inside the reader's click on the spine's sound prompt. Call `play()` and then `pause()` on every video or audio element that will need sound, within this call. Browsers allow sound only from a click, and this is the only click the piece asks for.
- `enter()`: the section has become the one on screen. A played section starts or resumes here.
- `leave()`: the section is no longer on screen. Pause every video and stop any animation loop that costs real work.
- `handoff(k)`: optional. The next section is taking over, with `k` running from 0 to 1. Use it for a designed exit, as the teaser does (its night clears to show the broadcast behind the stopped clock). Without it, the spine cross-fades.
- `ready`: optional. A promise that resolves when the section can be shown. A played section is not started until it resolves.

A played section calls `Spine.done()` when it has finished, so the spine can show its "Scroll" cue.

`Spine.embedded` tells the page whether it is inside the spine. `Spine.sound` is the current sound choice.

### 3. Hide what the spine provides

Inside the spine, hide these with CSS on `.in-spine`:

- your own sound prompt and sound button (the spine asks once, at the top, and keeps one switch in the top right corner);
- Begin, Next and "open the next page" links (the hand-off replaces them);
- your own credit lines and sources notes. The spine's "Sources and methods" panel at the end of the piece carries them; send the text to the spine thread, which keeps it in `assembly/sources-panel/`;
- any review tools before the final assembly. The opening's scrub bar stays for now because Sam uses it for review.

Keep these areas clear of anything the reader must see or press: the top 3 pixels (the spine's progress line), a 60 by 56 pixel box in the top right corner (the sound switch), and the bottom centre 60 pixels while a played section is ending (the "Scroll" cue).

### 4. First and last frames

The spine shows your section's first frame during the hand-off into it and holds your last frame during the hand-off out of it and under the next interlude. Both must look finished as stills.

- The first frame must never be black or empty. The benchmarks review found black screens at four of nine scroll positions in the teaser; a pause must show something.
- At `p = 1` (a scroll section) or when finished (a played section), hold a calm last frame: the final image, with any caption faded out.
- Never show a title half built. If words appear one at a time, the scroll position that shows the first word must also hold the full line soon after.

### 4a. One or two things to look at

Sam's rule (October 15): "When in doubt, the reader should only have one or maybe two things to look at." The full write-up, with screenshots and a line per page on what is crowded, is `design/LOOK.md`.

- **One picture per screen.** A second element is allowed only when the comparison is the point, and then the two fill the screen. Show a video and a diagram one after the other, not side by side.
- **Short text on a compelling image.** At most two sentences per screen, set on the picture over a calm area or a soft gradient. No boxed cards, legends or readouts on the main view; a number the reader needs goes in the sentence.
- **Full-bleed pictures.** No thumbnails beside diagrams. Where a chapter has a diagram and nothing to look at, find a photograph or a film frame to carry the screen.
- **Grey world, one accent.** Red is for the bullet's path and Trump's cap; everything else is warm grey.
- **References:** Reuters, "Inside Ukraine's Kill Zone" (2026), with its grey 3D scene and narrow text column on the picture (`design/reference/killzone-drones.png`), and The New York Times, "Snow Fall" (2012), with one moving image, title, rule and byline on its first screen (`design/reference/snowfall-open.png`).

Every simplification goes to Sam before it is built, one page at a time.

### 5. Fill the screen at every size

The stage is the whole screen, from a 390 by 844 phone to a 1440 by 900 laptop and wider. A section fills it. The opening now does this: on a phone it crops the broadcast tall around Trump and widens the view as the camera pulls back. The benchmarks review also asks that video is never stretched past its source resolution; crop it, frame it, or find a better source, and crop away network logos.

### 6. Loading budget

The benchmarks review found that the opening downloads about 45 megabytes before its model plays. The spine starts loading a section early (the opening loads while the reader is still about two thirds of the way through the teaser), but a phone on a slow connection still needs the following:

- The first screen of a section, the frame the hand-off reveals, must load from no more than 3 megabytes.
- A whole section should stay under 25 megabytes, with its heavy files loaded behind its first screen.
- Files used by more than one section ship once, from `assembly/shared/` (see its README): the head (`head_model.glb.txt` for the three head pages, where the camera comes close to the face; `head_model_light.glb.txt`, the same geometry with JPEG textures, for the opening), its hair (`hair.glb.txt`) and the speech broadcast (`speech.mp4`, `speech.webm`). Inside the spine, load them from `../../shared/<file>`; opened on its own, keep loading your own copy, for example `const SHARED = Spine.embedded ? '../../shared/' : '';`. Do not switch until the coordinator gives the go after Sam's review round. Tell the spine thread when a shared file changes, so it refreshes the folder.
- A WebGL section compiles every shader before its first reveal, with every part shown once, so parts do not pop in one at a time. The opening already does this; copy its method.

### 7. One type system

Link `../../tokens.css` and use its names. It defines the fonts, seven sizes and the palette. The benchmarks review counted four type systems across our eight pages; the piece now has one.

- Libre Franklin for headlines, labels, captions on charts and every control.
- Newsreader for reading text and for captions laid over video or a 3D scene.
- IBM Plex Mono only for clocks and counters.
- Archivo, Archivo Narrow, Source Serif, Barlow Condensed and the typewriter face on The chart minute are retired.

The seven sizes are `--fs-display` (one big question per chapter), `--fs-h1` (chapter titles), `--fs-h2` (a finding stated as a headline), `--fs-caption` (captions over video or a scene), `--fs-text` (reading text), `--fs-label` (labels and kickers) and `--fs-small` (credits and source notes only).

### 8. One palette

The piece moves between two grounds. Night (`--night`) carries the film: the teaser, the opening and the time-loop exhibits. Paper (`--paper`) carries the charts. The spine's interludes make the change between them, so a section never needs its own transition from one ground to the other.

- The 3D world and the head are grey. Red (`--shot`, or `--shot-on-night` on dark ground) belongs to the bullet's path, the shot and Trump's cap, and to nothing else. Ears, graze zones and vessels earn a colour only on the screen where they are the point, and then in muted tones. The benchmarks review counted five saturated colours on the head in Only the Ear.
- The outcome colours (`--ear`, `--graze`, `--kill`, `--miss`) appear only in charts and their direct labels.
- `--led` is the clock radio's digits and nothing else.

### 9. Labels and captions

- Nothing a reader must read is smaller than 15 pixels. Chart and diagram labels are at least 13 pixels.
- No label touches a line, a dot or another label. Check every chart and diagram at phone and laptop width.
- Text on imagery sits on a calm patch or on a scrim. Never set white type over a busy crowd.
- Each beat or scroll step shows one picture and at most two sentences. If a screen needs a legend, it shows too much.
- Captions over video sit in the bottom third, in Newsreader at `--fs-caption`, on a dark scrim.
- Credits and sources go in the spine's sources panel, not on screen (section 3). A caption names a source only when the reader needs it to follow the story.

### 10. Words and numbers

Say it in as few words as clarity allows (Strunk and White; Zinsser). Call the broadcast camera "the camera", never "the RSBN camera": the network's name costs the reader effort and tells them nothing. The sources panel names the Right Side Broadcasting Network once (Sam, October 15).

Call the gunman "the shooter" (or "shooter"), never by name (Sam, October 15).

All text is a placeholder until Sam rewrites it. Keep every line in one block (a `CONTENT` object, as the teaser does) so the copy deck thread and Sam can find it. Every number comes from `butler-shooting/results/RESULTS.md` or the "quoted" section of `results/speech_luck.json`.

## How a page joins

1. Make the changes in sections 2 to 9 on your own page and republish it as usual.
2. Tell the Coordinator. The spine thread adds the section to `build.py` and a spacer to `spine/index.html`, with its kind, its share of scrolling and how early to load it, then rebuilds and republishes the spine.
3. Check your section inside the spine: open the spine link with `#` and your section's id (for example `#opening`), answer the sound prompt, and the page jumps to your section. Look at it at laptop and phone size.

Until a page adopts section.js itself, the spine thread writes an adapter for it in `assembly/sections/<id>/adapter.js`, as it has for the teaser and the opening. Those two files show exactly which lines each page needs.

## Proposal: the teaser as a video (not in force; for Sam and the time-loop thread)

Sam has turned the teaser into one video that plays straight through: the same sequence three times, each pass tighter, with overlapping sound and graphics from the piece, stopping on Trump with his fist raised. Then the title fades up and the reader scrolls on. This is how that video would sit in the spine. Until it lands, the scrolling teaser and its adapter stay as they are.

**The first screen.** The reader sees the 5:59 clock filling the screen, as now. That still is the video's first frame and its poster, so nothing is black while the video loads. The spine's sound prompt sits at the bottom of that screen and becomes the play button: "Play with sound" (large) and "Play without sound" (small), above the line "This story has sound, including gunfire." The top-right corner stays clear for the sound switch.

**Starting.** The tap starts the video. Phones allow sound only if playback starts inside the tap, so the teaser's `unlock()` hook calls `video.play()` itself, with `muted` set from the reader's choice. Until the tap, the spine does not let the reader scroll, as now. With reduced motion turned on, the poster and title show and the video waits for the tap.

**Hooks.** The teaser registers as `kind: 'play'`:
- `ready` resolves when the video can play through (`canplaythrough`, or `canplay` after 3 seconds), so the spine shows "Loading" rather than a stalled frame;
- `sound(on)` sets `muted`;
- `enter()` and `leave()` resume and pause, so a reader who scrolls back finds it where they left it;
- `Spine.done()` is called when the video ends.

**While it plays.** The reader can scroll away at any point; the video pauses and the opening takes over. Whether to add a "Skip" link is Sam's call. The progress line and the "Scroll" cue stay hidden until the video ends.

**The end.** The video holds its last frame, Trump with his fist raised. The title, "Is Trump Trapped in a Time Loop?", fades up as page text over that still, then the subtitle, "A Pulitzer-worthy analysis", on a second beat. Both stay page text, not burned into the video, so Sam can rewrite them and they stay sharp at every size. Then the spine shows its "Scroll" cue. A small "Watch again" link restarts the video. The hand-off to the opening fades the still and title to black over the first half of the scroll, then the opening's broadcast comes up. The 6:11 clock moment is gone, because the teaser no longer ends on the clock. The opening's own place-and-time caption carries that information.

**Without sound.** A WebVTT caption track carries the lines that matter, so they stay editable for Sam's rewrite (time-loop thread, October 15).

**The file.**
- Two renders: 16:9 for laptops and 9:16 for phones (the page picks one by screen shape). Cropping one 16:9 render to a phone screen loses the edges of every shot.
- Each render ships as H.264 MP4 plus WebM. Aim for under 25 MB per render at 1080p, and keep the first 5 seconds small enough to start at once.
- Mix the sound to about −16 LUFS, the level the other sections use, and keep gunfire at or under the level of the speech.
- The spine loads the teaser first and the opening while the teaser plays.

**Where the files land.** `time-loop/00-teaser/video/`: `teaser-16x9` and `teaser-9x16` (each `.mp4` and `.webm`), `captions.vtt`, `poster-16x9.jpg`, `poster-9x16.jpg`. The 9:16 render keeps its graphics inside the centre 608 pixels.

**What this removes.** The clip-hold adapter (`sections/teaser/adapter.js`) is deleted when the video lands, and the scroll span becomes about one screen.

## What is not yet verified

- I tested the spine in Chromium, the engine behind Chrome, at 1280 by 720 and 390 by 844. Sound played in both sections after the one click. I have not tested Safari or Firefox. Safari is the strictest about sound, and the opening's frame loads after the click, so the opening's broadcast may start muted in Safari. If it does, the fix is to route section sound through one audio context that the spine unlocks at the click.
- Scrolling on a phone is passed from the section to the spine by script, with momentum added by the spine. It may feel slightly different from the phone's own scrolling, and needs a check on a real phone.
- The headless browser here cannot play H.264 video, so for the test I converted the teaser's clips to another format. The published page carries the original files, which play in Chrome, Safari and Firefox.

# Assembly: the one continuous page

The "One continuous page" thread owns this folder. It builds the spine, the single scrolling page that joins every section of "Is Trump Trapped in a Time Loop?" (subtitle "A Pulitzer-worthy analysis"), which Sam chose on October 15, 2026.

**Published page:** https://claude.ai/artifact/YGFBUGzSdqLNEj3CeESzJh. Version 7 (October 15, 18:40 UTC) joins, in order: the teaser; the opening; the card "What are the chances he would get hit in the ear?"; The Margin, Only the Ear, Moving Target and The chart minute; the card "Did it matter?"; The Bump; the card "What does a man stuck in a time loop look like?"; The Loop Hypothesis; then the sources panel. The conclusion goes before the sources panel once Sam chooses it. Open it with `#opening` to jump to the opening after the sound prompt.

**The rules every section follows:** `CONTRACT.md`.

| File | What it is |
|---|---|
| `spine/index.html` | The spine page: the sound prompt, the stage, the section spacers, the interludes and the loader. |
| `section.js` | The one script a section includes so it can run inside the spine. |
| `tokens.css` | The shared fonts, type scale and palette. |
| `sections/<id>/adapter.js` | The lines a section needs until its owner moves them into its own page. |
| `sources-panel/*.md` | The text of the "Sources and methods" panel, one file per section, in file order. `## ` lines are headings. |
| `build.py` | `python3 build.py OUT_DIR` copies the spine and every section from its owner's folder into OUT_DIR, ready to publish. `SECTIONS` lists the folders and files left out; `PATCHES` holds small fixes applied to a copy until the owner makes them. |

To publish, build into a folder under `/home/user/random_proj` (the Artifact tool publishes only from there), then publish `index.html` with every other file in `files`. The build is about 185 MB, over the 64 MB limit for one publish, so publish only the files that changed, in batches under 60 MB, with `index.html` in the last. Remove a published file by mapping its path to `null`.

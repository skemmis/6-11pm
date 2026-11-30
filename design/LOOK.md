# The look: one or two things on screen

Sam set this rule on October 15, 2026, after reading the "Polish Benchmarks" page (https://claude.ai/artifact/Xw16FUvT1J6FSxB8Fpqzmk):

> "Our design is way too busy and crowded in many places, against the clean and elegant short-text-on-compelling-image style of many competitors... When in doubt, the reader should only have one or maybe two things to look at. The Chart minute is a perfect example -- where am I supposed to look?"

## The two references

Every page should look more like these two screens. Screenshots are in `reference/`.

1. **Reuters, "Inside Ukraine's Kill Zone"** (July 22, 2026; Mariano Zafra, Mike Collett-White, Tom Balmforth, Max Hunder): https://www.reuters.com/graphics/UKRAINE-CRISIS/KILL-ZONE/znpnojmknvl/ . See `reference/killzone-drones.png` and `reference/killzone-open.png`. A grey 3D scene fills the screen. Two or three sentences sit in a narrow column directly on the picture, in a serif at about 22 pixels, with no box, panel or shadow. Red appears only on the drones and the fire.
2. **The New York Times, "Snow Fall"** (December 2012; John Branch): https://www.nytimes.com/projects/2012/snow-fall/index.html . See `reference/snowfall-open.png` and `reference/snowfall-flyover.png`. The first screen is one moving image with the title, subtitle, a short rule and the byline. When the terrain flyover arrives, it takes the whole width and nothing else is on screen.

`reference/ours-chart-minute-too-busy.png` is the counter-example Sam named: a text card, a video, an overhead diagram, a chart and three readouts, each in its own frame, all on one screen.

## The rules

1. **One thing to look at, two at most.** Each screen, beat or scroll step shows one picture. A second element is allowed only when the comparison is the point (film beside Trump), and then the two are the whole screen.
2. **Short text on a compelling image.** At most two sentences per screen, set directly on the picture over a calm area or a soft gradient, never in a boxed card.
3. **The picture is full-bleed or nearly so.** No thumbnails beside diagrams. If a video and a diagram both matter, show them one after the other, not side by side.
4. **No panels, legends or readouts on the main view.** A number the reader needs goes in the sentence. A legend means the screen shows too much.
5. **Grey world, one accent.** Red is for the bullet's path (and Trump's cap). Everything else is warm grey, as in the opening's model.
6. **Every chapter needs strong stills.** Where a page has a diagram and nothing to look at, find a photograph or a film frame to carry the screen.
7. **Never name the shooter.** Sam, October 15, 2026, 23:20: call him "the shooter" or "shooter", never by name, in copy, captions, labels, alt text and file names readers can see.

## What is crowded on each page today

These lines come from screenshots taken on October 15, 2026, between 17:00 and 18:00 UTC, of each page's published version at that time (in `screens/ours/`). Pages changed since then may already have fixed some of them.

- **The chart minute** (`screens/ours/chartB_2.png`): every scroll step shows six things at once: a boxed text card, a 450-pixel video, an overhead diagram, a chart and three readouts, each in its own frame. The reader has no single place to look. Show the video full-width with one or two sentences on it, then the overhead drawing alone, then the chart alone.
- **Moving Target** (`movingB_2.png`): the sight shares the screen with four counters, a "Start over" button, a nine-line caption, a timeline chart with a five-colour legend and a pinned red sound banner.
- **Only the Ear** (`earB_1.png`): a small head inside a large sight, beside a form of four counters, two checkboxes, a "Last shot" box and a button; the head itself carries five colours.
- **The Margin** (`marginB_1.png`): the skull view, a thumbnail of the broadcast, a countdown, three buttons and three speed buttons share one screen, under a long paragraph and the red sound banner.
- **The Loop Hypothesis** (`loopB_4.png`): in the finale, a three-word headline, the Edge of Tomorrow inset and the simulator panel (a counter, three buttons and a chart) sit on top of a busy broadcast frame.
- **The opening** (`openingD_2.png`): mostly clean; the clutter is the 12-line grey source note over the crowd at top right and the red "through the skull" label printed across the skull.
- **The Bump** (`bump_0.png`): not crowded, but the first screen is all text; the chart should be the first thing seen.
- **The teaser** (`teaserB_0.png`): already one thing per screen; its problem is the opposite, empty black screens between beats.

## Screenshots for the stills work

`screens/benchmarks/` holds every benchmark screen we captured (Snow Fall, Reuters Kill Zone and Gaza, the Guardian's Firestorm, The Pudding, the FT). `screens/ours/` holds our pages as they stood.

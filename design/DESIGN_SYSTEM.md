# Design System: *6:11 p.m. — Is Trump Trapped in a Time Loop?*

> **Target Format:** Narrated 16:9 YouTube Explainer driven by a custom browser-based video editor (deterministic `window.__seek(t)` scenes exported directly to video—no Premiere/After Effects rebuilds)  
> **Aesthetic Anchor:** Elaborate Architectural & Scientific Watercolor (the LessWrong / Thomas Wells Schaller ink-and-wash tradition × 19th-century analytical plates)  
> **Status:** Active v1 (December 2, 2026)

---

## 1. Visual Thesis: *An Illuminated Ballistic & Temporal Treatise*

The project's premise—a deadpan, *"Pulitzer-worthy"* forensic investigation of whether Donald Trump is trapped in a *Groundhog Day* time loop—works best when the visual craft is **unmistakably scholarly, tactile, and authored**.

Rather than mixing corporate matplotlib charts, SketchUp-style 3D, neon anatomical overlays, B&W manga panels, and a detective corkboard, every visual element now inhabits **one unified watercolor-and-ink universe**:

1. **Precision Ink, Expressive Wash:** All *facts* (axes, data curves, trajectory vectors, architectural rooflines, skull sutures, timestamps, scale bars) are rendered in crisp **iron-gall sepia ink**. All *probability, atmosphere, magnitude, and mood* (confidence washes, shot dispersion clouds, betting surges, crowds, skies) are rendered in **translucent, granulating watercolor wash**.
2. **Cold-Press Paper for Analysis, Nocturnal Indigo for Cinema:** All analytical charts, 3D forensic models, anatomical plates, and time-loop diagrams live on **300gsm Cold-Press Cotton Rag (`#F4EFE4`)**. Full-bleed archival broadcast and film clips live on **Nocturnal Indigo Wash (`#141A24`)** so dark and light cuts feel born from the same brush.
3. **Unbordered Vignettes, Never Cards:** Margin illustrations, crowd washes, and data fills bleed organically into untouched cream paper with feathered wet edges. Zero white panels, drop-shadow cards, or UI chrome inside video frames.
4. **One Focal Idea per Beat:** Carrying forward the best discipline from `design/LOOK.md`, narration replaces prose paragraphs and toggles. Each 16:9 cut holds one clear focal subject that unfolds in rhythm with the voiceover.
5. **Never Name the Shooter:** Across all copy, chart labels, 3D annotations, and filenames visible to viewers, always refer to *"the shooter"* or *"the roof, 139 m"*.

---

## 2. Look-Dev Reference Plates

| Pillar | Reference Frame |
| :--- | :--- |
| **Charts & Graphs (*The Bump*)** | ![](watercolor-concepts/concept_chart_bump.jpg) |
| **3D Butler Fairgrounds (`grounds.js`)** | ![](watercolor-concepts/concept_3d_butler_scene.jpg) |
| **3D Anatomical Margin & Dispersion Plate** | ![](watercolor-concepts/concept_anatomy_diagram.jpg) |
| **Time-Loop Staircase & Vignettes** | ![](watercolor-concepts/concept_loop_staircase.jpg) |

---

## 3. Pigment Palette

Replace flat digital chart RGBs (`#2a78d6`, `#1baf7a`, `#e34948`) with an 8-pigment watercolor box balanced for luminance contrast and colorblind clarity:

| Role | Pigment Name | Core Ink / Line | Wet Wash Range | Semantic Job |
| :--- | :--- | :--- | :--- | :--- |
| **Paper Ground** | Cold-Press Cotton | `#F4EFE4` | `#EAE2D2` (edge vignette) | All charts, 3D scenes, anatomical & loop plates |
| **Dark Ground** | Nocturnal Indigo | `#141A24` | `#1F2838` | Title frames, full-bleed archival video & montage |
| **Primary Ink** | Iron-Gall Sepia | `#26201B` | `#3D342C` | Axes, primary curves, architectural outlines, headlines |
| **Muted Ink** | Graphite Umber | `#6A6055` | `rgba(38, 32, 27, 0.18)` | Ticks, subtle hairlines, citations, *"The rest of us"* |
| **Hero Accent** | Vermilion / Alizarin | `#B83422` | `#C84632` → `#D9845B` | Bullet path, 6:11 p.m. shot line, Butler odds surge, lethal hits |
| **Ear-Only Zone** | Prussian / Cerulean | `#1E6091` | `#2F7EB2` → `#7CB5D6` | Ear-only exposure band, dispersion bloom, safe-margin halo |
| **Graze / Screen** | Verdigris Sage | `#3A7563` | `#5B9684` → `#9BC2B4` | Skin graze (≤ 3 mm), chart-screen band, Biden exit curve |
| **Sun / Bone / Glow** | Raw Sienna / Ochre | `#C48F3F` | `#D8AE68` → `#ECD6A8` | Sunlit Butler terrain, skull wash, loop power-up glow |
| **Shadow / Baseline** | Payne's Grey | `#3C4B5E` | `#627387` → `#9BA8B8` | Cast 3D shadows, crowd silhouettes, Debate curve, misses |

---

## 4. Typography (16:9 YouTube Legibility)

Retire heavy `Libre Franklin` news banners in favor of a literary scientific press pairing:

- **Plate Titles & Chapter Headers:** `Newsreader` (400 / 500, sentence case, `-0.015em` tracking, 56–92 px at 1080p).
- **Chart Callouts & Margin Notes:** `Newsreader` Italic (26–36 px at 1080p) with hand-drawn curved ink leader arrows.
- **Axis Ticks & Quiet Labels:** `Newsreader` Small Caps or `IBM Plex Sans` (20–24 px minimum at 1080p so mobile YouTube viewers can read effortlessly).
- **Telemetry, Clocks & Odds:** `IBM Plex Mono` (`6:11 p.m.`, `139 m`, `6.1 mm`, `1 in 990`, `Day 0690`).

**Narration Rule:** Never duplicate spoken sentences on screen. Display only anchoring numbers, dates, and 3–5 word callouts.

---

## 5. How Every Medium Animates Smoothly

### A. Charts & Data Plates (Canvas + SVG Hybrid)
- **Living Paper:** Procedural 300gsm cold-press paper canvas cycled subtly across 3–4 shifted textures at **10 fps ("paper boil")**.
- **True Watercolor Fills:** Multi-pass Canvas wash rendering with noise-feathered bottom edges, translucent pigment layering, wet-edge boundary darkening, and paper-tooth granulation.
- **Multiply-Blended Schaller Vignettes:** Unbordered watercolor spot illustrations painted on pure `#FFFFFF` and composited with `mix-blend-mode: multiply` so cream paper shows cleanly through the pigment with zero visible border.
- **Reveal Rhythm:** Iron-gall ink lines draw on smoothly (`0.6–2.0 s`), while translucent watercolor washes bloom `0.15 s` behind the pen tip.

### B. 3D Grounds & Da Vinci Skull (Live Three.js Watercolor NPR Pipeline)
- **Zero Static Image Hacks — 100% Live 60 fps 3D:** Both the Butler Farm Show grounds (`scene.glb`, `crowd.glb`) and the anatomical head (`head_model.glb`) stay live Three.js meshes driven by exact camera splines and `head_pose_series.csv`.
- **Reusable `WatercolorPass` Post-Processor (`butler-shooting/scene/page/watercolor-pass.js`):**
  1. *Warm-Cool Material Pass:* Sunlit faces wash into Raw Sienna / Warm Paper; shadows pool into Payne's Grey / Prussian Indigo; Quaternius crowd figurines become loose Thomas Schaller indigo silhouettes.
  2. *Normal + Depth Sobel Ink Pass:* Crisp iron-gall outlines on roofs, bleachers, and cranial sutures, with subtle hand-inked organic jitter and distance attenuation so distant trees dissolve softly.
  3. *Wet-Edge Pooling & Crosshatching Pass:* Blurred luminance difference darkens wash boundaries; shadow crevices receive fine diagonal pen crosshatching (giving the rotating 3D skull a genuine Da Vinci notebook look at 60 fps).
  4. *Cold-Press Paper Multiply + Hero Vermilion Pass:* Paper grain multiplies over the world while the vermilion bullet trajectory (`139 m`) slices sharply on top.

### C. Time-Loop Staircase & Archival Footage
- **Time-Loop Coils:** Procedural SVG/Canvas helical splines drawn smoothly on scroll/timeline `t`, thickening and shifting from sepia to crimson-vermilion across the loops while unbordered Schaller vignettes bloom softly beside each coil via wet-edge radial masks.
- **Archival Broadcast & Film Clips:** Either **Full-Bleed Cinema** (warm archival LUT + 16mm grain on `#141A24`) or **Mounted Evidence Plates** (framed on `#F4EFE4` paper with a 1.5 px sepia ink border and soft painted Payne's grey wash shadow—retiring the corkboard).

---

## 6. Editor-Ready Scene Contract (Video-First Architecture)

Every scene/plate built under this system exposes a standard deterministic interface so it can plug directly into a custom browser-based video editor and headless Chromium → FFmpeg renderer:

- **URL Query `?mode=video`**: Locks to a frameless 16:9 (`1920×1080`) stage, hides all scrubbers/controls/tuning drawers, and disables autonomous `requestAnimationFrame` loops unless driven.
- **`window.__meta`**: `{ id, duration, fps: 30, width: 1920, height: 1080, beats: [{ t, label }] }`.
- **`window.__seek(t)`**: Synchronously renders the exact visual state at time `t` seconds (driving ink reveal, watercolor blooms, 3D camera splines, head turns, and deterministic 10 fps paper-boil phase `Math.floor(t * 10)`).
- **`window.__ready`**: Promise resolving once all fonts, JSON data, textures, and 3D GLBs are loaded and first frame is rendered.

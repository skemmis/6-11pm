# Handoff: Butler shooting analysis (from the first research thread)

Written 2026-10-12, 21:25 UTC. From now on, the new thread owns this folder and the branch.

## Branch

- Repo: `skemmis/random_proj`
- Branch: `claude/project-thread-ciz6tz`. Do not use main; this repo is Sam's catch-all.
- Contents:
  - `butler-shooting/research/`: copies of the three notes files below.
  - `butler-shooting/model/dispersion.py`: shot dispersion model.
  - `butler-shooting/model/first_pass_2d.py`: first-pass simulation against a 2D placeholder silhouette.
  - `butler-shooting/figures/first_pass_2d.png`: the figure that simulation produces.
- Everything is pushed. No PR has been opened.

## Files in /mnt/project-files/butler-shooting/

| File | Purpose |
|---|---|
| research-notes-01.md | Round 1 research: site geometry, distances, shot timing, per-round impacts, rifle and ammo, wound, disagreements, unknowns. All sourced. |
| benchmark-accuracy-notes.md | Marksmanship benchmark datasets converted to σ in MOA, plus stress multipliers, rifle dispersion, the bias/random split, and the recommended prior. |
| head-model-sources.md | Candidate Trump meshes, base meshes, photo-to-3D tools, anatomy layers, and their licenses. |
| figures/first_pass_2d.png | Two impact clouds (head aim, chest aim) over the placeholder silhouette. |
| handoff.md | This note. |

## Decisions Sam has made (also in project memory)

1. Shooter accuracy comes from benchmark data. Crooks's real shots are only a sanity check.
2. The headline number is P(ear-only hit) out of all shots. Report three buckets: ear-only, vital hit, miss.
3. Run two aim points, head and chest.
4. The head must be a 3D, recognizable Trump likeness, as detailed as possible. The article is semi-satirical, so head pose matters.
5. Personal use only, so non-commercial and research-only models and tools are allowed.

## State of the model

- **`dispersion.py`**: a hierarchical sampler.
  - Shot-1 random σ per axis: LogNormal(median 3.2 MOA, log-sd 0.35).
  - Vertical/horizontal ratio: U(1.0, 1.25).
  - Volley bias: x N(0, 2) MOA, y N(+0.5, 2.5) MOA.
  - Range: U(125, 142) m.
  - Follow-up shots (shots 2–3) get a ×LogNormal(1.5, 0.25) multiplier.
  - Output is in the target plane, in cm, with x = the shooter's right and y = up.
- **`first_pass_2d.py`**: the placeholder silhouette is an ellipse head, box neck and box torso, plus a 1.5 cm ear strip.

  | Aim | Ear-only | Head/neck | Torso | Miss |
  |---|---|---|---|---|
  | Head | 0.45% | 24% | 7% | 69% |
  | Chest | 0.05% | 8% | 63% | 29% |

  Sanity check: the real shot 1 landed about 2.3 MOA from head center, which is typical under a head aim and needs a 10 MOA miss under a chest aim. That gives a likelihood ratio of about 11:1 in favor of a head aim.
- **Python packages installed** (not committed as requirements): numpy, scipy, matplotlib, trimesh.

## Downloads needed (all blocked in the old environment)

- **Likeness mesh.** Sketchfab "Donald bust no shape keys" by shortlan, CC-BY, 656k faces, hand-modeled: https://sketchfab.com/3d-models/donald-bust-no-shape-keys-26f94485f4e244bbaa9c98fa492d06bd
  - Downloading needs a Sketchfab login, so Sam may upload the file himself.
  - Alternatives: jasonli0415 (1.44M faces), RenderHub imlegal ($39, 12M polys).
- **Anatomy layer.** One of:
  - BodyParts3D: https://dbarchive.biosciencedbc.jp/data/bodyparts3d/20110915/README_e.html
  - Z-Anatomy: https://github.com/Z-Anatomy/The-blend
  - SPL Head and Neck Atlas: https://openanatomy.org/atlas-pages/atlas-spl-head-and-neck.html
- **Ear, head and neck statistics.** ANSUR II CSV (https://calmcode.io/static/data/ergonomics.csv, or https://www.openlab.psu.edu/ansur2/). Columns: earlength, earbreadth, earprotrusion, headbreadth, tragiontopofhead, neckcircumference.
- **Reference photos.** Public-domain right-profile White House photos from Wikimedia Commons (category PD-USGov-POTUS).
- **Optional.** FLAME, DECA or the Universal Head Model, for a statistical skull and ear underneath the likeness.
- **House Task Force final report.** https://taskforce.house.gov/sites/evo-subsites/july13taskforce.house.gov/files/evo-media-document/12-5-2024-Final-Report-Redacted.pdf
  - Run `pdftotext` on pp. 43–47 ("Shots Fired") and pp. 128–148 (the Quantico lab visit: trajectories, fragments, casings).
  - This is the best unread lead on where each round went.

## What I was about to do next

1. Get the likeness mesh, then hand-refine the right ear. Targets: about 73 mm long, about 11 mm protrusion at the top, and the wound site 2 cm wide on the top of the helix.
2. Add the internal anatomy layer and label the regions: brain, brainstem, major neck vessels, spine. These are vital; the ear and soft tissue outside the skull are non-vital.
3. Pose the head for shot 1:
   - The AGR roof is at about Trump's 3 o'clock, and he had turned his head right and up toward the chart.
   - Measure yaw and pitch from video frames; 3DDFA_V2 can estimate head pose.
   - The line of fire bears about 195° (SSW) and drops about 0.6–1°.
4. Replace the 2D silhouette with ray-casting: run the `dispersion.py` samples through the posed 3D head with trimesh, for both head and chest aim, and classify each ray by the first vital structure it crosses.
5. Sensitivity runs over head yaw, σ, and bias.
6. Visuals for the article.

## Sam's working preferences

- Plain, direct language.
- One question at a time.
- Maximalist on quality.

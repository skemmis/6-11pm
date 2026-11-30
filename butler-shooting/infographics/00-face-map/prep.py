"""Build the face map section ("What are the chances he would get hit in the ear?").

Reads the 3D thread's files (read-only) and writes index.html and face.webp next to this script.

Inputs
- assets/dashboard/face_map_rel10.png and .json: what a bullet would do at every half-millimetre of the
  shooter's view at the shot (face 10 degrees short of the rifle, head level), 761 x 761 px centred on the aim point.
- results/speech_luck.json, quoted.face_map_areas: the shares of the 19 cm circle that the page quotes.
- face_raw.png: the fitted shortlan head and hair rendered in the same frame by tools/render_still.js.

The page point-samples the coded image every CELL_MM to make the coloured cells that fly into the pie.
The pie's slices are sized from the quoted shares, never from the sample.
"""
import base64, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
BS = Path("/mnt/project-files/butler-shooting")
CELL_MM = 3.0

meta = json.loads((BS / "assets/dashboard/face_map_rel10.json").read_text())
codes = np.array(Image.open(BS / "assets/dashboard/face_map_rel10.png"), dtype=np.uint8)
three = json.loads((BS / "results/speech_luck.json").read_text())["quoted"]["three_outcomes"]  # Sam, 2026-10-16: three outcomes, grazes count as serious
areas = {"ear_share_of_circle": three["area_circle_19cm"]["ear_only"], "serious_share_of_circle": three["area_circle_19cm"]["serious_wound_or_death"],
         "miss_share_of_circle": three["area_circle_19cm"]["miss"], "ear_share_of_head": three["area_head_alone"]["ear_only"], "circle_radius_cm": 19}
GROUP = {"miss": 0, "ear_only": 1, "skin_graze": 2, "serious": 3, "arm": 3}  # an arm inside the circle counts as serious here; there is none at this pose
cat_of_code = np.array([GROUP[meta["groups"][c]] for c in meta["codes"]], dtype=np.uint8)
cats = cat_of_code[codes]

half, mpp, R = meta["half_width_mm"], meta["mm_per_px"], meta["circle_radius_mm"]
n = int(np.floor(R / CELL_MM))
grid = np.full((2 * n + 1, 2 * n + 1), 255, dtype=np.uint8)  # 255 = outside the circle
for j in range(-n, n + 1):
    for i in range(-n, n + 1):
        u, v = i * CELL_MM, j * CELL_MM
        if u * u + v * v > R * R:
            continue
        col, row = int(round((u + half) / mpp)), int(round((half - v) / mpp))
        grid[n - j, n + i] = cats[row, col]
inside = grid[grid != 255]
print("cells", inside.size, "sample shares", {k: round(100 * float((inside == v).mean()), 2) for k, v in [("miss", 0), ("ear", 1), ("graze", 2), ("serious", 3)]})

# exact shares of the coded image inside the circle, as a check against the quoted ones
yy, xx = np.mgrid[0:codes.shape[0], 0:codes.shape[1]]
m = ((xx * mpp - half) ** 2 + (half - yy * mpp) ** 2) <= R * R
print("image shares", {k: round(100 * float((cats[m] == v).mean()), 2) for k, v in [("miss", 0), ("ear", 1), ("graze", 2), ("serious", 3)]}, "quoted", areas)

# the head is grey in this piece (assembly/CONTRACT.md, section 8): keep a little of the skin's warmth, no more
from PIL import ImageEnhance
face = Image.open(HERE / "face_raw.png").convert("RGBA").resize((1140, 1140), Image.LANCZOS)
alpha = face.getchannel("A")
face = ImageEnhance.Color(face.convert("RGB")).enhance(0.35).convert("RGBA")
face.putalpha(alpha)
face.save(HERE / "face.webp", "WEBP", quality=86, method=6)

pct = lambda s: float(s.rstrip("%"))
data = {
    "cellMM": CELL_MM, "n": n, "radiusMM": R,
    "codesPng": "data:image/png;base64," + base64.b64encode((BS / "assets/dashboard/face_map_rel10.png").read_bytes()).decode(),
    "catOfCode": cat_of_code.tolist(), "halfMM": half, "mmPerPx": mpp,
    "grid": base64.b64encode(grid.tobytes()).decode(),
    "shares": {"ear": pct(areas["ear_share_of_circle"]), "serious": pct(areas["serious_share_of_circle"]), "miss": pct(areas["miss_share_of_circle"])},
    "quote": dict(areas),
}
TEMPLATE = sys.argv[1] if len(sys.argv) > 1 else "template.html"  # proposal-template.html builds the proposal
OUT = HERE / (sys.argv[2] if len(sys.argv) > 2 else ".")
OUT.mkdir(exist_ok=True)
html = (HERE / TEMPLATE).read_text(encoding="utf-8").replace("__DATA__", json.dumps(data))
(OUT / "index.html").write_text(html, encoding="utf-8")
print("wrote index.html", len(html) // 1024, "KB; face.webp", (HERE / "face.webp").stat().st_size // 1024, "KB")

"""Data for piece two, "The Turn": the speech, his head turn, and what the first bullet's path would have done.

Reads (read-only):
- video/pose_track.csv: the video thread's face angle from the RSBN broadcast, 5 frames a second, in
  seconds before the first bullet arrived (t_s = 0). The track's rel uses the 3D thread's sign.
- results/speech_luck.json: the 3D thread's correction for the camera's bearing error (about +10 degrees,
  pinned by the wound) and the "how unusual" numbers.
- assets/dashboard/outcomes_by_turn.json and hitmaps/: outcome chances and shooter's-eye maps by turn.
- assets/dashboard/top_down_view.json: the first bullet's path in the torso frame.

Writes data.json and zones/zone_*.png next to this script.

The real bullet's path is fixed in the world (the torso frame), and the head turns about the top of the
second neck vertebra, as in the simulation. For each head turn we find where that path crosses the
shooter's-eye map, relative to the aim point (the centre of the posed skull), and read the outcome code.
At rel 0 the path lands in the middle of the right-ear-only zone, which is how the 3D thread chose it.
"""

import csv
import io
import json
from pathlib import Path

import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from track_smooth import smooth_track  # noqa: E402
B = Path("/mnt/project-files/butler-shooting")
DASH = B / "assets/dashboard"

PIVOT = np.array([0.0, -30.0, -15.0])
SKULL_C0 = np.array([-0.0025, 46.9214, -0.4071])  # skull bounding-box centre, neutral pose (head_model.glb)
CRACK_IN_CLIP_S = 382.017  # the clip starts 119.30 s into the RSBN file; the crack is at 501.317 s


def ry(deg):
    t = np.radians(deg)
    return np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])


def norm_rel(r):
    return r + 360 if r < -90 else r


def main():
    idx = json.loads((DASH / "hitmaps/index.json").read_text())
    codes = idx["codes"]
    maps = {m["rel_deg"]: m for m in idx["maps"]}
    rels = np.array(sorted(maps))
    arr = {r: np.array(Image.open(DASH / "hitmaps" / maps[r]["codes"])) for r in rels}
    path = json.loads((DASH / "top_down_view.json").read_text())["bullet"]["path_torso_frame_mm"]
    p0, d = np.array(path["start"]), np.array(path["direction"])

    def head_c(rel):
        return ry(-(90 - rel)) @ (SKULL_C0 - PIVOT) + PIVOT

    def path_uv(rel):
        hc = head_c(rel)
        s = (hc[0] - p0[0]) / d[0]
        p = p0 + s * d
        return float(p[2] - hc[2]), float(p[1] - hc[1])  # u = +z (shooter's right), v = up

    def path_code(rel):
        r = rels[np.argmin(abs(rels - min(180, max(-60, rel))))]
        u, v = path_uv(rel)
        col, row = int((u + 150) / 300 * 420), int((150 - (v + 25)) / 300 * 420)
        return codes[arr[r][row, col]] if 0 <= col < 420 and 0 <= row < 420 else "miss"

    def kind(c):
        if c.startswith("ear_only"):
            return "ear"
        return {"miss": "miss", "miss_hair": "miss"}.get(c, "kill")  # three outcomes (Sam, 2026-10-16): a skin graze is a serious wound

    luck = json.loads((B / "results/speech_luck.json").read_text())
    offset = luck["pitch_averaged"]["offset_posterior_mean"]

    out_tab = json.loads((DASH / "outcomes_by_turn.json").read_text())
    level = sorted([r for r in out_tab["rows"] if r["pitch_deg"] == 0 and r["roll_deg"] == 0], key=lambda r: r["rel_deg"])
    xs = np.array([r["rel_deg"] for r in level])
    ear = np.array([r["buckets"]["ear_only"] for r in level])
    graze = np.array([r["buckets"]["grazed"] for r in level])

    track = []
    for row in csv.DictReader(open(B / "video/pose_track.csv")):
        t, raw = float(row["t_s"]), float(row["rel_deg"])
        rel = norm_rel(raw + offset)
        if rel > 180:
            rel -= 360
        rr = norm_rel(rel)
        c = path_code(rr)
        track.append({"t": round(t, 2), "rel": round(rel, 1), "raw": raw,
                      "ear": round(float(np.interp(rr, xs, ear)), 5), "graze": round(float(np.interp(rr, xs, graze)), 5),
                      "path": kind(c), "code": c})

    # Sam (21:50): the page is now the top-down view and the timeline. It draws the smoothed head turn (shared
    # with piece three), so the path outcome is recomputed on that same smoothed turn.
    ear_curve = [{"rel": float(x), "ear": float(e_)} for x, e_ in zip(xs, ear)]
    (HERE / "track_raw.json").write_text(json.dumps({"track": track, "ear_curve": ear_curve}))  # unsmoothed, for piece three
    smooth = smooth_track(track, ear_curve)
    for p in smooth:
        c = path_code(norm_rel(p["rel"]))
        p["path"], p["code"] = kind(c), c
    track = smooth
    # The strip, readout and millimetre graph read the 3D thread's own trace (assets/dashboard/real_path_by_moment.json), the data
    # behind the quoted shares: each moment takes the outcome of the measured frame within 0.15 s, and moments
    # between measured frames (camera cuts) take the trace's outcome at the smoothed turn, rounded to a degree.
    trace = json.loads((DASH / "real_path_by_moment.json").read_text())
    ft = np.array([f[0] for f in trace["frames"]])
    kinds = {"ear_only": "ear", "grazed": "kill", "deeper": "kill", "missed": "miss"}  # the trace still names the old classes; grazed and deeper both count as Serious wound or death
    for p in track:
        i = int(np.argmin(abs(ft - p["t"])))
        deg = str(int(round(norm_rel(p["rel"]))) if norm_rel(p["rel"]) <= 180 else int(round(norm_rel(p["rel"]))) - 360)
        near = abs(ft[i] - p["t"]) <= 0.15
        p["strip"] = kinds[trace["frames"][i][2] if near else trace["by_rel_deg"][deg]]
        # the readout and the millimetre graph read the same trace: [gap to skull, gap to a serious wound] in mm
        p["gap"] = list(trace["frames"][i][3:5]) if near else trace["gap_by_rel_deg"][deg]
    pre_s = [p["strip"] for p in track if p["t"] < 0]
    print("strip shares before the shot:", {k: round(pre_s.count(k) / len(pre_s), 3) for k in ("ear", "graze", "kill", "miss")})
    pre = [p for p in track if p["t"] < 0]
    share = {k: round(sum(p["path"] == k for p in pre) / len(pre), 3) for k in ("ear", "graze", "kill", "miss")}
    print("frames", len(track), "real path outcome shares before the shot:", share)

    # Zone paint for each map: ear-only blue, graze green, transparent elsewhere.
    (HERE / "zones").mkdir(exist_ok=True)
    zone_files = {}
    for r in rels:
        c = arr[r]
        rgba = np.zeros(c.shape + (4,), np.uint8)
        e = (c == codes.index("ear_only_right")) | (c == codes.index("ear_only_left"))
        g = c == codes.index("graze_skin")
        rgba[e] = (42, 120, 214, 220)
        rgba[g] = (27, 175, 122, 220)
        name = f"zone_{'m' if r < 0 else 'p'}{abs(int(r)):03d}.png"
        Image.fromarray(rgba, "RGBA").save(HERE / "zones" / name, optimize=True)
        zone_files[str(int(r))] = name

    # How slim the margin was: the 3D thread's gap from the bullet's edge to his skull and to the nearest
    # tissue that counts as a serious wound, for the same fixed path, by head turn (assets/dashboard/margin_by_turn.json).
    mj = json.loads((B / "assets/dashboard/margin_by_turn.json").read_text())
    margin = {
        "real": {"skull_mm": mj["real_pose"]["skull_or_spine_mm"], "lethal_mm": mj["real_pose"]["lethal_mm"],
                 "rel_deg": mj["real_pose"]["rel_deg"]},
        "radius_mm": mj["bullet_radius_mm"],
        "rows": [[r["rel_deg"], r["skull_or_spine_mm"], r["lethal_mm"]] for r in mj["rows"]],
    }

    data = {
        "crack_in_clip_s": CRACK_IN_CLIP_S,
        "offset_deg": round(offset, 1),
        "track": track,
        "path_share_before_shot": share,
        "zones": zone_files,
        "map_half_mm": 150.0, "map_centre_below_skull_mm": 25.0,
        "skull_c0": SKULL_C0.tolist(), "pivot": PIVOT.tolist(),
        "path_torso": {"start": p0.tolist(), "direction": d.tolist()},
        "ear_curve": [{"rel": float(x), "ear": float(e_), "graze": float(g_)} for x, e_, g_ in zip(xs, ear, graze)],
        "quoted": luck["quoted"],
        "colours": json.loads((B / "dashboard/data.json").read_text())["model"]["colours"],
        "fire_dir_torso": [0.9999, -0.014, 0.0],
        "shots": [{"n": 1, "t": 0.0}, {"n": 2, "t": 0.857}, {"n": 3, "t": 1.537}],
        "margin": margin,
        # the shot-spread model's range, so the caption follows the 3D thread's choice (139 m solved, or 125-142 m)
        "range_m": json.loads((DASH / "dispersion.json").read_text())["range_m"],
    }
    (HERE / "data.json").write_text(json.dumps(data))
    print("wrote data.json", len(json.dumps(data)) // 1024, "KB")


if __name__ == "__main__":
    main()

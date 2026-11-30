import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
"""Data for piece three, "Moving Target": fire while his head turns through the speech.

Reuses piece two's track (02-speech/data.json, built by its prep.py from the video thread's track with the
3D thread's camera correction), piece one's coarse body map, and the 3D thread's shooter's-eye code maps for
every head turn, copied here as maps/codes_*.png. Writes data.json.

The head turn is smoothed for display (Sam, 2026-10-13 20:42: the model looked jumpy beside the video). The video
analysis reads his head 5 times a second and single readings jump by up to 10 degrees, so the page draws a robust
local-linear fit (Gaussian kernel, sigma 0.3 s, outlier readings down-weighted) on a 10-per-second grid. The fit
runs only inside stretches of readings no more than 0.6 s apart, so it never bridges a camera cutaway. The page
scores each shot against the same smoothed turn it draws.
"""
import base64
import json
import shutil
from pathlib import Path

import numpy as np

from track_smooth import smooth_track

HERE = Path(__file__).parent
B = Path("/mnt/project-files/butler-shooting")
DASH = B / "assets/dashboard"


def main():
    p2 = json.loads((B / "infographics/02-speech/data.json").read_text())
    idx = json.loads((DASH / "hitmaps/index.json").read_text())
    z = np.load(B / "infographics/01-ear-shot/map_rel+000_p+00_r+00.npz")
    remap = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 11], dtype=np.uint8)
    coarse = remap[z["coarse"]]
    coarse[coarse > 1] = np.where(np.isin(coarse[coarse > 1], [5, 11]), coarse[coarse > 1], 0)  # keep torso and arm only
    (HERE / "maps").mkdir(exist_ok=True)
    maps = {}
    for m in idx["maps"]:
        r = int(m["rel_deg"])
        name = f"codes_{'m' if r < 0 else 'p'}{abs(r):03d}.png"
        shutil.copy(DASH / "hitmaps" / m["codes"], HERE / "maps" / name)
        maps[str(r)] = name
    disp = json.loads((DASH / "dispersion.json").read_text())
    # piece two's unsmoothed track (its data.json now holds the smoothed one), smoothed here the same way
    p2raw = json.loads((B / "infographics/02-speech/track_raw.json").read_text())
    track = smooth_track(p2raw["track"], p2raw["ear_curve"])
    raw = np.array([p["rel"] for p in p2raw["track"]]); sm = np.interp([p["t"] for p in p2raw["track"]], [p["t"] for p in track], [p["rel"] for p in track])
    d = np.abs((raw - sm + 180) % 360 - 180)
    print("smoothed points", len(track), "raw", len(raw), "median |raw - smooth|", round(float(np.median(d)), 1), "90th", round(float(np.percentile(d, 90)), 1))
    pre = [p for p in track if p["t"] < 0]
    print("speech-average ear-only chance on the smoothed track", round(100 * float(np.mean([p["ear"] for p in pre])), 3), "% vs raw",
          round(100 * float(np.mean([p["ear"] for p in p2raw["track"] if p["t"] < 0])), 3), "%")
    data = {
        "crack_in_clip_s": p2["crack_in_clip_s"],
        "track": track,
        "codes": idx["codes"], "bucket": idx["bucket_of_code"], "maps": maps,
        "map_half_mm": 150.0, "map_px": 420, "map_centre_below_skull_mm": 25.0,
        "coarse": base64.b64encode(coarse.tobytes()).decode(), "coarseShape": list(coarse.shape),
        "coarseU0": float(z["cu"][0]), "coarseV0": float(z["cv"][0]), "coarseStep": 10.0,
        "dispersion": disp["priors"], "rangeM": disp["range_m"],
        "skull_c0": p2["skull_c0"], "pivot": p2["pivot"], "colours": p2["colours"], "fire_dir_torso": p2["fire_dir_torso"],
        "quoted": json.loads((B / "results/speech_luck.json").read_text())["quoted"],
        # RESULTS.md's "at his actual turn" table (video and wound combined, head held still at that turn)
        "at_turn": json.loads((B / "results/summary.json").read_text())["video_and_wound"]["given_estimated_pose"],
        "offset_deg": p2["offset_deg"],
    }
    (HERE / "data.json").write_text(json.dumps(data))
    print("wrote data.json", len(json.dumps(data)) // 1024, "KB;", len(maps), "maps")


if __name__ == "__main__":
    main()

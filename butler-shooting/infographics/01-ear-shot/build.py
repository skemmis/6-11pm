"""Build the "Only the Ear" interactive (piece one of the Butler infographic series).

Reads the 3D thread's dashboard exports (read-only) and writes index.html next to this script.

Inputs
- assets/dashboard/hitmaps/render_rel+000.png: the likeness through the rifle sight, face toward the rifle.
- assets/dashboard/hitmaps/codes_rel+000.png: the outcome code of every bullet path near the head
  (420 x 420 px, 300 mm wide, centred 25 mm below the middle of the skull), 3 mm graze rule.
- assets/dashboard/hitmaps/overlay_rel+000.png: those codes painted in the article's colours.
- The coarse body map (10 mm cells over the whole upper body) from the 3D thread's archived run
  maps_v1/map_rel+000_p+00_r+00.npz on branch claude/butler-3d-head-877knc. Only its torso and arm
  cells are used, outside the fine head map. Those cells did not change under the 3 mm rule.
  Its code list is older, so it is remapped to the current one ("minor_arm" -> "arm",
  "face" -> "deep_soft", "torso" moved).

Check (2026-10-13, head at rel 0, 125-142 m): sampling 3 million shots from dispersion.json through these two maps gives graze 1.85%,
ear only 1.04%, killed or seriously wounded 29.4% and miss 68.7%, against the outcome table's
1.88%, 1.045%, 29.4% and 68.7% for the same pose (outcomes_by_turn.json, rel 0).
"""

import base64
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
DASH = Path("/mnt/project-files/butler-shooting/assets/dashboard")
COARSE_NPZ = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "map_rel+000_p+00_r+00.npz"


def b64(path):
    return base64.b64encode(Path(path).read_bytes()).decode()


def main():
    idx = json.loads((DASH / "hitmaps/index.json").read_text())
    # The head is posed at the 3D thread's chosen view of the real turn (top_down_view.json rounds the video and
    # wound estimate to the nearest rendered turn), and every quoted figure comes from the 3D thread's files.
    REL = float(json.loads((DASH / "top_down_view.json").read_text())["pose"]["rel_deg"])
    codes = np.array(Image.open(DASH / f"hitmaps/codes_rel{int(REL):+04d}.png"), dtype=np.uint8)
    z = np.load(COARSE_NPZ)
    remap = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 11], dtype=np.uint8)
    coarse = remap[z["coarse"]]
    summary = json.loads((DASH / "charts/summary.json").read_text())
    rows = json.loads((DASH / "outcomes_by_turn.json").read_text())["rows"]
    shown = next(r for r in rows if r["rel_deg"] == REL and r["pitch_deg"] == 0 and r["roll_deg"] == 0)["buckets"]
    head = summary["headline"]
    speech_q = json.loads(Path("/mnt/project-files/butler-shooting/results/speech_luck.json").read_text())["quoted"]
    speech = speech_q["wound_corrected"]
    rng = json.loads((DASH / "dispersion.json").read_text())["range_m"]
    data = {
        "codes": idx["codes"],
        "bucket": idx["bucket_of_code"],
        "fine": base64.b64encode(codes.tobytes()).decode(),
        "fineN": int(codes.shape[0]),
        "fineHalf": 150.0,
        "fineCentreV": -25.0,
        "coarse": base64.b64encode(coarse.astype(np.uint8).tobytes()).decode(),
        "coarseShape": [int(coarse.shape[0]), int(coarse.shape[1])],
        "coarseU0": float(z["cu"][0]),
        "coarseV0": float(z["cv"][0]),
        "coarseStep": float(z["cu"][1] - z["cu"][0]),
        "dispersion": json.loads((DASH / "dispersion.json").read_text())["priors"],
        "rangeM": json.loads((DASH / "dispersion.json").read_text())["range_m"],
        "odds": {
            "shown": shown,
            "headline": summary["headline"],
        },
    }
    dash_model = json.loads(Path("/mnt/project-files/butler-shooting/dashboard/data.json").read_text())["model"]
    model = {"pivot_mm": dash_model["pivot_mm"], "fire_dir_torso": dash_model["fire_dir_torso"],
             "colours": dash_model["colours"], "rel": REL}
    html = (HERE / "template.html").read_text(encoding="utf-8")
    def one_in(p):  # rounded as RESULTS.md rounds it: unit below 100, 5 below 500, 10 above
        n = 1 / p
        r = 1 if n < 100 else 5 if n < 500 else 10
        return f"1 in {int(round(n / r) * r):,}"

    def deg(v):
        return f"{abs(round(v))} degree{'' if abs(round(v)) == 1 else 's'}"

    def side(v):
        return "straight at the rifle" if abs(v) < 0.5 else f"{deg(v)} {'short of' if v > 0 else 'past'} the rifle"

    lo, hi = summary["video_and_wound"]["posterior_rel_90pct"]
    median = round(np.log(0.5) / np.log(1 - head["ear_only"]))  # RESULTS.md: about 92 shots at his actual turn
    fill = {
        "__RANGE__": f"{rng[0]:.0f} metres" if rng[0] == rng[1] else f"{rng[0]:.0f} to {rng[1]:.0f} metres",
        "__RANGE_BETWEEN__": f"{rng[0]:.0f} metres" if rng[0] == rng[1] else f"{rng[0]:.0f} to {rng[1]:.0f} metres",
        "__FACING__": "his face " + speech_q["face_angle_at_shot"]["quote"],  # the 3D thread's ruling, 2026-10-15
        "__EAR_1IN__": one_in(head["ear_only"]), "__EAR_PCT__": f"{100 * head['ear_only']:.2f}%",
        # three outcomes (Sam, 2026-10-16): skin grazes count as serious wounds; quoted from speech_luck.json, not computed
        "__KILL_PCT__": speech_q["three_outcomes"]["at_his_turn"]["serious_wound_or_death"],
        "__MISS_PCT__": speech_q["three_outcomes"]["at_his_turn"]["miss"],
        "__MEDIAN__": str(median), "__MEAN_TRIES__": one_in(head["ear_only"])[5:],
        "__POSE_TEXT__": side(REL), "__SHOWN_1IN__": one_in(shown["ear_only"]),
        "__RANGE_TEXT__": f"from {side(lo)} to {side(hi).replace(' of the rifle', '').replace(' the rifle', '') if side(lo).endswith('the rifle') else side(hi)}",
        "__SPEECH_1IN__": speech["ear_only_speech_average_one_in"],
    }
    for k, v in fill.items():
        html = html.replace(k, v)
    html = html.replace("__MODEL__", json.dumps(model))
    html = html.replace("__DATA__", json.dumps(data))
    (HERE / "index.html").write_text(html)
    print("wrote", HERE / "index.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()

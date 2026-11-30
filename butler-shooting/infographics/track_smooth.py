"""Smoothing of the video thread's head-turn track for display, shared by pieces two and three.

The video analysis reads his head 5 times a second and single readings jump by up to 10 degrees, so the pages
draw a robust local-linear fit (Gaussian kernel, sigma 0.3 s, outlier readings down-weighted) on a 10-per-second
grid. The fit runs only inside stretches of readings no more than 0.6 s apart, so it never bridges a camera cutaway.
"""
import numpy as np


SIGMA_S, GAP_S, STEP_S = 0.3, 0.6, 0.1


def smooth_track(track, ear_curve):
    t = np.array([p["t"] for p in track]); y = np.array([p["rel"] for p in track], float)
    cut = np.where(np.diff(t) > GAP_S)[0] + 1
    ex = np.array([c["rel"] for c in ear_curve]); ey = np.array([c["ear"] for c in ear_curve])
    out = []
    for seg_t, seg_y in zip(np.split(t, cut), np.split(y, cut)):
        seg_y = np.degrees(np.unwrap(np.radians(seg_y)))  # a turn through his back (180 degrees) stays continuous
        grid = np.arange(np.ceil(seg_t[0] / STEP_S) * STEP_S, seg_t[-1] + 1e-9, STEP_S) if len(seg_t) > 1 else seg_t
        for q in grid:
            w = np.exp(-0.5 * ((seg_t - q) / SIGMA_S) ** 2); rob = np.ones_like(w)
            for _ in range(4):
                W = w * rob
                X = np.stack([np.ones_like(seg_t), seg_t - q], 1) if (W > 1e-3 * W.max()).sum() >= 2 else np.ones((len(seg_t), 1))
                b = np.linalg.lstsq(X * np.sqrt(W)[:, None], seg_y * np.sqrt(W), rcond=None)[0]
                rob = 1 / (1 + ((seg_y - X @ b) / 8.0) ** 2)
            r = (b[0] + 90) % 360 - 90  # back to the range -90 to 270
            r = r - 360 if r > 180 else r
            rr = r + 360 if r < -90 else r
            out.append({"t": round(float(q), 2), "rel": round(float(r), 1), "ear": round(float(np.interp(rr, ex, ey)), 5)})
    return out

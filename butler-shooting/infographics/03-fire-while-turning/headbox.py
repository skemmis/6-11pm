# Builds headbox.json: where Trump's head sits in speech.mp4, five times a second, for the small cropped
# broadcast in the corner of the sight (Sam, 2026-10-16). Source: the full 854 x 480 broadcast
# (Internet Archive item youtube-vDxodBcJNgQ) from 119.3 s, the same cut as speech.mp4, which is that
# frame's top 403 rows scaled by 640/854. The podium sign (purple) is found in each frame, then the red cap
# just above it; the box is smoothed over about two seconds. Frames with no sign (the camera cut away) are
# marked so the page can hide the inset.
# Usage: python3 headbox.py rsbn.mp4   (needs numpy and opencv-python-headless)
import sys, json, subprocess, numpy as np, cv2
W, H, FPS, START, DUR = 854, 480, 5, 119.3, 388
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(START), '-t', str(DUR), '-i', sys.argv[1], '-vf', f'fps={FPS}',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n = len(a)
sign, cap = [], []
for k in range(n):
    f = a[k, 120:404].astype(np.int16); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = ((b > r + 30) & (b > g + 50) & (b > 110) & (r > 60)).astype(np.uint8)
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    nl, lab, st, cen = cv2.connectedComponentsWithStats(m); best = None
    for j in range(1, nl):
        x, y, w, h, s = st[j]
        if w > 150 and w > 1.8 * h and s > 0.5 * w * h and (best is None or s > best[4]): best = [x, y + 120, x + w, y + h + 120, s]
    sign.append(best)
    if not best: cap.append(None); continue
    x0, y0, x1, y1, _ = best; w = x1 - x0; ex, ey = (x0 + x1) / 2, y0 - 0.62 * w
    X0, X1 = int(max(0, ex - 0.33 * w)), int(min(W, ex + 0.33 * w)); Yt, Yb = int(max(0, ey - 0.25 * w)), int(max(1, y0 - 0.35 * w))
    f = a[k, Yt:Yb, X0:X1].astype(np.int16); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = ((r > 150) & (r > g + 80) & (r > b + 60)).astype(np.uint8)
    nl, lab, st, cen = cv2.connectedComponentsWithStats(m); bc = None
    for j in range(1, nl):
        if st[j][4] < 0.004 * w * w: continue
        px, py = cen[j][0] + X0, cen[j][1] + Yt
        d = abs(px - ex) / w + 0.5 * abs(py - ey) / w - 0.002 * st[j][4] / w
        if bc is None or d < bc[0]: bc = (d, px, py)
    cap.append([ex + 0.07 * w, y0 - 0.69 * w, w])  # the sign alone places the head; the red-cap search above picked caps in the crowd behind him
def series(i):
    v = np.array([c[i] if c else np.nan for c in cap]); idx = np.arange(n); ok = ~np.isnan(v)
    v[~ok] = np.interp(idx[~ok], idx[ok], v[ok])
    p = np.pad(v, 5, mode='edge'); v = np.array([np.median(p[j:j + 11]) for j in range(n)])
    k = np.arange(-6, 7); g = np.exp(-k ** 2 / 8.0); g /= g.sum()
    return np.convolve(np.pad(v, 6, mode='edge'), g, 'valid')
cx, cy, cw = series(0), series(1), series(2)
side = 0.58 * cw; mid = cy + 0.15 * cw; S = 640 / 854
# a frame counts as on Trump when the sign was found within half a second either side
seen = np.array([c is not None for c in cap]); on = np.array([seen[max(0, k - 2):k + 3].any() for k in range(n)])
box = [[round(float((cx[k] - side[k] / 2) * S), 1), round(float((mid[k] - side[k] / 2) * S), 1), round(float(side[k] * S), 1), int(on[k])] for k in range(n)]
json.dump({'note': 'x, y, side in speech.mp4 pixels (640 x 302); last value 1 when the camera is on Trump', 'fps': FPS, 'box': box}, open('headbox.json', 'w'), separators=(',', ':'))
print(n, 'frames;', int(on.sum()), 'on Trump')

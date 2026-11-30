"""Turn a Trump still into a black-and-white manga panel, with a Super Saiyan power-up at level 1-3.
Usage: python3 powerup.py IMAGE MASK LEVEL OUT [crop x0,y0,x1,y1]
The mask (white = figure) comes from rembg's u2net_human_seg model."""
import sys, math, random
import numpy as np, cv2

img = cv2.imread(sys.argv[1]); mask = cv2.imread(sys.argv[2], 0); level = int(sys.argv[3]); out = sys.argv[4]
if len(sys.argv) > 5:
    x0, y0, x1, y1 = map(int, sys.argv[5].split(',')); img = img[y0:y1, x0:x1]; mask = mask[y0:y1, x0:x1]
H, W = mask.shape
# pad so the aura and hair have room above and around the figure
pad_t, pad_s = int(H * 0.35), int(W * 0.12)
img = cv2.copyMakeBorder(img, pad_t, 0, pad_s, pad_s, cv2.BORDER_REPLICATE)
mask = cv2.copyMakeBorder(mask, pad_t, 0, pad_s, pad_s, cv2.BORDER_CONSTANT, value=0)
H, W = mask.shape
m = (cv2.GaussianBlur(mask, (5, 5), 0) > 128).astype(np.uint8)
random.seed(level * 7 + 3); rng = np.random.default_rng(level)

# --- ink the figure: contrast, lines, three tones with a screentone for the middle
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
g = cv2.createCLAHE(2.0, (8, 8)).apply(g)
s = cv2.bilateralFilter(g, 9, 60, 9)
lines = cv2.adaptiveThreshold(cv2.medianBlur(s, 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 13, 6)
yy, xx = np.mgrid[0:H, 0:W]
period = max(5, W // 160)
dots = ((np.sin(xx * 2 * math.pi / period) * np.sin(yy * 2 * math.pi / period)) > 0.35).astype(np.uint8) * 255
tone = np.where(s < 55, 0, np.where(s < 125, 255 - (255 - dots), 255)).astype(np.uint8)
tone = np.where((s >= 55) & (s < 125), np.where(dots > 0, 0, 255), tone).astype(np.uint8)
fig = np.minimum(tone, lines)

# --- background: night, with white speed lines radiating from the head
canvas = np.zeros((H, W), np.uint8)
ys, xs = np.nonzero(m[: int(H * 0.75)])
top = ys.min(); hx = int(xs[ys < top + H * 0.06].mean())
head_r = int((xs[ys < top + H * 0.12].max() - xs[ys < top + H * 0.12].min()) / 2)
hy = top + head_r
if len(sys.argv) > 6:  # head override, in crop coordinates: x,y,r
    hx, hy, head_r = map(int, sys.argv[6].split(',')); hx += pad_s; hy += pad_t
top_y = hy - head_r
n_lines = [0, 40, 90, 160][level]
for i in range(n_lines):
    a = random.uniform(0, 2 * math.pi); r0 = random.uniform(head_r * 2.2, head_r * 3.5)
    r1 = max(H, W) * 1.2
    p0 = (int(hx + r0 * math.cos(a)), int(hy + r0 * math.sin(a))); p1 = (int(hx + r1 * math.cos(a)), int(hy + r1 * math.sin(a)))
    cv2.line(canvas, p0, p1, 255 if level < 3 else 200, random.choice([1, 1, 2, 3]), cv2.LINE_AA)

# --- aura: flame spikes rising off the silhouette, larger at each level
def flames(mm, length, count, jitter):
    layer = np.zeros((H, W), np.uint8)
    cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :]
    step = max(3, len(c) // count)
    pts = c[::step]
    cv2.fillPoly(layer, [c], 255)
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        if p[1] > H * 0.97 and q[1] > H * 0.97: continue
        mid = (p + q) / 2
        L = length * random.uniform(1 - jitter, 1 + jitter) * (1.25 if mid[1] < hy + head_r * 2 else 0.8)
        tip = (int(mid[0] + random.uniform(-0.35, 0.35) * L), int(mid[1] - L))
        cv2.fillPoly(layer, [np.array([p, q, tip], np.int32)], 255)
    return layer
if level >= 1:
    k = [0, 0.18, 0.4, 0.75][level] * min(head_r * 3, W * 0.35)
    outer = flames(cv2.dilate(m, np.ones((int(head_r * [0, .25, .45, .7][level]) | 1,) * 2, np.uint8)), k, [0, 40, 70, 110][level], 0.5)
    inner = flames(cv2.dilate(m, np.ones((int(head_r * [0, .1, .2, .3][level]) | 1,) * 2, np.uint8)), k * 0.55, [0, 40, 70, 110][level], 0.5)
    canvas = np.where(outer > 0, 120 if level < 3 else 170, canvas)
    edge = cv2.morphologyEx(outer, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    canvas = np.where(inner > 0, 255, canvas); canvas = np.where(edge > 0, 255, canvas)
    edge2 = cv2.morphologyEx(inner, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    canvas = np.where(edge2 > 0, 0, canvas)

# --- the figure, outlined in black ink
out_img = np.where(m > 0, fig, canvas).astype(np.uint8)
ol = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
out_img = np.where(ol > 0, 0, out_img)

# --- Super Saiyan hair: white spikes with black ink edges, from level 2
if level >= 2:
    n = [0, 0, 7, 9][level]; Lh = head_r * [0, 0, 1.1, 2.0][level]
    hair = []
    for i in range(n):
        a = math.pi * 1.08 + (i + 0.5) / n * math.pi * 0.84 + random.uniform(-0.06, 0.06)   # upper half of the head
        base_r = head_r * 0.85
        b1 = (hx + base_r * math.cos(a - 0.3), hy + base_r * math.sin(a - 0.3) * 1.05)
        b2 = (hx + base_r * math.cos(a + 0.3), hy + base_r * math.sin(a + 0.3) * 1.05)
        up = 0.55 + 0.45 * abs(math.sin(a))
        L = Lh * random.uniform(0.75, 1.25) * up
        tip = (hx + (base_r + L) * math.cos(a) + random.uniform(-.2, .2) * L * 0.4, hy + (base_r + L) * math.sin(a) - L * 0.35)
        hair.append(np.array([b1, tip, b2, (hx, top_y + head_r * 0.35)], np.int32))
    for poly in hair: cv2.fillPoly(out_img, [poly], 255)
    for poly in hair: cv2.polylines(out_img, [poly[:3]], False, 0, max(2, W // 400), cv2.LINE_AA)
    # strands
    for poly in hair:
        b = (poly[0] + poly[2]) / 2; t = poly[1]
        cv2.line(out_img, tuple(((b * 0.7 + t * 0.3)).astype(int)), tuple(((b * 0.25 + t * 0.75)).astype(int)), 0, 1, cv2.LINE_AA)

# --- crackling lightning at full power
if level == 3:
    for j in range(5):
        x, y = hx + random.choice([-1, 1]) * random.uniform(head_r * 2, head_r * 4), hy + random.uniform(-head_r, head_r * 4)
        pts = [(x, y)]
        for _ in range(6): x += random.uniform(-head_r * .5, head_r * .5); y += random.uniform(head_r * .2, head_r * .6); pts.append((x, y))
        cv2.polylines(out_img, [np.array(pts, np.int32)], False, 255, max(2, W // 350), cv2.LINE_AA)
cv2.imwrite(out, out_img)
print(out, out_img.shape, 'head', hx, hy, head_r)

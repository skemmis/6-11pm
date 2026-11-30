# Paints the cap red and adds the MAGA lettering (front) and the US flag (his left side) by projecting
# a flat design, laid out in (arc length around the crown, height), onto the cap's outer UV panels.
import sys, numpy as np, trimesh
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Image.MAX_IMAGE_PIXELS = None
src, glb, out = sys.argv[1], sys.argv[2], sys.argv[3]
N = 4096
col = np.asarray(Image.open(f'{src}/baseBallCap_color.jpeg').convert('RGB').resize((N, N), Image.LANCZOS)).astype(np.float32) / 255
# recolour: keep the fabric's light and shade, swap grey for the cap's red
lum = col.mean(2, keepdims=True); lum = lum / np.median(lum)
RED = np.array([0.74, 0.05, 0.08], np.float32)
img = np.clip(RED * lum ** 1.15, 0, 1)

# the design canvas: s = arc length (cap units) around the crown from the front centre, + toward his left (+x); y = height
S0, S1, Y0, Y1, R = -16.0, 16.0, 0.0, 6.0, 120   # R pixels per unit
W, H = int((S1 - S0) * R), int((Y1 - Y0) * R)
des = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(des)
font = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', int(1.1 * R))
def px(s, y): return ((s - S0) * R, (Y1 - y) * R)
def text(t, s, y, w):   # centred at (s, y), stretched to width w
    bb = font.getbbox(t); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    im = Image.new('RGBA', (tw + 8, th + 8), (0, 0, 0, 0)); ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=font, fill=(250, 248, 244, 255))
    im = im.resize((int(w * R), int(th * w * R / tw * 1.05)), Image.LANCZOS)
    x, yy = px(s, y); des.alpha_composite(im, (int(x - im.width / 2), int(yy - im.height / 2)))
text('MAKE AMERICA', 0, 2.95, 7.4)
text('GREAT AGAIN', 0, 1.7, 6.6)
# the flag on his left side panel, canton up and toward the front
fs, fy, fw, fh = 7.0, 1.55, 2.5, 1.32
x0, y0 = px(fs - fw / 2, fy + fh / 2); x1, y1 = px(fs + fw / 2, fy - fh / 2)
for i in range(13):
    d.rectangle([x0, y0 + (y1 - y0) * i / 13, x1, y0 + (y1 - y0) * (i + 1) / 13], fill=(178, 34, 52, 255) if i % 2 == 0 else (250, 248, 244, 255))
cw, ch = (x1 - x0) * 0.4, (y1 - y0) * 7 / 13
cx0 = x0   # canton toward the front: s grows toward his left, i.e. toward the back on this side, so the front edge is x0
d.rectangle([cx0, y0, cx0 + cw, y0 + ch], fill=(60, 59, 110, 255))
for r in range(9):
    for c in range(6 if r % 2 == 0 else 5):
        sx = cx0 + cw * ((c + (0.5 if r % 2 == 0 else 1.0)) / 6); sy = y0 + ch * (r + 0.5) / 9
        d.ellipse([sx - 2.2, sy - 2.2, sx + 2.2, sy + 2.2], fill=(250, 248, 244, 255))
d.rectangle([x0, y0, x1, y1], outline=(240, 236, 230, 255), width=3)   # the embroidered border
des = des.filter(ImageFilter.GaussianBlur(0.6))
D = np.asarray(des).astype(np.float32) / 255

# rasterise the outer crown panels in UV space and carry each texel's 3D point into the design
s = trimesh.load(glb); g = s.geometry['mainCap1']; v, uv, F = g.vertices, g.visual.uv, g.faces
fn = g.face_normals; cen = v[F].mean(1); outer = (fn[:, [0, 2]] * cen[:, [0, 2]]).sum(1) > 0
Rc = 4.6
P = np.stack([uv[:, 0] * N, (1 - uv[:, 1]) * N], 1)
cov = np.zeros((N, N), bool)
for f in np.where(outer)[0]:
    a, b, c = F[f]; pa, pb, pc = P[a], P[b], P[c]
    xmn, ymn = np.floor(np.minimum(np.minimum(pa, pb), pc)).astype(int); xmx, ymx = np.ceil(np.maximum(np.maximum(pa, pb), pc)).astype(int)
    xs, ys = np.meshgrid(np.arange(max(xmn, 0), min(xmx + 1, N)), np.arange(max(ymn, 0), min(ymx + 1, N)))
    q = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
    T = np.array([pb - pa, pc - pa]).T
    if abs(np.linalg.det(T)) < 1e-9: continue
    l = np.linalg.solve(T, (q - pa).T).T; w = np.c_[1 - l.sum(1), l]
    ok = (w > -0.01).all(1)
    if not ok.any(): continue
    q, w = q[ok].astype(int), w[ok]; X = w @ v[[a, b, c]]
    sd = np.arctan2(X[:, 0], X[:, 2]) * Rc; yd = X[:, 1]
    dx = np.clip(((sd - S0) * R).astype(int), 0, W - 1); dy = np.clip(((Y1 - yd) * R).astype(int), 0, H - 1)
    rgba = D[dy, dx]; al = rgba[:, 3:4]
    img[q[:, 1], q[:, 0]] = img[q[:, 1], q[:, 0]] * (1 - al) + rgba[:, :3] * al * (0.82 + 0.18 * lum[q[:, 1], q[:, 0]])
    cov[q[:, 1], q[:, 0]] = True
Image.fromarray((img * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS).save(f'{out}/cap_color.jpg', quality=88)
Image.open(f'{src}/baseBallCap_normal.tga.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(f'{out}/cap_normal.jpg', quality=90)
Image.open(f'{src}/baseBallCap_Roughness.tga.png').convert('L').resize((512, 512), Image.LANCZOS).save(f'{out}/cap_rough.jpg', quality=90)
des.save(f'{out}/design.png'); print('painted texels', cov.sum())

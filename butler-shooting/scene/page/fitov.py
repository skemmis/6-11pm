import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
real = Image.open('page/impact.png').convert('RGB')
m = Image.open('fit_model.png').convert('RGBA').resize(real.size, Image.BILINEAR)
a = np.asarray(m).astype(float); L = a[..., :3].mean(2) * (a[..., 3] / 255)
gx = np.zeros_like(L); gy = np.zeros_like(L); gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
e = np.hypot(gx, gy) > 25
r = np.asarray(real).copy() // 2 + 60; r[e] = [255, 40, 40]
im = Image.fromarray(r.astype(np.uint8)); d = ImageDraw.Draw(im)
if len(sys.argv) > 2: x, y = float(sys.argv[1]) * 1920, float(sys.argv[2]) * 1080; d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(0, 255, 255), width=3)
im.crop((760, 60, 1460, 760)).save('fit_ov.jpg')

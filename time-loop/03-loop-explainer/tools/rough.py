"""Rough up the Gemini manga panels to match the teaser montage: softer, warm, lifted blacks,
chroma shift, scan lines, grain and a little JPEG crunch.
Usage: python3 rough.py clean/loop-N.webp loop-N.webp SEED"""
import sys, io, numpy as np
from PIL import Image, ImageFilter
src, out, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
rng = np.random.default_rng(seed)
im = Image.open(src).convert('L'); W, H = im.size
im = im.resize((W // 3, H // 3), Image.BILINEAR).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(.8))  # lose the crisp edges
g = np.asarray(im, np.float32) / 255
g = .1 + .78 * g                                   # lifted blacks, dimmer whites
rgb = np.stack([g * 1.04, g * .98, g * .86], -1)    # warm tint, like the montage
rgb[..., 0] = np.roll(rgb[..., 0], 3, 1); rgb[..., 2] = np.roll(rgb[..., 2], -3, 1)   # chroma shift
for _ in range(0):                                 # tear bands: none baked in; the page animates them (they cut the oath panel oddly)
    y = rng.integers(0, H - 40); h = rng.integers(6, 26); dx = rng.integers(-18, 18)
    rgb[y:y + h] = np.roll(rgb[y:y + h], dx, 1)
rgb *= (1 - .12 * (np.arange(H) % 3 == 0))[:, None, None]   # scan lines
yy, xx = np.mgrid[0:H, 0:W]; v = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2); rgb *= (1 - .55 * v)[..., None]  # vignette
rgb += rng.normal(0, .045, (H, W, 1))              # grain
img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
b = io.BytesIO(); img.save(b, 'JPEG', quality=28); b.seek(0)       # compression crunch
Image.open(b).save(out, quality=80)

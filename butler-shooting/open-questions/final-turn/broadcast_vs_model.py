import sys, numpy as np, trimesh, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '/mnt/project-files/butler-shooting/video/scripts')
import bustlib as B
s = trimesh.load('/mnt/project-files/butler-shooting/assets/dashboard/head_model.glb')
parts = {}
for n in s.graph.nodes_geometry:
    T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); parts[g] = m
h = trimesh.load('/mnt/project-files/butler-shooting/assets/dashboard/hair.glb')
hair = [h.geometry[g].copy() for g in h.geometry]
ms = [(parts['skin'], (150, 170, 215)), (parts['ear_left'], (60, 60, 230))] + [(x, (200, 220, 235)) for x in hair]
def render(rel, W=320, sc=0.9):
    th = np.radians(89.7 - rel)
    c = np.array([np.sin(th), 0, np.cos(th)]); up = np.array([0, 1., 0]); right = np.cross(up, c)
    im = B.paint(ms, np.stack([right, up, c]), sc, (W / 2, W / 2 - 10), W, W, img=np.full((W, W, 3), 235, np.uint8))
    return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
sel = [(-24, 5), (-18, 14), (-0.0333, 13), (-3.52, -20), (-5.92, -24), (-6.52, -34)]
M = Image.new('RGB', (320 * len(sel), 640), 'white')
for i, (tt, rel) in enumerate(sel):
    f = Image.open(f'fr/h_{tt}.png').crop((900, 90, 1220, 410))
    d = ImageDraw.Draw(f); d.rectangle([0, 0, 200, 16], fill='black'); d.text((3, 2), f'{tt:.1f} s, track says {rel:+d}', fill='white')
    M.paste(f, (320 * i, 0))
    r = render(rel); d = ImageDraw.Draw(r); d.text((3, 2), f'model at {rel:+d}', fill='black')
    M.paste(r, (320 * i, 320))
M.save('cmp.png')

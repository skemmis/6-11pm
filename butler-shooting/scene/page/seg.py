import sys, numpy as np, cv2
from rembg import remove, new_session
from PIL import Image
name = sys.argv[1]
real = Image.open('page/impact.png').convert('RGB'); box = (480, 40, 1320, 920)
s = new_session(name)
m = remove(real.crop(box), session=s, only_mask=True)
full = np.zeros((1080, 1920), np.uint8); full[box[1]:box[3], box[0]:box[2]] = np.asarray(m)
cv2.imwrite(f'seg_{name}.png', full)
v = (np.asarray(real)[..., ::-1] * 0.4).astype(np.uint8); v[full > 128] = (v[full > 128] * 0.5 + np.array([0, 0, 127])).astype(np.uint8)
cv2.imwrite(f'segv_{name}.jpg', v[0:1000, 500:1600])

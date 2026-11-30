# white line drawing of Trump and the lectern from the real RSBN frame at the shot.
# The outline comes from GrabCut seeded by the fitted model's silhouette; the inner lines (face, collar, lapels, cap) are edges inside it.
import cv2, numpy as np
real = cv2.imread('page/impact.png'); H, W = real.shape[:2]
a = cv2.imread('fit_over.png', cv2.IMREAD_UNCHANGED)[..., 3]; a = cv2.resize(a, (W, H)); m = (a > 20).astype(np.uint8)
k = np.ones((5, 5), np.uint8)
sg = cv2.imread('seg_isnet-general-use.png', 0)   # rembg's isnet-general-use cut-out of the frame
seg = ((sg > 128) & (cv2.dilate(m, k, iterations=5) > 0)).astype(np.uint8); seg[915:] = 0
hb = np.zeros_like(seg); hb[100:330, 890:1140] = 1; seg[(sg > 128) & (hb > 0)] = 1   # the whole cap, brim included
seg[:618, :640] = 0   # left of his right hand only the lectern belongs to him (a man in a white shirt stands there)
seg[:, :548] = 0   # the lectern's left edge
seg = cv2.morphologyEx(seg, cv2.MORPH_OPEN, k, iterations=2)
n, lab, st, _ = cv2.connectedComponentsWithStats(seg, 8); seg = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
seg = (cv2.GaussianBlur(seg.astype(np.float32), (9, 9), 0) > 0.5).astype(np.uint8)
cs, _ = cv2.findContours(seg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
line = np.zeros((H, W), np.uint8)
for c in cs:
    c = cv2.approxPolyDP(c, 1.5, True); cv2.polylines(line, [c], True, 255, 3, cv2.LINE_AA)
g = cv2.cvtColor(real, cv2.COLOR_BGR2GRAY); g = cv2.bilateralFilter(g, 9, 40, 7)
e = cv2.Canny(g, 50, 130); inner = cv2.erode(seg, k, iterations=3); e[inner == 0] = 0; e[628:] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(e, 8); keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 30; e = (keep[lab] * 255).astype(np.uint8)
e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)), (3, 3), 0)
al = np.maximum(line, (e * 0.85).astype(np.uint8))
out = np.zeros((H, W, 4), np.uint8); out[..., 0] = 234; out[..., 1] = 242; out[..., 2] = 246; out[..., 3] = al
cv2.imwrite('page/trace_real.png', out)
v = (real * 0.35).astype(np.uint8); v[al > 60] = (255, 255, 255); cv2.imwrite('trace_real_view.jpg', v[0:1000, 500:1600])

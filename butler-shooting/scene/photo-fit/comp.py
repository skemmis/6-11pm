import sys, numpy as np
from PIL import Image, ImageFilter
pre, S, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
BA, BEHIND, BEHIND_MM = float(sys.argv[4]) if len(sys.argv)>4 else 0.72, 0.35, 70
ph=Image.open('/mnt/project-files/design/snowfall-open/fist-ap.png').convert('RGB')
W,H=976*S,549*S
phs=np.asarray(ph.resize((W,H),Image.LANCZOS)).astype(float)/255
def L(n): 
    im=Image.open(f'{pre}_{n}.png').convert('RGBA')
    if im.size!=(W,H): im=im.resize((W,H),Image.LANCZOS)
    return np.asarray(im).astype(float)/255
bone=L('bone'); lf=L('linefront')[...,3]; la=L('lineall')[...,3]
ba=np.asarray(Image.fromarray((bone[...,3]*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.35*S))).astype(float)/255
# skull over his face: the photo shows through at (1-BA), as his skin does over the skull on the opening
o=phs*(1-BA*ba[...,None])+bone[...,:3]*(BA*ba[...,None])
# the path: full strength until it enters his ear, then faint and fading behind it (row-wise fade below the ear point)
ey=int(263.2*S); yy=np.arange(H)[:,None]
px_per_mm=(289.5-263.2)/100*S
fade=np.clip(1-(yy-ey)/(BEHIND_MM*px_per_mm),0,1)*(yy>=ey)+ (yy<ey)
a=np.maximum(lf, BEHIND*(la-lf).clip(0))*fade
a=np.where(yy<ey, la, a)
red=np.array([226,67,42])/255
o=o*(1-a[...,None])+red*a[...,None]
Image.fromarray((o.clip(0,1)*255+0.5).astype('uint8')).save(out)

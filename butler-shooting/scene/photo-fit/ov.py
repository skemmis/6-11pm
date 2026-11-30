import sys
from PIL import Image, ImageFilter, ImageChops
pre=sys.argv[1]; S=2
ph=Image.open('/mnt/project-files/design/snowfall-open/fist-ap.png').convert('RGB').resize((976*S,549*S),Image.LANCZOS)
skin=Image.open(pre+'_skin.png').split()[3]
edge=skin.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>60 else 0)
bust=Image.open(pre+'_bust.png').convert('RGBA')
a=ph.copy().convert('RGBA'); b2=bust.copy(); b2.putalpha(bust.split()[3].point(lambda v:int(v*0.45)))
a.alpha_composite(b2)
a.paste((0,255,0),mask=edge)
box=(380*S,170*S,580*S,330*S)
a.crop(box).resize((800,640)).save(pre+'_ov.png')

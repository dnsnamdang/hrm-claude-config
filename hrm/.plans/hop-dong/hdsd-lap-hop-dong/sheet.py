import sys, os
from PIL import Image, ImageDraw
d = sys.argv[1]; out = sys.argv[2]; files = sorted(f for f in os.listdir(d) if f.endswith('.png') and not f.startswith('_'))
if len(sys.argv) > 3: files = [f for f in files if f.startswith(tuple(sys.argv[3].split(',')))]
W = 720; cols = 3; ims = []
for f in files:
    im = Image.open(os.path.join(d, f)).convert('RGB'); im.thumbnail((W, 2000)); c = Image.new('RGB', (W, im.height + 24), 'white'); c.paste(im, (0, 24)); ImageDraw.Draw(c).text((4, 4), f, fill='red'); ims.append(c)
rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]
H = sum(max(x.height for x in r) for r in rows); S = Image.new('RGB', (W*cols, H), '#888'); y = 0
for r in rows:
    for k, x in enumerate(r): S.paste(x, (k*W, y))
    y += max(x.height for x in r)
S.save(out); print(out, len(files))

import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
fg = Image.open(src).convert('RGBA')
w, h = fg.size
bg = Image.new('RGBA', (w, h))
px = bg.load()
for y in range(h):                          # soft studio gradient
    t = y / h
    c = tuple(int(a + (b - a) * t) for a, b in zip((246, 247, 250), (226, 229, 236)))
    for x in range(w):
        px[x, y] = (*c, 255)
Image.alpha_composite(bg, fg).convert('RGB').save(dst)

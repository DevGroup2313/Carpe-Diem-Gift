"""the two flags, drawn flat for the cloth: the French tricolour (2:3) and the Union Flag (its true layout, 1:2 cut to 2:3)"""
from PIL import Image, ImageDraw
import sys
W, H = 1200, 800
im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W / 3, H), fill=(0, 38, 122)); d.rectangle((2 * W / 3, 0, W, H), fill=(206, 17, 38)); im.save(sys.argv[1] + '/fr.png')
# the Union Flag: 60 by 30 units; white saltire 6, red saltire 2 counterchanged, white cross 10, red cross 6
k = 40; w, h = 60 * k, 30 * k
im = Image.new('RGB', (w, h), (1, 33, 105)); d = ImageDraw.Draw(im)
def band(p, q, t, c):
    import math
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * t / 2, dx / L * t / 2
    d.polygon([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)], fill=c)
band((0, 0), (w, h), 6 * k, (255, 255, 255)); band((w, 0), (0, h), 6 * k, (255, 255, 255))
red = Image.new('L', (w, h), 0); r = ImageDraw.Draw(red)
import math
def half(p, q, side):
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * 2 * k * side, dx / L * 2 * k * side
    r.polygon([p, q, (q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny)], fill=255)
c = (w / 2, h / 2)
half((0, 0), c, 1); half(c, (w, h), -1); half((w, 0), c, 1); half(c, (0, h), -1)
im.paste((200, 16, 46), mask=red); d = ImageDraw.Draw(im)
d.rectangle((w / 2 - 5 * k, 0, w / 2 + 5 * k, h), fill=(255, 255, 255)); d.rectangle((0, h / 2 - 5 * k, w, h / 2 + 5 * k), fill=(255, 255, 255))
d.rectangle((w / 2 - 3 * k, 0, w / 2 + 3 * k, h), fill=(200, 16, 46)); d.rectangle((0, h / 2 - 3 * k, w, h / 2 + 3 * k), fill=(200, 16, 46))
x = (w - h * 1.5) / 2; im.crop((int(x), 0, int(w - x), h)).resize((W, H), Image.LANCZOS).save(sys.argv[1] + '/uk.png')

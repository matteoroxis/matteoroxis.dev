"""Generate og-image.png, apple-touch-icon.png and favicon.ico from avatar.webp.

Usage (from anywhere):  python tools/make_assets.py [site_root]
site_root defaults to the folder above this script. Requires Pillow and the
Windows fonts Segoe UI Bold, Georgia Italic and Consolas.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = "C:/Windows/Fonts/"
BG = (11, 13, 16); LINE = (31, 38, 46); FG = (238, 241, 244); MUTED = (138, 148, 160)
ACC = (198, 243, 107); ACC2 = (107, 227, 243)

def font(name, size):
    return ImageFont.truetype(F + name, size)

# ---------- OG image 1200x630 ----------
W, H = 1200, 630
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
# blueprint grid, fading downwards
grid = Image.new("RGB", (W, H), BG); gd = ImageDraw.Draw(grid)
for x in range(0, W, 48): gd.line([(x, 0), (x, H)], fill=LINE)
for y in range(0, H, 48): gd.line([(0, y), (W, y)], fill=LINE)
mask = Image.new("L", (W, H)); md = ImageDraw.Draw(mask)
for y in range(H): md.line([(0, y), (W, y)], fill=int(150 * max(0, 1 - y / (H * .8))))
img.paste(grid, (0, 0), mask)
# soft accent glow bottom-right
glow = Image.new("RGB", (W, H), BG); ImageDraw.Draw(glow).ellipse([700, 330, 1400, 900], fill=(40, 60, 30))
glow = glow.filter(ImageFilter.GaussianBlur(120))
img = Image.blend(img, glow, .5); d = ImageDraw.Draw(img)

# avatar with gradient ring
S = 132
ring = Image.new("RGB", (S + 8, S + 8)); rd = ImageDraw.Draw(ring)
for x in range(S + 8):
    t = x / (S + 8); rd.line([(x, 0), (x, S + 8)], fill=tuple(int(ACC[i] * (1 - t) + ACC2[i] * t) for i in range(3)))
rm = Image.new("L", ((S+8)*4,)*2); ImageDraw.Draw(rm).ellipse([0, 0, (S+8)*4-1, (S+8)*4-1], fill=255); rm = rm.resize(ring.size, Image.LANCZOS)
img.paste(ring, (80, 80), rm)
av = Image.open(os.path.join(root, "avatar.webp")).convert("RGB").resize((S, S), Image.LANCZOS)
am = Image.new("L", (S*4, S*4)); ImageDraw.Draw(am).ellipse([0, 0, S*4 - 1, S*4 - 1], fill=255); am = am.resize((S, S), Image.LANCZOS)
img.paste(av, (84, 84), am)

d.text((240, 112), "Matteo Rossi", font=font("segoeuib.ttf", 40), fill=FG)
d.text((242, 166), "Senior Solution Architect · Bologna", font=font("consola.ttf", 24), fill=MUTED)

# headline: (text, serif?) segments, word-wrapped to the card width
HEADLINE = [("Architecture for what gets built next and", False), ("what's running today", True), (".", False)]
h1 = font("segoeuib.ttf", 64); ser = font("georgiai.ttf", 68)
words = [(w, it) for txt, it in HEADLINE for w in (txt.split(" ") if txt != "." else ["."])]
lines, cur, MAXW = [], [], W - 160
def width(ws): return sum(d.textlength(w + " ", font=ser if it else h1) for w, it in ws)
for w in words:
    if w[0] == "." or not cur or width(cur + [w]) <= MAXW: cur.append(w)
    else: lines.append(cur); cur = [w]
lines.append(cur)
y = 290
for ln in lines:
    x = 80
    for i, (w, it) in enumerate(ln):
        nxt = ln[i + 1][0] if i + 1 < len(ln) else ""
        d.text((x, y + (-4 if it else 0)), w, font=ser if it else h1, fill=ACC if it else FG)
        x += d.textlength(w + ("" if nxt == "." else " "), font=ser if it else h1)
    y += 84

d.ellipse([80, 545, 94, 559], fill=ACC)
d.text((108, 538), "matteoroxis.dev", font=font("consola.ttf", 24), fill=MUTED)
img.save(os.path.join(root, "og-image.png"), optimize=True)

# ---------- icons: pulsing-dot logo on dark ----------
def icon(size):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); id_ = ImageDraw.Draw(im)
    id_.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * .22), fill=BG + (255,))
    r = s * .2
    halo = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([s/2 - r*1.6, s/2 - r*1.6, s/2 + r*1.6, s/2 + r*1.6], fill=ACC + (90,))
    im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(s * .06)))
    ImageDraw.Draw(im).ellipse([s/2 - r, s/2 - r, s/2 + r, s/2 + r], fill=ACC + (255,))
    return im.resize((size, size), Image.LANCZOS)

# apple-touch-icon: opaque, iOS rounds corners itself
ati = Image.new("RGB", (180, 180), BG); ati.paste(icon(180), (0, 0), icon(180))
ati.save(os.path.join(root, "apple-touch-icon.png"), optimize=True)
icon(48).save(os.path.join(root, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
print("ok")

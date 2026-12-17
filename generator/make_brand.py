"""Pesum Manam brand assets: profile picture (1080x1080), logo PNG (transparent), cover (1640x624)."""
import math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_signs as M
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand")
FX, FB, FM = M.FONT_X, M.FONT_B, M.PF + "fonts/NotoSansTamil-Medium.ttf"
GOLD = M.GOLD

def radial(w, h, cx, cy, rad, c0=(34, 104, 78), c1=(4, 18, 14)):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    k = np.clip(np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / rad, 0, 1) ** 0.9
    img = np.array(c0, np.float32) * (1 - k[..., None]) + np.array(c1, np.float32) * k[..., None]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert("RGBA")

def mark(size):
    """Speech bubble outline with the sprout character's face inside, transparent bg."""
    S = 4; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = int(s * 0.04)
    d.rounded_rectangle([s * 0.10, s * 0.10, s * 0.90, s * 0.78], radius=int(s * 0.24), outline=GOLD + (255,), width=w)
    d.polygon([(s * 0.28, s * 0.755), (s * 0.22, s * 0.94), (s * 0.46, s * 0.77)], fill=GOLD + (255,))
    M.draw_head(d, im, s * 0.5, s * 0.50, s * 0.185, 0.0)
    return im.resize((size, size), Image.LANCZOS)

def glow(img, x, y, r, a):
    img.alpha_composite(M.glow_sprite(r, M.GLOWC, a), (int(x - r), int(y - r)))

def ctext(d, cx, y, s, f, col):
    w = d.textlength(s, font=f); d.text((cx - w / 2, y), s, font=f, fill=col)

# profile picture
pp = radial(1080, 1080, 540, 470, 760)
glow(pp, 540, 390, 340, 0.35)
mk = mark(600); pp.alpha_composite(mk, (240, 90))
d = ImageDraw.Draw(pp)
ctext(d, 540, 700, "பேசும் மனம்", ImageFont.truetype(FX, 100), (246, 242, 234))
pp.convert("RGB").save(f"{OUT}/pesum-manam-profile-1080.png")
# transparent logo for reels
lg = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); lg.alpha_composite(mark(600))
lg.save(f"{OUT}/pesum-manam-mark.png")
tl = Image.new("RGBA", (1200, 260), (0, 0, 0, 0)); tl.alpha_composite(mark(260), (0, 0))
d = ImageDraw.Draw(tl); d.text((270, 55), "பேசும் மனம்", font=ImageFont.truetype(FX, 96), fill=(246, 242, 234, 255))
tl = tl.crop(tl.getbbox()); tl.save(f"{OUT}/pesum-manam-logo-wide.png")
# cover 1640x624 (keep key content in the centre: FB crops differently on mobile)
cv = radial(1640, 624, 820, 300, 1000)
y, x = np.mgrid[0:624, 0:1640]
glow(cv, 410, 330, 300, 0.30)
J = M.place(M.walk(0, 1.1), M.flat)
lay = Image.new("RGBA", (M.W * M.SS, (M.LY1 - M.LY0) * M.SS), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
J = M.place(M.walk(540, 1.1), M.flat); M.draw_figure(dd, lay, J)
fig = lay.resize((M.W, M.LY1 - M.LY0), Image.LANCZOS)
bb = fig.getbbox(); fig = fig.crop(bb)
sc = 380 / fig.height; fig = fig.resize((int(fig.width * sc), 380), Image.LANCZOS)
fx, fy = 410 - fig.width // 2, 500 - 380
cv.alpha_composite(fig, (fx, fy))
refl = fig.transpose(Image.FLIP_TOP_BOTTOM); a = np.asarray(refl.getchannel("A"), np.float32)
a *= np.linspace(0.3, 0, refl.height)[:, None]; refl.putalpha(Image.fromarray(a.astype(np.uint8)))
cv.alpha_composite(refl.filter(ImageFilter.GaussianBlur(2)), (fx, 500))
d = ImageDraw.Draw(cv)
d.line([(280, 500), (1360, 500)], fill=(150, 220, 180, 90), width=2)
d.text((580, 215), "பேசும் மனம்", font=ImageFont.truetype(FX, 92), fill=(246, 242, 234))
d.text((584, 350), "ஒவ்வொரு நாளும் மனதோடு ஒரு பேச்சு", font=ImageFont.truetype(FM, 34), fill=GOLD)
cv.convert("RGB").save(f"{OUT}/pesum-manam-cover-1640x624.png")
print("ok")

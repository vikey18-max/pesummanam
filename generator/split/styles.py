"""Two voiced reel styles for Pesum Manam, drawn fully in code.
  ink   : black ink stick figures on cream paper   (emotional reels)
  match : a matchstick character with arms and legs (psychology reels)
A reel is: hook, 4 content scenes, outro. Scene lengths come from the voice clip.
Usage: python3 styles.py spec.json out.mp4      (STILLS=0,3,6 -> PNG previews in /tmp/styles)
spec: {"style":"ink"|"match","scenes":[{"fn":"ink_hook","dur":3.2,"text":"..."}, ...],"voice":"clip.wav"}
"""
import json, math, os, subprocess, sys
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_story as MS

W, H, FPS = 1080, 1920, 30
GY, K = 1240, 1.45
INK = MS.INK
clamp, ease, lerp = MS.clamp, MS.ease, MS.lerp
THEME = {
    "ink": dict(text=(38, 26, 20, 255), dot=(0.15, 0.10, 0.08), dot_off=(0.15, 0.10, 0.08, 0.25)),
    "match": dict(text=(247, 238, 220, 255), dot=(1.0, 0.68, 0.25), dot_off=(1, 1, 1, 0.22)),
}
WOOD, WOOD_D, HEADC, HEAD_D, LIMB = (0.90, 0.78, 0.58), (0.45, 0.31, 0.18), (0.80, 0.24, 0.18), (0.42, 0.10, 0.08), (0.93, 0.85, 0.70)


# ---------------- backgrounds ----------------
def bg_ink():
    surf, buf = MS.to_surface(MS.make_paper())
    cr = cairo.Context(surf); rng = np.random.default_rng(11)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for wdt, jit, al in ((4.5, 1.6, 1.0), (2.0, 3.5, 0.5)):
        cr.set_line_width(wdt); cr.set_source_rgba(*INK, al); x = -10; cr.move_to(x, GY)
        while x < W + 10:
            x += 26; cr.line_to(x, GY + rng.normal(0, jit))
        cr.stroke()
    cr.set_source_rgba(*INK, 0.85)
    for _ in range(22):
        x = rng.random() * W; cr.set_line_width(2.6)
        for k in (-1, 0, 1):
            cr.move_to(x + k * 4, GY + 2); cr.curve_to(x + k * 6, GY - 8, x + k * 11, GY - 16, x + k * 14, GY - 20 - rng.random() * 10); cr.stroke()
    cr.set_source_rgba(*INK, 0.45)
    for _ in range(150):
        x = rng.random() * W; y = GY + 12 + rng.random() ** 1.6 * 200
        cr.set_line_width(2.0); cr.move_to(x, y); cr.line_to(x + rng.random() * 12, y); cr.stroke()
    return surf, buf


def bg_match():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(np.sqrt(((x - W / 2) / 900) ** 2 + ((y - 1000) / 1150) ** 2), 0, 1) ** 1.1
    img = np.array([74, 50, 40], np.float32) * (1 - k[..., None]) + np.array([16, 11, 11], np.float32) * k[..., None]
    fl = y > GY
    img[fl] = img[fl] * 0.72 + np.array([10, 6, 4], np.float32)
    img += (np.exp(-((y - GY) ** 2) / 8.0) * np.exp(-((x - W / 2) ** 2) / (2 * 380 ** 2)))[..., None] * np.array([120, 84, 50], np.float32)
    img *= (1 - 0.3 * np.clip((260 - y) / 260, 0, 1))[..., None]
    img += np.random.default_rng(3).normal(0, 2.0, (H, W, 1))
    return MS.to_surface(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)))


# ---------------- poses ----------------
def vec(p, ang, L):
    a = math.radians(ang); return (p[0] + L * math.sin(a), p[1] + L * math.cos(a))


BASE = dict(x=540, torso=0, fua=12, ffa=5, bua=-12, bfa=-5, fth=10, fsh=4, bth=-10, bsh=-4)
def pose(**kw): P = dict(BASE); P.update(kw); return P


def mix(A, B, t):
    t = ease(t); return {k: lerp(A.get(k, B.get(k, 0)), B.get(k, A.get(k, 0)), t) for k in set(A) | set(B)}


def walk(x, ph, amp=24, torso=-4):
    s = math.sin(ph)
    return pose(x=x, torso=torso, fth=amp * s, fsh=amp * s - 18 * max(0, -math.sin(ph + 0.9)) - 4, bth=-amp * s,
                bsh=-amp * s - 18 * max(0, math.sin(ph + 0.9)) - 4, fua=-22 * s, ffa=-22 * s + 14, bua=22 * s, bfa=22 * s + 14)


def joints(P, k=K, gy=GY):
    hip = (P["x"], 0.0); up = 180 + P.get("torso", 0)
    J = {"hip": hip, "neck": vec(hip, up, 96 * k), "sh": vec(hip, up, 82 * k), "head": vec(hip, up + P.get("nod", 0), 121 * k)}
    for s in ("f", "b"):
        e = vec(J["sh"], P[s + "ua"], 46 * k); J[s + "el"] = e; J[s + "ha"] = vec(e, P[s + "fa"], 44 * k)
        kn = vec(hip, P[s + "th"], 56 * k); J[s + "kn"] = kn; J[s + "ft"] = vec(kn, P[s + "sh"], 56 * k)
    dy = (gy - P["hipy"] * k) if "hipy" in P else gy - 8 * k - max(J["fft"][1], J["bft"][1]) - P.get("lift", 0)
    return {n: (x, y + dy) for n, (x, y) in J.items()}


def path(cr, pts, w):
    cr.set_line_width(w); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()


def draw_ink(cr, J, k=K, a=1.0):
    cr.set_source_rgba(*INK, a); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    path(cr, [J["sh"], J["bel"], J["bha"]], 15 * k); path(cr, [J["hip"], J["bkn"], J["bft"]], 17 * k)
    path(cr, [J["hip"], J["neck"]], 21 * k)
    path(cr, [J["hip"], J["fkn"], J["fft"]], 17 * k); path(cr, [J["sh"], J["fel"], J["fha"]], 15 * k)
    for s in ("f", "b"):
        fx, fy = J[s + "ft"]; path(cr, [(fx - 2, fy + 2), (fx + 20 * k, fy + 3)], 13 * k)
    cr.arc(J["head"][0], J["head"][1], 31 * k, 0, 2 * math.pi); cr.fill()


def flame(cr, x, y, s, t, a):
    if a <= 0: return
    g = cairo.RadialGradient(x, y - 30 * s, 5, x, y - 30 * s, 190 * s)
    g.add_color_stop_rgba(0, 1, 0.72, 0.3, 0.42 * a); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
    cr.set_source(g); cr.arc(x, y - 30 * s, 190 * s, 0, 2 * math.pi); cr.fill()
    for sc, col in ((1.0, (1.0, 0.56, 0.16)), (0.62, (1.0, 0.86, 0.42)), (0.3, (1.0, 0.97, 0.82))):
        hgt = 118 * s * sc * (1 + 0.07 * math.sin(t * 17 + sc * 5)); wd = 40 * s * sc; sway = 9 * s * math.sin(t * 11 + sc * 3)
        cr.move_to(x, y + 6 * s); cr.curve_to(x - wd, y - hgt * 0.2, x - wd * 0.7 + sway * 0.4, y - hgt * 0.65, x + sway, y - hgt)
        cr.curve_to(x + wd * 0.7 + sway * 0.4, y - hgt * 0.65, x + wd, y - hgt * 0.2, x, y + 6 * s)
        cr.set_source_rgba(*col, a); cr.fill()


def draw_match(cr, J, k=K, t=0.0, fire=0.0, face=1, a=1.0, sleep=False):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    def limb(pts, hand=True):
        cr.set_source_rgba(*WOOD_D, a); path(cr, pts, 13 * k); cr.set_source_rgba(*LIMB, a); path(cr, pts, 8 * k)
        if hand:
            cr.set_source_rgba(*WOOD_D, a); cr.arc(pts[-1][0], pts[-1][1], 9.5 * k, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(*LIMB, a); cr.arc(pts[-1][0], pts[-1][1], 7 * k, 0, 2 * math.pi); cr.fill()
    def leg(s):
        limb([J["hip"], J[s + "kn"], J[s + "ft"]], hand=False); fx, fy = J[s + "ft"]
        cr.set_source_rgba(*WOOD_D, a); path(cr, [(fx - 2, fy + 2), (fx + face * 20 * k, fy + 3)], 15 * k)
        cr.set_source_rgba(*LIMB, a); path(cr, [(fx - 2, fy + 2), (fx + face * 20 * k, fy + 3)], 10 * k)
    limb([J["sh"], J["bel"], J["bha"]]); leg("b")
    hx, hy = J["head"]
    body = [(J["hip"][0], J["hip"][1] + 6 * k), (lerp(J["neck"][0], hx, 0.5), lerp(J["neck"][1], hy, 0.5))]
    cr.set_source_rgba(*WOOD_D, a); path(cr, body, 37 * k); cr.set_source_rgba(*WOOD, a); path(cr, body, 30 * k)
    cr.set_source_rgba(1, 0.95, 0.8, 0.35 * a); path(cr, [(body[0][0] - 7 * k, body[0][1] - 4), (body[1][0] - 7 * k, body[1][1] + 30 * k)], 5 * k)
    leg("f"); limb([J["sh"], J["fel"], J["fha"]])
    flame(cr, hx, hy - 36 * k, k, t, fire * a)
    cr.save(); cr.translate(hx, hy); cr.scale(1, 1.22)
    cr.set_source_rgba(*HEAD_D, a); cr.arc(0, 0, 36 * k, 0, 2 * math.pi); cr.fill()
    lit = clamp(fire)
    cr.set_source_rgba(lerp(HEADC[0], 0.98, lit * 0.5), lerp(HEADC[1], 0.5, lit * 0.6), lerp(HEADC[2], 0.2, lit * 0.3), a); cr.arc(0, 0, 32 * k, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.22 * a); cr.arc(-11 * k, -13 * k, 10 * k, 0, 2 * math.pi); cr.fill()
    cr.restore()
    blink = sleep or (t % 3.3) > 3.15
    for off in (-0.02, 0.46):
        ex, ey = hx + face * 32 * k * off + face * 3 * k, hy + 2 * k
        if blink:
            cr.set_source_rgba(0.12, 0.06, 0.05, a); cr.set_line_width(3.2 * k); cr.arc(ex, ey - 2 * k, 6 * k, 0.15 * math.pi, 0.85 * math.pi); cr.stroke()
        else:
            cr.set_source_rgba(1, 1, 1, a); cr.arc(ex, ey, 8 * k, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(0.12, 0.06, 0.05, a); cr.arc(ex + face * 2 * k, ey + 0.5 * k, 4.2 * k, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.12, 0.06, 0.05, a); cr.set_line_width(3 * k)
    mx = hx + face * 9 * k; cr.arc(mx, hy + 14 * k, 8 * k, 0.15 * math.pi, 0.85 * math.pi); cr.stroke()


_LAB = {}
def label(s, size, col):
    key = (s, size, col)
    if key not in _LAB:
        f = MS.load_font(size); d = ImageDraw.Draw(Image.new("RGBA", (8, 8))); w = int(d.textlength(s, font=f)) + 20
        im = Image.new("RGBA", (w, int(size * 1.9)), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 4), s, font=f, fill=col)
        im = im.crop(im.getbbox()); _LAB[key] = MS.to_surface(im)
    return _LAB[key][0]


def put(cr, surf, cx, cy, a=1.0, sc=1.0):
    if sc < 0.02 or a <= 0: return
    cr.save(); cr.translate(cx, cy); cr.scale(sc, sc); cr.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2); cr.paint_with_alpha(clamp(a)); cr.restore()


def pop(t, t0, d=0.3):  # 0 -> overshoot -> 1
    u = clamp((t - t0) / d); return 0 if u <= 0 else 1 + 0.25 * math.sin(u * math.pi) * (1 - u) if u < 1 else 1


def heart(cr, x, y, r, a, col=(0.80, 0.22, 0.20), fill=True):
    cr.new_path()
    for i in range(41):
        u = 2 * math.pi * i / 40; hx = 16 * math.sin(u) ** 3; hy = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
        (cr.move_to if i == 0 else cr.line_to)(x + hx * r / 16, y + hy * r / 16)
    cr.close_path(); cr.set_source_rgba(*col, a)
    if fill: cr.fill()
    else: cr.set_line_width(4); cr.stroke()


def bubble(cr, x, y, w, h, a, tail=-1, col=INK, fillc=(0.96, 0.92, 0.84)):
    if w < 4 or h < 4: return
    cr.save(); cr.translate(x, y); cr.scale(w / 2, h / 2); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*fillc, a); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(4.5); cr.stroke()
    cr.move_to(x + tail * w * 0.16, y + h * 0.44); cr.line_to(x + tail * w * 0.34, y + h * 0.78); cr.line_to(x + tail * w * 0.02, y + h * 0.49)
    cr.set_source_rgba(*fillc, a); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.stroke()


# ---------------- ink scenes (emotional: "when you feel alone") ----------------
SIT = dict(hipy=30, torso=-16, fth=128, fsh=4, bth=120, bsh=8, fua=62, ffa=100, bua=52, bfa=96)


def ink_hook(cr, t, T):
    cr.set_source_rgba(*INK, 0.9); cr.set_line_width(4.5); cr.set_line_cap(cairo.LINE_CAP_ROUND)   # crescent moon and stars
    cr.arc(840, 800, 52, 0.35 * math.pi, 1.65 * math.pi); cr.stroke(); cr.arc(872, 800, 42, 0.42 * math.pi, 1.58 * math.pi); cr.stroke()
    for i, (sx, sy) in enumerate([(230, 760), (380, 840), (660, 730), (960, 900), (150, 930)]):
        r = 7 + 3 * math.sin(t * 3 + i * 2); cr.set_line_width(3)
        cr.move_to(sx - r, sy); cr.line_to(sx + r, sy); cr.move_to(sx, sy - r); cr.line_to(sx, sy + r); cr.stroke()
    draw_ink(cr, joints(pose(x=520, nod=-14 + 3 * math.sin(t * 1.6), **SIT)))


def ink_cloud(cr, t, T):  # the feeling lifts; the figure straightens
    u = ease((t - T * 0.45) / (T * 0.4))
    J = joints(mix(pose(x=500, torso=-14, nod=-16, fua=4, bua=-2), pose(x=500, torso=0, nod=0), u))
    cx, cy = J["head"][0] - 10 + 330 * u, J["head"][1] - 190 - 90 * u
    MS.scribble_cloud(cr, cx, cy, 1 - 0.85 * u, int(t * 6)); MS.rain(cr, cx, cy, t, (1 - u) * (1 - u))
    draw_ink(cr, J)
    if u > 0.2: heart(cr, J["sh"][0] + 6, J["sh"][1] + 34, 15 * pop(t, T * 0.62), 1, (0.93, 0.88, 0.78))


def ink_far(cr, t, T):  # someone, somewhere, understands you
    A = joints(pose(x=210, nod=6)); wv = math.sin(t * 7) * 16
    B = joints(pose(x=880, fua=-150, ffa=-165 + wv, nod=-4), k=K * 0.82)
    draw_ink(cr, A); draw_ink(cr, B, k=K * 0.82)
    u = clamp(t / (T * 0.7)); x0, y0, x1, y1 = A["head"][0] + 60, A["head"][1] - 40, B["head"][0] - 50, B["head"][1] - 40
    cr.set_source_rgba(*INK, 0.85); cr.set_line_width(4); cr.set_dash([14, 14]); n = 60
    for i in range(int(n * u) + 1):
        v = i / n; px = lerp(x0, x1, v); py = lerp(y0, y1, v) - 150 * math.sin(math.pi * v)
        (cr.move_to if i == 0 else cr.line_to)(px, py)
    cr.stroke(); cr.set_dash([])
    heart(cr, (x0 + x1) / 2, (y0 + y1) / 2 - 150, 30 * pop(t, T * 0.72), 1)


def ink_talk(cr, t, T):  # one word to one person
    A = joints(pose(x=380, fua=mixv(12, 95, t, 0.2), ffa=mixv(5, 140, t, 0.2)))
    B = joints(pose(x=720, fua=-12, ffa=-5, bua=12, bfa=5, nod=3 * math.sin(t * 2)))
    draw_ink(cr, A); draw_ink(cr, B)
    s = pop(t, 0.45)
    if s > 0:
        bubble(cr, 470, A["head"][1] - 150, 250 * s, 120 * s, 1, tail=-1); put(cr, label("வணக்கம்", 46, (38, 26, 20, 255)), 470, A["head"][1] - 152, 1, s)
    s2 = pop(t, T * 0.58)
    if s2 > 0:
        bubble(cr, 790, B["head"][1] - 150, 130 * s2, 110 * s2, 1, tail=-1); heart(cr, 790, B["head"][1] - 150, 24 * s2, 1)


def mixv(a, b, t, t0, d=0.5): return lerp(a, b, ease((t - t0) / d))


def ink_sunrise(cr, t, T):  # this day, too, will pass
    u = ease(t / (T * 0.85)); sy = lerp(GY + 70, GY - 250, u)
    cr.save(); cr.rectangle(0, 0, W, GY - 3); cr.clip()
    cr.set_source_rgba(0.93, 0.70, 0.28, 0.6); cr.arc(790, sy, 82, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4.5); cr.arc(790, sy, 86, 0, 2 * math.pi); cr.stroke()
    rng = np.random.default_rng(int(t * 6))
    for i in range(16):
        a = i / 16 * 2 * math.pi + t * 0.2; L = (44 if i % 2 == 0 else 26) + rng.normal(0, 3)
        cr.move_to(790 + 106 * math.cos(a), sy + 106 * math.sin(a)); cr.line_to(790 + (106 + L) * math.cos(a), sy + (106 + L) * math.sin(a)); cr.stroke()
    cr.restore()
    draw_ink(cr, joints(walk(lerp(240, 420, t / T), t * 4.2, amp=18, torso=-2)))


def ink_share(cr, t, T):  # pass it on
    th = ease((t - 0.25) / 0.35)
    draw_ink(cr, joints(pose(x=330, fua=lerp(150, 80, th), ffa=lerp(170, 70, th), torso=lerp(8, -6, th))))
    draw_ink(cr, joints(pose(x=900, fua=-150 * ease((t - T * 0.5) / 0.4), ffa=-160 * ease((t - T * 0.5) / 0.4), bua=12, bfa=5), k=K * 0.82), k=K * 0.82)
    u = clamp((t - 0.45) / (T * 0.55)); px = lerp(400, 820, u); py = 900 - 170 * math.sin(math.pi * u) + 40 * u
    cr.set_source_rgba(*INK, 0.5); cr.set_line_width(3); cr.set_dash([8, 12])
    for i in range(31):
        v = u * i / 30; (cr.move_to if i == 0 else cr.line_to)(lerp(400, 820, v), 900 - 170 * math.sin(math.pi * v) + 40 * v)
    cr.stroke(); cr.set_dash([])
    if t > 0.4:
        ang = math.atan2(-170 * math.pi * math.cos(math.pi * u) + 40, 420)
        cr.save(); cr.translate(px, py); cr.rotate(ang); cr.move_to(34, 0); cr.line_to(-28, -20); cr.line_to(-14, 0); cr.line_to(-28, 20); cr.close_path()
        cr.set_source_rgb(0.96, 0.93, 0.86); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.restore()


# ---------------- match scenes (psychology: memory) ----------------
CH = (0.96, 0.92, 0.84)   # chalk / paper colour on the dark background


def m_hook(cr, t, T):
    sc = math.sin(t * 9) * 10
    draw_match(cr, joints(pose(x=500, fua=150, ffa=205 + sc, nod=8, torso=2)), t=t)
    for i in range(3):   # pages flying away
        u = clamp((t * 0.55 + i * 0.3) % 1.0); px = 640 + 380 * u; py = 1000 - 300 * u - 60 * math.sin(u * 6 + i)
        cr.save(); cr.translate(px, py); cr.rotate(u * 2.5 + i); cr.rectangle(-28, -36, 56, 72); cr.set_source_rgba(*CH, 0.9 * (1 - u)); cr.fill()
        cr.set_source_rgba(0.3, 0.22, 0.18, 0.8 * (1 - u)); cr.set_line_width(3)
        for ly in (-18, -4, 10): cr.move_to(-16, ly); cr.line_to(16, ly); cr.stroke()
        cr.restore()
    q = label("?", 120, (255, 190, 90, 255))
    for i, (qx, qy) in enumerate([(330, 800), (250, 900)]):
        put(cr, q, qx, qy - 10 * math.sin(t * 3 + i), 1, (0.9 - 0.3 * i) * pop(t, 0.1 + 0.25 * i))


def m_spacing(cr, t, T):  # study with gaps between sessions
    draw_match(cr, joints(pose(x=200, fua=78, ffa=92, nod=-4)), t=t)
    x0, bw, gap, y0 = 372, 78, 16, 870
    for i in range(7):
        x = x0 + i * (bw + gap); cr.rectangle(x, y0, bw, 96); cr.set_source_rgba(*CH, 0.10); cr.fill_preserve(); cr.set_source_rgba(*CH, 0.75); cr.set_line_width(3.5); cr.stroke()
    marks = [(0, 0.10), (2, 0.38), (5, 0.66)]
    for i, tt in marks:
        s = pop(t, T * tt); x = x0 + i * (bw + gap) + bw / 2
        if s > 0:
            cr.rectangle(x - 26 * s, y0 + 48 - 20 * s, 52 * s, 40 * s); cr.set_source_rgba(1.0, 0.68, 0.25, 1); cr.fill()
            cr.set_source_rgba(0.25, 0.16, 0.10, 1); cr.set_line_width(4); cr.move_to(x, y0 + 48 - 20 * s); cr.line_to(x, y0 + 48 + 20 * s); cr.stroke()
    cr.set_source_rgba(1.0, 0.68, 0.25, 0.9); cr.set_line_width(4)
    for (i, ta), (j, tb) in zip(marks, marks[1:]):
        u = clamp((t - T * tb + 0.15) / 0.3)
        if u > 0:
            xa = x0 + i * (bw + gap) + bw / 2; xb = x0 + j * (bw + gap) + bw / 2
            for n in range(int(24 * u) + 1):
                v = n / 24; (cr.move_to if n == 0 else cr.line_to)(lerp(xa, xb, v), y0 - 14 - 46 * math.sin(math.pi * v))
            cr.stroke()


def m_recall(cr, t, T):  # close the book and recall
    fire = ease((t - T * 0.55) / 0.35)
    J = joints(pose(x=420, fua=140, ffa=215, nod=-6, bua=-20, bfa=-10)); draw_match(cr, J, t=t, fire=fire)
    cr.set_source_rgba(1.0, 0.68, 0.25, 1); cr.rectangle(600, GY - 46, 130, 34); cr.fill(); cr.set_source_rgba(*CH, 1); cr.rectangle(606, GY - 40, 118, 8); cr.fill()
    for i, (bx, by, br) in enumerate([(545, 900, 12), (590, 850, 18)]):
        cr.set_source_rgba(*CH, 0.9 * pop(t, 0.15 + 0.12 * i)); cr.arc(bx, by, br, 0, 2 * math.pi); cr.fill()
    s = pop(t, 0.4)
    if s > 0:
        bubble(cr, 770, 770, 330 * s, 190 * s, 1, tail=-1, col=(0.3, 0.22, 0.18), fillc=CH)
        cr.set_source_rgba(0.3, 0.22, 0.18, 1); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i, ly in enumerate((735, 770, 805)):
            u = clamp((t - 0.6 - i * T * 0.14) / (T * 0.14))
            if u > 0: cr.move_to(680, ly); cr.line_to(680 + (180 - 40 * (i == 2)) * u, ly); cr.stroke()


def m_sleep(cr, t, T):  # sleep files the memories away
    cr.set_source_rgba(*CH, 0.9); cr.set_line_width(4.5); cr.arc(200, 800, 50, 0.35 * math.pi, 1.65 * math.pi); cr.stroke(); cr.arc(230, 800, 40, 0.42 * math.pi, 1.58 * math.pi); cr.stroke()
    J = joints(pose(x=0, fua=30, ffa=20, bua=10, bfa=10, fth=8, fsh=2, bth=-4, bsh=-2), gy=0)
    cr.save(); cr.translate(640, GY - 26 * K); cr.rotate(-math.pi / 2); draw_match(cr, J, t=t, sleep=True); cr.restore()
    z = label("Z", 70, (247, 238, 220, 255))
    for i in range(3):
        u = (t * 0.45 + i / 3) % 1; put(cr, z, 300 + 70 * u + 30 * i, GY - 190 - 170 * u, math.sin(math.pi * u), 0.5 + 0.6 * u)
    bx, by = 880, GY - 150
    cr.set_source_rgba(*CH, 0.9); cr.set_line_width(5); cr.move_to(bx - 80, by); cr.line_to(bx - 80, by + 140); cr.line_to(bx + 80, by + 140); cr.line_to(bx + 80, by); cr.stroke()
    for i in range(4):
        u = clamp((t - 0.3 - i * T * 0.2) / (T * 0.18));
        if u <= 0: continue
        col = [(1.0, 0.68, 0.25), (0.80, 0.24, 0.18), (0.55, 0.78, 0.60), (0.96, 0.92, 0.84)][i]
        sx = bx - 44 + (i % 2) * 88 - 44 * (i % 2) + (i % 2) * 44; sy = lerp(by - 330, by + 108 - (i // 2) * 52, ease(u))
        cr.rectangle(bx - 62 + (i % 2) * 66, sy - 22, 58, 44); cr.set_source_rgba(*col, 1); cr.fill()


def m_teach(cr, t, T):  # teaching someone else
    fire = ease((t - T * 0.5) / 0.35)
    draw_match(cr, joints(pose(x=250, fua=100, ffa=112 + 6 * math.sin(t * 5), nod=-4)), t=t, fire=fire)
    cr.set_source_rgba(*CH, 0.9); cr.set_line_width(5)
    cr.move_to(480, GY); cr.line_to(520, 990); cr.move_to(720, GY); cr.line_to(680, 990); cr.stroke()
    cr.rectangle(440, 760, 320, 230); cr.set_source_rgba(0.12, 0.22, 0.18, 1); cr.fill_preserve(); cr.set_source_rgba(*CH, 0.95); cr.set_line_width(6); cr.stroke()
    cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, ly in enumerate((810, 860, 910)):
        u = clamp((t - 0.25 - i * 0.4) / 0.4)
        if u > 0: cr.move_to(480, ly); cr.line_to(480 + (240 - 60 * i) * u, ly); cr.stroke()
    for i, x in enumerate((860, 990)):
        draw_match(cr, joints(pose(x=x, nod=4 + 3 * math.sin(t * 2 + i), fua=-10, ffa=-4, bua=10, bfa=4), k=K * 0.72), k=K * 0.72, t=t + i, face=-1)


def m_outro(cr, t, T):
    wv = math.sin(t * 7) * 16
    draw_match(cr, joints(pose(x=300, fua=150, ffa=165 + wv, nod=-4)), t=t)
    for i in range(4):
        s = pop(t, 0.2 + i * 0.22); x = 560 + i * 120; y = 930 - 14 * abs(math.sin(t * 3 + i))
        if s > 0:
            cr.arc(x, y, 46 * s, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.68, 0.25, 1); cr.fill()
            put(cr, label(str(i + 1), 54, (50, 30, 20, 255)), x, y, 1, s)


SCENES = {f.__name__: f for f in (ink_hook, ink_cloud, ink_far, ink_talk, ink_sunrise, ink_share, m_hook, m_spacing, m_recall, m_sleep, m_teach, m_outro)}


# ---------------- match scenes: decisions (script 05) ----------------
ORANGE, GREEN, RED = (1.0, 0.68, 0.25), (0.55, 0.80, 0.55), (0.90, 0.36, 0.30)
DARK = (50, 30, 20, 255)


def arrow(cr, x, y, sgn, a, col=CH):
    cr.move_to(x - sgn * 70, y - 22); cr.line_to(x + sgn * 20, y - 22); cr.line_to(x + sgn * 20, y - 50); cr.line_to(x + sgn * 80, y)
    cr.line_to(x + sgn * 20, y + 50); cr.line_to(x + sgn * 20, y + 22); cr.line_to(x - sgn * 70, y + 22); cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()


def tag(cr, x, y, s, text, col, strike=0.0):
    if s < 0.02: return
    w, h = 250 * s, 120 * s
    cr.move_to(x - w / 2 + 30 * s, y - h / 2); cr.line_to(x + w / 2, y - h / 2); cr.line_to(x + w / 2, y + h / 2); cr.line_to(x - w / 2 + 30 * s, y + h / 2); cr.line_to(x - w / 2 - 20 * s, y); cr.close_path()
    cr.set_source_rgba(*col, 1); cr.fill(); cr.set_source_rgba(0.2, 0.12, 0.08, 1); cr.arc(x - w / 2 + 22 * s, y, 9 * s, 0, 2 * math.pi); cr.fill()
    put(cr, label(text, 52, DARK), x + 16 * s, y, 1, s)
    if strike > 0:
        cr.set_source_rgba(*RED, 1); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x - 90, y + 28); cr.line_to(x - 90 + 200 * strike, y + 28 - 56 * strike); cr.stroke()


def m2_hook(cr, t, T):
    draw_match(cr, joints(pose(x=540, fua=150, ffa=205 + math.sin(t * 9) * 8, nod=7 * math.sin(t * 2.6))), t=t, face=1 if math.sin(t * 2.6) > 0 else -1)
    for sgn, x, ph in ((-1, 250, 0), (1, 830, math.pi)):
        lit = 0.5 + 0.5 * math.sin(t * 4 + ph); arrow(cr, x, 930, sgn, 0.3 + 0.7 * lit, ORANGE if lit > 0.5 else CH)


def m_anchor(cr, t, T):  # the first price heard becomes the yardstick
    draw_match(cr, joints(pose(x=190, fua=76, ffa=92, nod=-4)), t=t, fire=ease((t - T * 0.6) / 0.3) * 0.0)
    tag(cr, 520, 900, pop(t, 0.15), "ரூ. 1000", CH, strike=clamp((t - T * 0.42) / 0.3))
    tag(cr, 850, 900, pop(t, T * 0.5), "ரூ. 700", ORANGE)
    for i in range(6):
        u = clamp((t - T * 0.6 - i * 0.03) / 0.5)
        if 0 < u < 1:
            a = i * math.pi / 3; r = 100 + 70 * u; cr.set_source_rgba(*ORANGE, 1 - u); cr.arc(850 + r * math.cos(a), 900 + r * math.sin(a) * 0.7, 7, 0, 2 * math.pi); cr.fill()


def glass(cr, x, a):
    top, bot = GY - 250, GY - 6
    cr.move_to(x - 62, top + 120); cr.line_to(x + 62, top + 120); cr.line_to(x + 52, bot); cr.line_to(x - 52, bot); cr.close_path(); cr.set_source_rgba(0.45, 0.75, 0.92, 0.85 * a); cr.fill()
    cr.set_source_rgba(*CH, a); cr.set_line_width(6); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.move_to(x - 72, top); cr.line_to(x - 52, bot); cr.line_to(x + 52, bot); cr.line_to(x + 72, top); cr.stroke()


def m_frame(cr, t, T):  # same thing, two ways of saying it
    side = -1 if t < T * 0.5 else 1
    glass(cr, 230, 1); glass(cr, 850, 1)
    draw_match(cr, joints(pose(x=540, nod=-8 * side, fua=95 * (side > 0), ffa=100 * (side > 0), bua=-95 * (side < 0), bfa=-100 * (side < 0))), t=t, face=side)
    put(cr, label("பாதி நிறைவு", 50, (247, 238, 220, 255)), 230, GY - 320, 1, pop(t, 0.25))
    put(cr, label("பாதி காலி", 50, (255, 190, 90, 255)), 850, GY - 320, 1, pop(t, T * 0.5))


def m_loss(cr, t, T):  # losing weighs more than gaining
    th = math.radians(15) * ease((t - T * 0.35) / 0.7) + math.radians(1.5) * math.sin(t * 3)
    px, py, L = 660, 860, 250
    cr.set_source_rgba(*CH, 0.95); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(px, py); cr.line_to(px, GY); cr.move_to(px - 90, GY - 4); cr.line_to(px + 90, GY - 4); cr.stroke()
    ends = [(px - L * math.cos(th), py - L * math.sin(th)), (px + L * math.cos(th), py + L * math.sin(th))]
    cr.move_to(*ends[0]); cr.line_to(*ends[1]); cr.stroke(); cr.arc(px, py, 14, 0, 2 * math.pi); cr.fill()
    for (ex, ey), col, sign in zip(ends, (GREEN, RED), ("+", "−")):
        cr.set_source_rgba(*CH, 0.9); cr.set_line_width(4); cr.move_to(ex, ey); cr.line_to(ex - 70, ey + 130); cr.move_to(ex, ey); cr.line_to(ex + 70, ey + 130); cr.stroke()
        cr.set_line_width(7); cr.move_to(ex - 84, ey + 130); cr.line_to(ex + 84, ey + 130); cr.stroke()
        cr.set_source_rgba(*col, 1); cr.arc(ex, ey + 88, 40, 0, 2 * math.pi); cr.fill(); put(cr, label(sign, 60, DARK), ex, ey + 86)
    up = ease((t - T * 0.45) / 0.3)
    draw_match(cr, joints(pose(x=190, fua=lerp(12, 140, up), ffa=lerp(5, 160, up), bua=lerp(-12, -140, up), bfa=lerp(-5, -160, up), nod=-6)), t=t)


def m_sunk(cr, t, T):  # already paid, so we keep going the wrong way
    x = lerp(230, 560, t / T)
    for i in range(6):
        cx = 150 + i * 70
        if cx < x - 50:
            cr.save(); cr.translate(cx, GY - 12); cr.scale(1, 0.45); cr.arc(0, 0, 24, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*ORANGE, 0.95); cr.fill()
    cr.set_source_rgba(*CH, 0.9); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(900, GY); cr.line_to(900, GY - 300); cr.stroke()
    cr.rectangle(810, GY - 400, 180, 130); cr.set_source_rgba(*CH, 1); cr.fill()
    cr.set_source_rgba(*RED, 1); cr.set_line_width(14); s = 36 * (1 + 0.08 * math.sin(t * 6))
    cr.move_to(900 - s, GY - 335 - s); cr.line_to(900 + s, GY - 335 + s); cr.move_to(900 + s, GY - 335 - s); cr.line_to(900 - s, GY - 335 + s); cr.stroke()
    draw_match(cr, joints(walk(x, t * 5.5, amp=22)), t=t)


# ---------------- ink scenes: forgiving yourself (script 06) ----------------
PAPER_L = (0.96, 0.93, 0.86)


def ink2_hook(cr, t, T):  # facing the mirror
    cr.rectangle(640, GY - 470, 230, 464); cr.set_source_rgba(1, 1, 1, 0.45); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(8); cr.stroke()
    cr.save(); cr.rectangle(644, GY - 466, 222, 456); cr.clip(); draw_ink(cr, joints(pose(x=760, nod=12, torso=6, fua=-6, bua=4), k=K * 0.84), k=K * 0.84, a=0.42); cr.restore()
    draw_ink(cr, joints(pose(x=380, nod=-12 + 2 * math.sin(t * 1.5), torso=-6)))


def ink_lantern(cr, t, T):  # you decided with what you could see then
    J = joints(pose(x=380, fua=62, ffa=84, torso=-3)); hx, hy = J["fha"]
    g = cairo.RadialGradient(hx + 20, hy + 40, 10, hx + 20, hy + 40, 230 + 12 * math.sin(t * 5)); g.add_color_stop_rgba(0, 0.98, 0.78, 0.30, 0.55); g.add_color_stop_rgba(1, 0.98, 0.78, 0.30, 0)
    cr.set_source(g); cr.arc(hx + 20, hy + 40, 250, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*INK, 0.3); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx, sg in ((760, -1), (950, 1)):
        cr.move_to(sx, GY); cr.line_to(sx, GY - 260); cr.stroke(); arrow(cr, sx + sg * 10, GY - 300, sg, 0.3, INK)
    put(cr, label("?", 90, (38, 26, 20, 120)), 855, GY - 430 - 8 * math.sin(t * 3))
    draw_ink(cr, J)
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(hx, hy); cr.line_to(hx + 14, hy + 26); cr.stroke()
    cr.rectangle(hx - 6, hy + 26, 40, 54); cr.set_source_rgb(0.98, 0.80, 0.34); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()


def ink_getup(cr, t, T):  # a mistake means you are still learning
    u = (t - T * 0.25) / (T * 0.35)
    kneel = pose(x=470, hipy=64, torso=-30, nod=-14, fth=96, fsh=-4, bth=6, bsh=-86, fua=40, ffa=22, bua=28, bfa=16)
    P = mix(kneel, pose(x=470, hipy=118, torso=0, nod=0), u); J = joints(P)
    cr.set_source_rgb(*INK); cr.set_line_width(5); cr.set_line_join(cairo.LINE_JOIN_ROUND)   # the dropped, cracked pot
    for dx, rot in ((0, -0.25), (70, 0.5), (118, 0.1)):
        cr.save(); cr.translate(690 + dx, GY - 14); cr.rotate(rot); cr.move_to(-24, 0); cr.line_to(-8, -30); cr.line_to(16, -22); cr.line_to(26, 0); cr.close_path()
        cr.set_source_rgb(0.66, 0.60, 0.52); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke(); cr.restore()
    draw_ink(cr, J)
    s = pop(t, T * 0.62)
    if s > 0:
        cx, cy = J["head"][0] + 120, J["head"][1] - 90; cr.set_source_rgb(0.20, 0.50, 0.30); cr.set_line_width(13); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(cx - 30 * s, cy); cr.line_to(cx - 6 * s, cy + 26 * s); cr.line_to(cx + 40 * s, cy - 34 * s); cr.stroke()


def ink_chain(cr, t, T):  # guilt only weighs down tomorrow
    x = lerp(430, 560, t / T); J = joints(walk(x, t * 2.6, amp=13, torso=-16)); bx = x - 230; by = GY - 62
    cr.set_source_rgb(*INK); cr.set_line_width(7); cr.set_dash([4, 16]); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    ax, ay = J["bft"]; cr.move_to(bx + 50, by + 30); cr.curve_to(bx + 110, GY + 4, ax - 60, GY + 4, ax, ay); cr.stroke(); cr.set_dash([])
    cr.arc(bx, by, 62, 0, 2 * math.pi); cr.fill(); cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(6); cr.arc(bx, by, 44, 1.1 * math.pi, 1.5 * math.pi); cr.stroke()
    draw_ink(cr, J)
    for i in range(2):
        u = (t * 0.9 + i * 0.5) % 1; cr.set_source_rgba(*INK, 1 - u); cr.set_line_width(3)
        px, py = J["head"][0] + 50 + 30 * u, J["head"][1] - 20 + 50 * u * u + i * 14; cr.move_to(px, py - 7); cr.curve_to(px + 6, py, px + 4, py + 7, px, py + 7); cr.curve_to(px - 4, py + 7, px - 6, py, px, py - 7); cr.stroke()


def ink_selfhug(cr, t, T):  # the kindness you give a friend, give yourself
    u = ease((t - 0.2) / 0.5)
    J = joints(pose(x=540, fua=lerp(12, 28, u), ffa=lerp(5, -118, u), bua=lerp(-12, -28, u), bfa=lerp(-5, 118, u), nod=lerp(0, 8, u), torso=math.sin(t * 2.2) * 2 * u))
    draw_ink(cr, J)
    s = pop(t, 0.7)
    if s > 0: heart(cr, J["sh"][0], J["sh"][1] + 40, 17 * s, 1, PAPER_L)
    for i in range(5):
        v = (t * 0.5 + i / 5) % 1
        if t > 0.7: heart(cr, J["head"][0] - 130 + i * 65 + 12 * math.sin(v * 6 + i), J["head"][1] - 60 - 150 * v, 13 * (0.6 + 0.4 * v), math.sin(math.pi * v))


def ink_balloon(cr, t, T):  # let it go
    u = ease((t - 0.3) / 0.5); r = clamp((t - 0.6) / (T * 0.7))
    J = joints(pose(x=400, fua=lerp(60, 150, u), ffa=lerp(80, 165, u), nod=-8 * u)); draw_ink(cr, J)
    bx = lerp(J["fha"][0] + 20, 700, r) + 18 * math.sin(t * 2.2); by = lerp(J["fha"][1] - 150, 800, r)
    cr.set_source_rgba(*INK, 0.8); cr.set_line_width(3)
    cr.move_to(bx, by + 44); cr.curve_to(bx - 14, by + 90, bx + 14, by + 130, bx - 4, by + 170); cr.stroke()
    heart(cr, bx, by, 46, 1); heart(cr, bx, by, 46, 1, INK, fill=False)


SCENES.update({f.__name__: f for f in (m2_hook, m_anchor, m_frame, m_loss, m_sunk, ink2_hook, ink_lantern, ink_getup, ink_chain, ink_selfhug, ink_balloon)})


# ================= batch 2: days 3 and 4 =================
CREAM = (247, 238, 220, 255)


def small_match(cr, x, t, k=0.72, face=-1, fire=0.0, lean=0.0, **kw):
    P = pose(x=x, torso=lean, **kw); J = joints(P, k=K * k); draw_match(cr, J, k=K * k, t=t, face=face, fire=fire); return J


def thought(cr, x, y, s, col=CH, a=1.0):
    if s < 0.05: return
    cr.set_source_rgba(*col, a)
    for dx, dy, r in ((0, 0, 46), (-44, 10, 34), (44, 10, 34), (-22, -24, 32), (24, -24, 32)):
        cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); cr.fill()
    cr.arc(x - 50 * s, y + 62 * s, 10 * s, 0, 2 * math.pi); cr.fill(); cr.arc(x - 66 * s, y + 86 * s, 6 * s, 0, 2 * math.pi); cr.fill()


def face_icon(cr, x, y, r, mood, col, a=1.0):
    cr.set_source_rgba(*col, a); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill(); cr.set_source_rgba(0.2, 0.12, 0.08, a)
    for sx in (-0.35, 0.35): cr.arc(x + sx * r, y - 0.2 * r, 0.11 * r, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(0.1 * r); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood > 0: cr.arc(x, y + 0.1 * r, 0.42 * r, 0.15 * math.pi, 0.85 * math.pi)
    elif mood < 0: cr.arc(x, y + 0.62 * r, 0.42 * r, 1.15 * math.pi, 1.85 * math.pi)
    else: cr.move_to(x - 0.35 * r, y + 0.35 * r); cr.line_to(x + 0.35 * r, y + 0.35 * r)
    cr.stroke()


def dots_bubble(cr, x, y, s, t, ink=False):
    if s < 0.05: return
    bubble(cr, x, y, 230 * s, 130 * s, 1, tail=-1, col=INK if ink else (0.3, 0.22, 0.18), fillc=PAPER_L if ink else CH)
    cr.set_source_rgba(*(INK if ink else (0.3, 0.22, 0.18)), 1)
    for i in range(3): cr.arc(x + (i - 1) * 46 * s, y - 2 - 9 * abs(math.sin(t * 5 - i * 0.7)), 11 * s, 0, 2 * math.pi); cr.fill()


def star(cr, x, y, r, col, a=1.0, rot=0.0):
    if r < 1 or a <= 0: return
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45; ang = rot + k * math.pi / 5 - math.pi / 2
        (cr.move_to if k == 0 else cr.line_to)(x + rr * math.cos(ang), y + rr * math.sin(ang))
    cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()


def music_note(cr, x, y, s, a):
    if a <= 0: return
    cr.set_source_rgba(*INK, a); cr.save(); cr.translate(x, y); cr.rotate(-0.35); cr.scale(1, 0.75); cr.arc(0, 0, 13 * s, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_line_width(4.5 * s); cr.move_to(x + 11 * s, y - 4 * s); cr.line_to(x + 11 * s, y - 52 * s); cr.line_to(x + 30 * s, y - 40 * s); cr.stroke()


# ---- match: how we misjudge people (script 08) ----
def m3_hook(cr, t, T):
    J = joints(pose(x=330, fua=96, ffa=120 + 5 * math.sin(t * 3), nod=-6, torso=-5)); draw_match(cr, J, t=t)
    hx, hy = J["fha"]; mx, my = hx + 70, hy - 70
    cr.set_source_rgba(*CH, 1); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(hx, hy); cr.line_to(mx - 42, my + 42); cr.stroke()
    cr.set_source_rgba(0.6, 0.85, 1.0, 0.18); cr.arc(mx, my, 62, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgba(*CH, 1); cr.set_line_width(9); cr.stroke()
    small_match(cr, 820, t + 1, nod=4 * math.sin(t * 2))


def m_halo(cr, t, T):  # one good trait colours everything
    up = ease((t - T * 0.4) / 0.4)
    draw_match(cr, joints(pose(x=230, fua=lerp(12, 145, up), ffa=lerp(5, 165, up), bua=lerp(-12, -145, up), bfa=lerp(-5, -165, up), nod=-6)), t=t)
    J = small_match(cr, 760, t, k=0.9, fua=-150, ffa=-165 + 14 * math.sin(t * 7)); hx, hy = J["head"]
    s = pop(t, 0.3)
    if s > 0:
        cr.save(); cr.translate(hx, hy - 95); cr.scale(1, 0.32); cr.set_source_rgba(*ORANGE, 1); cr.set_line_width(26); cr.arc(0, 0, 58 * s, 0, 2 * math.pi); cr.stroke(); cr.restore()
    for i in range(5):
        st = pop(t, T * 0.45 + i * 0.12); a = -2.6 + i * 0.52
        star(cr, hx + 190 * math.cos(a), hy - 20 + 170 * math.sin(a), 26 * st * (0.8 + 0.2 * math.sin(t * 5 + i)), ORANGE, 1, t + i)


def m_first(cr, t, T):  # the first impression sticks
    u = ease((t - 0.1) / 0.5)
    draw_match(cr, joints(pose(x=330, fua=lerp(12, 80, u), ffa=lerp(5, 88, u))), t=t)
    J = small_match(cr, 700, t, k=1.0, bua=lerp(12, -80, u), bfa=lerp(5, -88, u), fua=-12, ffa=-5)
    s = pop(t, 0.55); bx, by = J["head"][0] + 30, J["head"][1] - 130
    if s > 0:
        cr.set_source_rgba(*GREEN, 1); cr.arc(bx, by, 50 * s, 0, 2 * math.pi); cr.fill(); cr.set_source_rgba(0.15, 0.3, 0.18, 1); cr.set_line_width(11 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(bx - 22 * s, by + 2); cr.line_to(bx - 5 * s, by + 20 * s); cr.line_to(bx + 26 * s, by - 20 * s); cr.stroke()
    cx, cy = 190, 830; cr.set_source_rgba(*CH, 0.95); cr.set_line_width(7); cr.arc(cx, cy, 62, 0, 2 * math.pi); cr.stroke()
    a = -math.pi / 2 + max(0, t - 0.6) * 5.5; cr.set_line_width(8); cr.move_to(cx, cy); cr.line_to(cx + 44 * math.cos(a), cy + 44 * math.sin(a)); cr.stroke()
    cr.set_line_width(6); cr.move_to(cx, cy); cr.line_to(cx + 28 * math.cos(a / 12), cy + 28 * math.sin(a / 12)); cr.stroke()


def m_blame(cr, t, T):  # their fault = character, my fault = circumstances
    cr.set_source_rgba(*CH, 0.35); cr.set_line_width(4); cr.set_dash([10, 14]); cr.move_to(540, 760); cr.line_to(540, GY); cr.stroke(); cr.set_dash([])
    J1 = small_match(cr, 270, t, k=0.95, face=1, lean=18 + 3 * math.sin(t * 6), fua=120, ffa=150, bua=-100, bfa=-140, fth=30, fsh=-10)
    s1 = pop(t, T * 0.15); put(cr, label("குணம்", 56, (255, 190, 90, 255)), 270, 800, 1, s1)
    cr.save(); cr.translate(820, GY - 6); cr.scale(1, 0.25); cr.set_source_rgba(0.45, 0.75, 0.92, 0.9); cr.arc(0, 0, 110, 0, 2 * math.pi); cr.fill(); cr.restore()
    draw_match(cr, joints(pose(x=800, torso=18 + 3 * math.sin(t * 6 + 1), fua=120, ffa=150, bua=-100, bfa=-140, fth=30, fsh=-10), k=K * 0.95), k=K * 0.95, t=t, face=-1)
    s2 = pop(t, T * 0.5); put(cr, label("சூழல்", 56, (140, 205, 240, 255)), 820, 800, 1, s2)
    if s2 > 0: arrow_down(cr, 900, GY - 90, s2, (0.45, 0.75, 0.92))
    if s1 > 0: arrow_down(cr, 150, J1["head"][1] - 120, s1, ORANGE)


def arrow_down(cr, x, y, s, col):
    cr.set_source_rgba(*col, 1); cr.move_to(x - 12 * s, y - 40 * s); cr.line_to(x + 12 * s, y - 40 * s); cr.line_to(x + 12 * s, y); cr.line_to(x + 30 * s, y); cr.line_to(x, y + 36 * s); cr.line_to(x - 30 * s, y); cr.line_to(x - 12 * s, y); cr.close_path(); cr.fill()


def shape(cr, kind, x, y, r):
    if kind == 0: cr.set_source_rgba(*ORANGE, 1); cr.arc(x, y, r, 0, 2 * math.pi)
    elif kind == 1: cr.set_source_rgba(*GREEN, 1); cr.rectangle(x - r, y - r, 2 * r, 2 * r)
    elif kind == 2: cr.set_source_rgba(*RED, 1); cr.move_to(x, y - r * 1.1); cr.line_to(x + r * 1.1, y + r); cr.line_to(x - r * 1.1, y + r); cr.close_path()
    else: cr.set_source_rgba(0.45, 0.75, 0.92, 1); cr.move_to(x, y - r * 1.2); cr.line_to(x + r, y); cr.line_to(x, y + r * 1.2); cr.line_to(x - r, y); cr.close_path()
    cr.fill()


def m_same(cr, t, T):  # we assume everyone thinks like us
    J = joints(pose(x=200, fua=150, ffa=205, nod=-4)); draw_match(cr, J, t=t)
    s = pop(t, 0.15); thought(cr, 330, 830, s)
    if s > 0.5: shape(cr, 0, 330, 824, 26)
    flip = t > T * 0.6
    for i, x in enumerate((600, 770, 940)):
        Jm = small_match(cr, x, t + i, nod=3 * math.sin(t * 2 + i)); si = pop(t, 0.35 + i * 0.15); thought(cr, x + 40, Jm["head"][1] - 150, si * 0.8, a=0.95)
        if si > 0.5: shape(cr, (i + 1) if flip else 0, x + 40, Jm["head"][1] - 154, 20 * (pop(t, T * 0.6) if flip else 1))


# ---- match: emotions (script 11) ----
def m4_hook(cr, t, T):
    draw_match(cr, joints(pose(x=300, fua=150, ffa=205 + 6 * math.sin(t * 8), nod=-5)), t=t)
    for i, (mood, col) in enumerate(((1, ORANGE), (0, CH), (-1, (0.55, 0.72, 0.9)))):
        face_icon(cr, 560 + i * 170, 900 - 22 * abs(math.sin(t * 3 + i * 1.1)), 62, mood, col)


def m_name(cr, t, T):  # name the feeling and it shrinks
    u = ease((t - T * 0.45) / 0.5); J = joints(pose(x=440, nod=lerp(-12, 0, u), torso=lerp(-8, 0, u))); sc = lerp(1.25, 0.5, u)
    cx, cy = J["head"][0] + 20, J["head"][1] - lerp(230, 190, u)
    cr.set_source_rgba(0.42, 0.40, 0.44, 1)
    for dx, dy, r in ((0, 0, 70), (-70, 14, 52), (70, 14, 52), (-34, -34, 50), (38, -34, 50)): cr.arc(cx + dx * sc, cy + dy * sc, r * sc, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*ORANGE, 1 - u); cr.set_line_width(7); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(cx + 10, cy + 60 * sc); cr.line_to(cx - 14, cy + 110 * sc); cr.line_to(cx + 12, cy + 110 * sc); cr.line_to(cx - 8, cy + 160 * sc); cr.stroke()
    draw_match(cr, J, t=t)
    tag(cr, 800, 860, pop(t, T * 0.4), "கோபம்", ORANGE)


def m_contagion(cr, t, T):  # moods spread
    hop = abs(math.sin(t * 6)) * 26
    small_match(cr, 260, t, k=0.9, face=1, fire=1.0, lift=hop, fua=140, ffa=160, bua=-140, bfa=-160)
    g = ease((t - T * 0.5) / 0.4)
    for i in range(7):
        u = (t * 0.9 + i / 7) % 1; x = lerp(340, 700, u); y = 900 - 90 * math.sin(math.pi * u)
        cr.set_source_rgba(*ORANGE, math.sin(math.pi * u)); cr.arc(x, y, 9, 0, 2 * math.pi); cr.fill()
    draw_match(cr, joints(pose(x=780, lift=hop * g, fua=lerp(12, 140, g), ffa=lerp(5, 160, g), bua=lerp(-12, -140, g), bfa=lerp(-5, -160, g))), t=t, face=-1, fire=g)


def m_sadmem(cr, t, T):  # a sad mood recalls sad memories
    J = joints(pose(x=260, nod=-14, torso=-8, fua=4, bua=-2)); draw_match(cr, J, t=t)
    cr.set_source_rgba(0.42, 0.40, 0.44, 1)
    for dx, dy, r in ((0, 0, 50), (-48, 10, 38), (48, 10, 38), (0, -26, 40)): cr.arc(J["head"][0] + 10 + dx, J["head"][1] - 190 + dy, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.6, 0.78, 0.95, 0.9); cr.set_line_width(4)
    for i in range(5):
        u = (t * 1.4 + i * 0.23) % 1; x = J["head"][0] - 40 + i * 24; y = J["head"][1] - 140 + 110 * u; cr.move_to(x, y); cr.line_to(x - 4, y + 18); cr.stroke()
    for i, x in enumerate((520, 690, 860)):
        s = pop(t, 0.3 + i * T * 0.18); thought(cr, x, 850 - 20 * (i % 2), s, col=(0.55, 0.60, 0.70))
        if s > 0.5: face_icon(cr, x, 846 - 20 * (i % 2), 26, -1, (0.80, 0.84, 0.92))
    thought(cr, 980, 1010, 0.6, col=ORANGE, a=0.22 + 0.06 * math.sin(t * 3))


def m_adapt(cr, t, T):  # we get used to even big joys
    joy = 1 - ease((t - T * 0.4) / (T * 0.45)); hop = abs(math.sin(t * 7)) * 34 * joy
    draw_match(cr, joints(pose(x=250, lift=hop, fua=lerp(12, 145, joy), ffa=lerp(5, 165, joy), bua=lerp(-12, -145, joy), bfa=lerp(-5, -165, joy))), t=t, fire=joy)
    cr.set_source_rgba(*RED, 1); cr.rectangle(420, GY - 120, 130, 114); cr.fill(); cr.set_source_rgba(*ORANGE, 1); cr.rectangle(474, GY - 120, 22, 114); cr.fill(); cr.rectangle(410, GY - 140, 150, 28); cr.fill()
    x0, y0, w, h = 640, 1010, 360, 220
    cr.set_source_rgba(*CH, 0.9); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x0, y0 - h); cr.line_to(x0, y0); cr.line_to(x0 + w, y0); cr.stroke()
    cr.set_source_rgba(*CH, 0.4); cr.set_dash([8, 10]); cr.move_to(x0, y0 - 50); cr.line_to(x0 + w, y0 - 50); cr.stroke(); cr.set_dash([])
    cr.set_source_rgba(*ORANGE, 1); cr.set_line_width(8); n = 60; u = clamp(t / (T * 0.85))
    for i in range(int(n * u) + 1):
        v = i / n; y = y0 - 50 - 150 * (v / 0.12 if v < 0.12 else math.exp(-(v - 0.12) * 5.5)); (cr.move_to if i == 0 else cr.line_to)(x0 + v * w, y)
    cr.stroke()


def m_word(cr, t, T):  # "say it in one word"
    J = joints(pose(x=330, fua=150, ffa=165 + 16 * math.sin(t * 7), nod=-4)); draw_match(cr, J, t=t)
    dots_bubble(cr, 700, 880, pop(t, 0.25), t)


# ---- ink: after a hard day (script 09) ----
def ink_lying(cr, x, t):
    J = joints(pose(x=0, fua=160, ffa=200, bua=150, bfa=190, fth=6, fsh=40, bth=-4, bsh=2), gy=0)
    cr.save(); cr.translate(x, GY - 24 * K); cr.rotate(-math.pi / 2); draw_ink(cr, J); cr.restore()


def tree(cr, x, seed=3):
    rng = np.random.default_rng(seed); cr.set_source_rgb(*INK); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x, GY); cr.line_to(x + 6, GY - 250); cr.stroke()
    cr.set_line_width(4)
    for i in range(46):
        a = rng.random() * 2 * math.pi; r = 150 * math.sqrt(rng.random()); cx, cy = x + 6 + r * math.cos(a), GY - 360 + r * math.sin(a) * 0.75
        cr.arc(cx, cy, 26 + 14 * rng.random(), rng.random() * 3, rng.random() * 3 + 3.6); cr.stroke()


def ink3_hook(cr, t, T):  # trudging home
    cr.set_source_rgb(*INK); cr.set_line_width(7); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.rectangle(730, GY - 230, 250, 226); cr.stroke(); cr.move_to(700, GY - 230); cr.line_to(855, GY - 370); cr.line_to(1010, GY - 230); cr.close_path(); cr.stroke()
    cr.rectangle(880, GY - 170, 64, 64); cr.set_source_rgba(0.98, 0.80, 0.34, 0.75 + 0.2 * math.sin(t * 3)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.rectangle(770, GY - 130, 66, 126); cr.stroke()
    draw_ink(cr, joints(dict(walk(lerp(200, 330, t / T), t * 2.6, amp=13, torso=-18), nod=-14)))


def ink_did(cr, t, T):  # you did what you could
    draw_ink(cr, joints(pose(x=330, nod=-4, **SIT)))
    cr.save(); cr.translate(700, GY - 190); cr.rotate(0.05); cr.rectangle(-120, -150, 240, 300); cr.set_source_rgb(*PAPER_L); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    for i in range(3):
        y = -85 + i * 85; cr.set_source_rgb(*INK); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(-30, y); cr.line_to(85, y); cr.stroke()
        s = pop(t, 0.3 + i * T * 0.22)
        if s > 0:
            cr.set_source_rgb(0.20, 0.50, 0.30); cr.set_line_width(10); cr.move_to(-92, y - 2); cr.line_to(-76, y + 16 * s); cr.line_to(-48, y - 22 * s); cr.stroke()
    cr.restore()


def ink_notall(cr, t, T):  # it doesn't all need fixing today
    u = ease((t - 0.3) / 0.5)
    draw_ink(cr, joints(pose(x=330, fua=lerp(12, 80, u), ffa=lerp(5, 95, u), nod=4 * u)))
    cr.set_line_width(6); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for i, (bx, by, w) in enumerate(((700, GY - 6, 170), (860, GY - 6, 130), (760, GY - 126, 150))):
        cr.rectangle(bx - w / 2, by - 114, w, 114); cr.set_source_rgb(0.80, 0.72, 0.60); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
        cr.move_to(bx - w / 2, by - 80); cr.line_to(bx + w / 2, by - 80); cr.stroke()
    s = pop(t, T * 0.45)
    if s > 0:
        bubble(cr, 780, GY - 370, 260 * s, 130 * s, 1, tail=1); put(cr, label("நாளை", 54, (38, 26, 20, 255)), 780, GY - 372, 1, s)


def ink_rest(cr, t, T):  # resting is not failing
    tree(cr, 300); ink_lying(cr, 820, t)
    z = label("Z", 64, (38, 26, 20, 255))
    for i in range(3):
        u = (t * 0.45 + i / 3) % 1; put(cr, z, 480 + 60 * u + 26 * i, GY - 190 - 170 * u, math.sin(math.pi * u), 0.5 + 0.6 * u)
    for i in range(3):
        u = (t * 0.22 + i / 3) % 1; lx = 240 + i * 60 + 40 * math.sin(u * 5 + i); ly = GY - 300 + 290 * u
        cr.save(); cr.translate(lx, ly); cr.rotate(u * 5); cr.scale(1, 0.5); cr.set_source_rgba(0.35, 0.50, 0.30, math.sin(math.pi * u)); cr.arc(0, 0, 16, 0, 2 * math.pi); cr.fill(); cr.restore()


def ink_newpage(cr, t, T):  # tomorrow is a new page
    draw_ink(cr, joints(pose(x=260, fua=70, ffa=95, nod=-4)))
    x0, y0, w, h = 520, GY - 470, 380, 440; u = clamp((t - T * 0.25) / (T * 0.4))
    cr.rectangle(x0, y0, w, h); cr.set_source_rgb(*PAPER_L); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
    sx, sy = x0 + w / 2, y0 + h / 2 + 10; cr.set_source_rgba(0.93, 0.70, 0.28, 0.8); cr.arc(sx, sy, 62, 0, 2 * math.pi); cr.fill(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.arc(sx, sy, 64, 0, 2 * math.pi); cr.stroke()
    for i in range(12):
        a = i / 12 * 2 * math.pi + t * 0.3; cr.move_to(sx + 82 * math.cos(a), sy + 82 * math.sin(a)); cr.line_to(sx + 112 * math.cos(a), sy + 112 * math.sin(a)); cr.stroke()
    if u < 1:   # the old, scribbled page lifts away to the left
        ww = w * (1 - ease(u)); cr.move_to(x0, y0); cr.line_to(x0 + ww, y0 - 50 * math.sin(math.pi * u)); cr.line_to(x0 + ww, y0 + h - 50 * math.sin(math.pi * u)); cr.line_to(x0, y0 + h); cr.close_path()
        cr.set_source_rgb(0.86, 0.80, 0.70); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
        if ww > 120:
            cr.set_line_width(5)
            for i in range(5): cr.move_to(x0 + 30, y0 + 70 + i * 70); cr.line_to(x0 + ww - 30, y0 + 70 + i * 70 - 40 * math.sin(math.pi * u) * (ww / w)); cr.stroke()
    for i in range(4): cr.set_source_rgb(*INK); cr.arc(x0 + 60 + i * 86, y0, 13, 0, 2 * math.pi); cr.fill()


def ink_word(cr, t, T):
    draw_ink(cr, joints(pose(x=350, fua=150, ffa=165 + 16 * math.sin(t * 7), nod=-4)))
    dots_bubble(cr, 700, 880, pop(t, 0.25), t, ink=True)


# ---- ink: what real love looks like (script 12) ----
def ink4_hook(cr, t, T):
    A = joints(pose(x=450, fua=40, ffa=30, bua=-12, bfa=-5)); B = joints(pose(x=640, bua=-40, bfa=-30, fua=12, ffa=5), k=K * 0.94)
    draw_ink(cr, A); draw_ink(cr, B, k=K * 0.94); heart(cr, 545, A["head"][1] - 130 - 8 * math.sin(t * 3), 44 * (1 + 0.08 * math.sin(t * 6)), 1)


def ink_silence(cr, t, T):  # understands your silence
    A = joints(pose(x=400, nod=-10, **SIT)); B = joints(pose(x=640, nod=4, **dict(SIT, fua=-70, ffa=-60)), k=K * 0.94)
    draw_ink(cr, A); draw_ink(cr, B, k=K * 0.94)
    dots_bubble(cr, 330, A["head"][1] - 170, pop(t, 0.2) * 0.8, t * 0.4, ink=True)
    s = pop(t, T * 0.5)
    if s > 0:
        bubble(cr, 760, B["head"][1] - 170, 150 * s, 120 * s, 1, tail=-1); heart(cr, 760, B["head"][1] - 170, 26 * s, 1)


def ink_growth(cr, t, T):  # is glad when you grow
    cr.set_source_rgb(*INK); cr.set_line_width(7); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in range(3): cr.rectangle(560 + i * 150, GY - 70 * (i + 1), 470 - i * 150, 70 * (i + 1) - 4 if i == 0 else 70); cr.stroke()
    u = clamp(t / (T * 0.75)); x = lerp(600, 940, u); step = min(3, int((x - 560) // 150) + 1); gy = GY - 70 * step
    draw_ink(cr, joints(walk(x, t * 6, amp=22), k=K * 0.8, gy=gy), k=K * 0.8)
    star(cr, 990, GY - 440 - 10 * math.sin(t * 4), 44 * pop(t, T * 0.7), (0.84, 0.59, 0.16), 1, 0.2 * math.sin(t * 3))
    hop = abs(math.sin(t * 7)) * 26
    draw_ink(cr, joints(pose(x=300, lift=hop, fua=140, ffa=160, bua=-140, bfa=-160, nod=4)))


def ink_respect(cr, t, T):  # keeps respect even when angry
    u = ease((t - T * 0.45) / 0.5)
    A = joints(pose(x=360, torso=lerp(-8, 0, u), fua=lerp(100, 78, u), ffa=lerp(150, 86, u))); B = joints(pose(x=720, torso=lerp(8, 0, u), bua=lerp(-100, -78, u), bfa=lerp(-150, -86, u), fua=12, ffa=5))
    draw_ink(cr, A); draw_ink(cr, B)
    MS.scribble_cloud(cr, 540, A["head"][1] - 190 - 60 * u, 1 - u, int(t * 6))
    cr.set_source_rgba(0.75, 0.25, 0.2, 1 - u); cr.set_line_width(6); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(548, A["head"][1] - 140); cr.line_to(526, A["head"][1] - 96); cr.line_to(552, A["head"][1] - 96); cr.line_to(532, A["head"][1] - 50); cr.stroke()
    heart(cr, 540, A["head"][1] - 150, 34 * pop(t, T * 0.8), 1)


def ink_space(cr, t, T):  # room to be yourself
    hop = abs(math.sin(t * 5)) * 30; sw = math.sin(t * 5) * 30
    J = joints(pose(x=380, lift=hop, fua=110 + sw, ffa=140 + sw, bua=-110 + sw, bfa=-140 + sw, fth=18 + sw * 0.4, bth=-18 + sw * 0.4, nod=sw * 0.2)); draw_ink(cr, J)
    cr.set_source_rgba(*INK, 0.55); cr.set_line_width(4); cr.set_dash([12, 16], t * 30); cr.arc(380, GY - 200, 250, 0, 2 * math.pi); cr.stroke(); cr.set_dash([])
    for i in range(3):
        u = (t * 0.6 + i / 3) % 1; music_note(cr, 250 + i * 120 + 20 * math.sin(u * 6), J["head"][1] - 80 - 120 * u, 1.2, math.sin(math.pi * u))
    draw_ink(cr, joints(pose(x=880, nod=-4, **dict(SIT, fua=-70, ffa=-60)), k=K * 0.9), k=K * 0.9)
    heart(cr, 880, GY - 330 - 8 * math.sin(t * 3), 24, 1)


SCENES.update({f.__name__: f for f in (m3_hook, m_halo, m_first, m_blame, m_same, m4_hook, m_name, m_contagion, m_sadmem, m_adapt, m_word,
                                        ink3_hook, ink_did, ink_notall, ink_rest, ink_newpage, ink_word, ink4_hook, ink_silence, ink_growth, ink_respect, ink_space)})


# ================= geo style: faceted geometric characters (motivation reels) =================
G_BG, G_SUN, G_FLOOR, G_DARK = (0.937, 0.902, 0.847), (0.910, 0.718, 0.627), (0.804, 0.749, 0.682), (0.165, 0.133, 0.188)
TEAL = dict(l=(0.18, 0.55, 0.53), m=(0.12, 0.44, 0.42), d=(0.08, 0.31, 0.30), hi=(0.50, 0.76, 0.72), skin=(0.914, 0.765, 0.659), skin_d=(0.851, 0.663, 0.549), hair=(0.165, 0.133, 0.188))
PLUM = dict(l=(0.48, 0.23, 0.41), m=(0.36, 0.16, 0.31), d=(0.24, 0.11, 0.21), hi=(0.66, 0.40, 0.58), skin=(0.788, 0.561, 0.420), skin_d=(0.710, 0.478, 0.345), hair=(0.118, 0.102, 0.133))
MUST, MUST_D = (0.886, 0.659, 0.231), (0.769, 0.533, 0.165)
THEME["geo"] = dict(text=(42, 34, 48, 255), dot=G_DARK, dot_off=(0.165, 0.133, 0.188, 0.25))


def bg_geo():
    rng = np.random.default_rng(5); img = np.empty((H, W, 3), np.float32); img[:] = np.array(G_BG, np.float32) * 255
    img[GY:] = np.array(G_FLOOR, np.float32) * 255; img += rng.normal(0, 1.6, (H, W, 1))
    return MS.to_surface(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)))


def geo_under(cr, t):   # the peach sun drifts slowly behind every scene
    cr.save(); cr.rectangle(0, 0, W, GY); cr.clip(); cr.set_source_rgb(*G_SUN); cr.arc(540 + 26 * math.sin(t * 0.5), 930 + 16 * math.cos(t * 0.4), 400, 0, 2 * math.pi); cr.fill(); cr.restore()


def poly(cr, pts, col, a=1.0):
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()


def fseg(cr, p0, p1, w0, w1, cl, cd, a=1.0):   # a tapered limb split into a light and a dark facet
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    poly(cr, [(p0[0] + nx * w0, p0[1] + ny * w0), p0, p1, (p1[0] + nx * w1, p1[1] + ny * w1)], cd, a)
    poly(cr, [(p0[0] - nx * w0, p0[1] - ny * w0), p0, p1, (p1[0] - nx * w1, p1[1] - ny * w1)], cl, a)


def draw_geo(cr, J, k=K, c=TEAL, t=0.0, a=1.0, face=1):
    def arm(s):
        fseg(cr, J["sh"], J[s + "el"], 15 * k, 12 * k, c["l"], c["d"], a); fseg(cr, J[s + "el"], J[s + "ha"], 12 * k, 9 * k, c["m"], c["d"], a)
        hx, hy = J[s + "ha"]; poly(cr, [(hx + 11 * k * math.cos(i * math.pi / 3), hy + 11 * k * math.sin(i * math.pi / 3)) for i in range(6)], c["skin"], a)
    def leg(s):
        fseg(cr, J["hip"], J[s + "kn"], 16 * k, 13 * k, (0.24, 0.20, 0.28), G_DARK, a); fseg(cr, J[s + "kn"], J[s + "ft"], 13 * k, 10 * k, (0.24, 0.20, 0.28), G_DARK, a)
        fx, fy = J[s + "ft"]; poly(cr, [(fx - 10 * k, fy - 6 * k), (fx + face * 28 * k, fy + 2 * k), (fx + face * 28 * k, fy + 9 * k), (fx - 10 * k, fy + 9 * k)], G_DARK, a)
    arm("b"); leg("b"); leg("f")
    hip, nk = J["hip"], J["neck"]; ax, ay = hip[0] - nk[0], hip[1] - nk[1]; L = math.hypot(ax, ay) or 1; ax, ay = ax / L, ay / L; nx, ny = -ay, ax
    sl, sr = (nk[0] - nx * 40 * k, nk[1] - ny * 40 * k + 10 * k), (nk[0] + nx * 40 * k, nk[1] + ny * 40 * k + 10 * k)
    hm = (hip[0] + ax * 46 * k, hip[1] + ay * 46 * k); hl, hr = (hm[0] - nx * 54 * k, hm[1] - ny * 54 * k), (hm[0] + nx * 54 * k, hm[1] + ny * 54 * k)
    mid = (lerp(nk[0], hm[0], 0.5), lerp(nk[1], hm[1], 0.5)); top = (nk[0], nk[1] + 4 * k)
    poly(cr, [sl, top, sr, hr, hl], c["m"], a); poly(cr, [sl, top, mid, hl], c["l"], a); poly(cr, [top, sr, hr, mid], c["d"], a)
    poly(cr, [mid, hl, hm], c["hi"], 0.55 * a); poly(cr, [top, (top[0] - nx * 18 * k + ax * 44 * k, top[1] - ny * 18 * k + ay * 44 * k), (top[0] + ax * 62 * k, top[1] + ay * 62 * k)], c["hi"], a)
    b0 = (lerp(sl[0], hl[0], 0.62), lerp(sl[1], hl[1], 0.62)); b1 = (lerp(sr[0], hr[0], 0.62), lerp(sr[1], hr[1], 0.62))
    poly(cr, [b0, b1, (b1[0] + ax * 12 * k, b1[1] + ay * 12 * k), (b0[0] + ax * 12 * k, b0[1] + ay * 12 * k)], MUST, a)
    arm("f")
    hx, hy = J["head"]; r = 33 * k
    poly(cr, [(nk[0] - 9 * k, nk[1] + 12 * k), (nk[0] + 9 * k, nk[1] + 12 * k), (hx + 8 * k, hy + r * 0.7), (hx - 8 * k, hy + r * 0.7)], c["skin_d"], a)
    hexp = [(hx - r * 0.78, hy - r * 0.95), (hx + r * 0.78, hy - r * 0.95), (hx + r * 0.92, hy + 0.05 * r), (hx + r * 0.5, hy + r), (hx - r * 0.5, hy + r), (hx - r * 0.92, hy + 0.05 * r)]
    poly(cr, hexp, c["skin"], a); poly(cr, [(hx, hy - r * 0.95), hexp[1], hexp[2], hexp[3], (hx, hy + r)], c["skin_d"], a)
    poly(cr, [(hx - r * 1.02, hy - r * 0.55), (hx - r * 0.85, hy - r * 1.25), (hx + r * 0.1, hy - r * 1.5), (hx + r * 0.95, hy - r * 1.2), (hx + r * 1.05, hy - r * 0.4), (hx + r * 0.78, hy - r * 0.9), (hx - r * 0.78, hy - r * 0.9)], c["hair"], a)
    cr.set_source_rgba(*c["hair"], a); cr.set_line_width(3.2 * k); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 3.4) > 3.25
    for ex in (-0.38, 0.38):
        x = hx + ex * r + face * 3 * k
        if blink: cr.move_to(x - 6 * k, hy - 2 * k); cr.line_to(x + 6 * k, hy - 2 * k); cr.stroke()
        else: cr.arc(x, hy - 3 * k, 3.6 * k, 0, 2 * math.pi); cr.fill()
    poly(cr, [(hx - 8 * k + face * 3 * k, hy + r * 0.45), (hx + 8 * k + face * 3 * k, hy + r * 0.45), (hx + face * 3 * k, hy + r * 0.62)], (0.71, 0.33, 0.29), a)


def gstar(cr, x, y, r, rot=0.0, a=1.0):
    star(cr, x, y, r, MUST, a, rot); star(cr, x, y, r * 0.55, (0.96, 0.82, 0.45), a, rot)


def gcard(cr, x, y, w, h, col=(0.98, 0.96, 0.92)):
    poly(cr, [(x + 10, y + 12), (x + w + 10, y + 12), (x + w + 10, y + h + 12), (x + 10, y + h + 12)], G_DARK, 0.18); poly(cr, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], col)


def gtick(cr, x, y, s, col=TEAL["m"]):
    if s <= 0: return
    cr.set_source_rgb(*col); cr.set_line_width(11); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x - 20 * s, y); cr.line_to(x - 5 * s, y + 18 * s); cr.line_to(x + 24 * s, y - 20 * s); cr.stroke()


def gbubble(cr, x, y, s, col, tail=-1):
    if s < 0.05: return
    w, h = 190 * s, 120 * s
    poly(cr, [(x - w / 2, y - h / 2 + 18), (x - w / 2 + 18, y - h / 2), (x + w / 2 - 18, y - h / 2), (x + w / 2, y - h / 2 + 18), (x + w / 2, y + h / 2 - 18), (x + w / 2 - 18, y + h / 2),
              (x + tail * w * 0.05, y + h / 2), (x + tail * w * 0.28, y + h / 2 + 36 * s), (x + tail * w * 0.22, y + h / 2), (x - w / 2 + 18, y + h / 2), (x - w / 2, y + h / 2 - 18)], col)
    cr.set_source_rgb(0.98, 0.96, 0.92)
    for i in range(3): cr.arc(x + (i - 1) * 40 * s, y, 9 * s, 0, 2 * math.pi); cr.fill()


def geo_hook(cr, t, T):
    t0, dd = min(1.0, T * 0.2), min(0.8, T * 0.35); u = ease((t - t0) / dd)
    J = joints(pose(x=540, fua=lerp(10, 140, u), ffa=lerp(4, 160, u), bua=lerp(-10, -140, u), bfa=lerp(-4, -160, u), nod=-4 * u)); draw_geo(cr, J, t=t)
    for i in range(6):
        a = -math.pi / 2 + (i - 2.5) * 0.5; r = 250 + 14 * math.sin(t * 4 + i); gstar(cr, J["head"][0] + r * math.cos(a), J["head"][1] + 40 + r * math.sin(a), 20 * u * (0.8 + 0.2 * math.sin(t * 5 + i)), t + i)


def geo_outro(cr, t, T):
    draw_geo(cr, joints(pose(x=330, fua=150, ffa=165 + 16 * math.sin(t * 7), nod=-4)), t=t)
    gbubble(cr, 700, 880, pop(t, 0.25) * 1.25, PLUM["m"])
    draw_geo(cr, joints(pose(x=900, nod=4, bua=-12, bfa=-5), k=K * 0.8), k=K * 0.8, c=PLUM, t=t + 1, face=-1)


def geo_unfinished(cr, t, T):
    draw_geo(cr, joints(pose(x=260, fua=78, ffa=92, nod=-4)), t=t); gcard(cr, 520, 760, 380, 440)
    for i in range(3):
        y = 850 + i * 130; poly(cr, [(560, y - 30), (620, y - 30), (620, y + 30), (560, y + 30)], G_FLOOR); poly(cr, [(650, y - 10), (860 - 50 * (i == 1), y - 10), (860 - 50 * (i == 1), y + 10), (650, y + 10)], TEAL["hi"])
        gtick(cr, 590, y, pop(t, 0.3 + i * T * 0.2))


def geo_lesson(cr, t, T):
    for i in range(3): poly(cr, [(520 + i * 150, GY - 70 * (i + 1)), (1000, GY - 70 * (i + 1)), (1000, GY - 70 * i), (520 + i * 150, GY - 70 * i)], [TEAL["hi"], TEAL["l"], TEAL["m"]][i])
    x = lerp(300, 930, clamp(t / (T * 0.85))); step = 0 if x < 520 else min(3, int((x - 520) // 150) + 1)
    draw_geo(cr, joints(walk(x, t * 6, amp=22), gy=GY - 70 * step), t=t); gstar(cr, 950, GY - 520 - 10 * math.sin(t * 4), 36 * pop(t, T * 0.7), t)


def geo_no(cr, t, T):
    up = ease((t - 0.7) / 0.4); draw_geo(cr, joints(mix(pose(x=330), pose(x=330, torso=4, fua=92, ffa=100), up)), t=t)
    for i in range(3):
        xin = lerp(1200, 600 + i * 130, ease((t - i * 0.2) / 0.8)); back = ease((t - 1.2 - i * 0.1) / 0.8); x = lerp(xin, 1300, back); h = 130 - 20 * i
        poly(cr, [(x - 55, GY - h), (x + 55, GY - h), (x + 55, GY), (x - 55, GY)], [PLUM["l"], PLUM["m"], PLUM["d"]][i]); poly(cr, [(x - 55, GY - h), (x + 55, GY - h), (x - 55, GY - h + 50)], PLUM["hi"], 0.6)


def geo_wins(cr, t, T):
    cyc = (t - 0.6) % 1.0 if t > 0.6 else -1; jump = math.sin(math.pi * cyc / 0.7) if 0 <= cyc <= 0.7 else 0; arms = ease((t - 0.4) / 0.3)
    draw_geo(cr, joints(pose(x=420, lift=jump * 110, fua=lerp(10, 135, arms), ffa=lerp(4, 160, arms), bua=lerp(-10, -135, arms), bfa=lerp(-4, -160, arms))), t=t)
    r = ease(t / 0.8); sx, sy = 760, lerp(GY - 20, GY - 380, r); gstar(cr, sx, sy, 60 * (0.4 + 0.6 * r), t * 1.5)
    for i in range(12):
        u = ((t - 0.8) * 0.9 + i / 12) % 1
        if t > 0.8: a = i * 2.4; rr = 60 + 240 * u; poly(cr, [(sx + rr * math.cos(a), sy + rr * math.sin(a) * 0.8 - 12), (sx + rr * math.cos(a) + 12, sy + rr * math.sin(a) * 0.8 + 10), (sx + rr * math.cos(a) - 12, sy + rr * math.sin(a) * 0.8 + 10)], [MUST, TEAL["l"], PLUM["l"]][i % 3], 1 - u)


def geo_door(cr, t, T):
    op = ease((t - 0.5) / 0.9); poly(cr, [(700, GY - 520), (960, GY - 520), (960, GY), (700, GY)], G_DARK); poly(cr, [(716, GY - 504), (944, GY - 504), (944, GY), (716, GY)], (0.98, 0.90, 0.66))
    w = 228 * (1 - 0.8 * op); poly(cr, [(716, GY - 504), (716 + w, GY - 504 + 30 * op), (716 + w, GY - 26 * op), (716, GY)], PLUM["m"]); poly(cr, [(716, GY - 504), (716 + w, GY - 504 + 30 * op), (716, GY - 250)], PLUM["l"])
    draw_geo(cr, joints(walk(lerp(220, 560, t / T), t * 5.5, amp=22)), t=t)


def geo_spotlight(cr, t, T):
    u = ease(t / 0.7); poly(cr, [(480, 700), (600, 700), (820, GY), (260, GY)], (1.0, 0.95, 0.78), 0.55 * u)
    cr.save(); cr.translate(540, GY + 4); cr.scale(1, 0.16); cr.set_source_rgba(1.0, 0.93, 0.70, 0.8 * u); cr.arc(0, 0, 282, 0, 2 * math.pi); cr.fill(); cr.restore()
    draw_geo(cr, joints(pose(x=540, torso=lerp(-10, 0, u), nod=lerp(-14, 2, u), fua=20, ffa=-30, bua=-20, bfa=30)), t=t)


def geo_lookback(cr, t, T):
    for i in range(5):
        x = 170 + i * 110; s = pop(t, 0.1 + i * 0.15)
        if s > 0: poly(cr, [(x - 4, GY - 110 * s), (x + 4, GY - 110 * s), (x + 4, GY), (x - 4, GY)], G_DARK); poly(cr, [(x + 4, GY - 110 * s), (x + 58, GY - 88 * s), (x + 4, GY - 66 * s)], [TEAL["hi"], TEAL["l"], TEAL["m"], MUST_D, MUST][i])
    draw_geo(cr, joints(pose(x=840, bua=-95, bfa=-70, nod=10)), t=t, face=-1)


def geo_walkpath(cr, t, T):
    for i in range(4):
        x = (1180 - ((t * 190 + i * 330) % 1320)); h = 240 + 60 * (i % 2)
        poly(cr, [(x - 9, GY - 70), (x + 9, GY - 70), (x + 9, GY), (x - 9, GY)], G_DARK); poly(cr, [(x, GY - h), (x + 80, GY - 60), (x - 80, GY - 60)], TEAL["m"]); poly(cr, [(x, GY - h), (x, GY - 60), (x - 80, GY - 60)], TEAL["l"])
    draw_geo(cr, joints(walk(480 + 30 * math.sin(t), t * 6.2, amp=25)), t=t)


def geo_sunrise(cr, t, T):
    u = ease((t - 0.3) / 0.7); draw_geo(cr, joints(pose(x=420, torso=3 * u, fua=lerp(10, 125, u), ffa=lerp(4, 150, u), bua=lerp(-10, -125, u), bfa=lerp(-4, -150, u), nod=-6 * u)), t=t)
    cr.set_source_rgb(*G_DARK); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (bx, by) in enumerate(((700, 800), (800, 760), (880, 830))):
        x = bx + 40 * t; f = 12 + 8 * math.sin(t * 9 + i * 2); cr.move_to(x - 24, by - f); cr.line_to(x, by); cr.line_to(x + 24, by - f); cr.stroke()


def geo_night(cr, t, T):
    g = cairo.LinearGradient(0, 560, 0, GY); g.add_color_stop_rgba(0, 0.16, 0.14, 0.24, 0); g.add_color_stop_rgba(0.35, 0.16, 0.14, 0.24, 0.6 * ease(t / 0.6)); g.add_color_stop_rgba(1, 0.16, 0.14, 0.24, 0.6 * ease(t / 0.6))
    cr.set_source(g); cr.rectangle(0, 560, W, GY - 560); cr.fill()
    cr.set_source_rgb(0.98, 0.93, 0.75); cr.arc(800, 830, 62, 0, 2 * math.pi); cr.fill(); cr.set_source_rgb(0.50, 0.45, 0.50); cr.arc(828, 812, 54, 0, 2 * math.pi); cr.fill()
    for i, (sx, sy) in enumerate(((220, 780), (420, 840), (620, 760), (960, 960), (130, 960))): gstar(cr, sx, sy, 12 + 4 * math.sin(t * 3 + i * 2), 0)
    poly(cr, [(300, GY - 130), (520, GY - 130), (520, GY), (300, GY)], TEAL["d"]); poly(cr, [(300, GY - 130), (520, GY - 130), (300, GY - 60)], TEAL["m"])
    draw_geo(cr, joints(pose(x=410, hipy=142, torso=-4, fth=88, fsh=4, bth=80, bsh=0, fua=30, ffa=40, bua=20, bfa=30, nod=14)), t=t)


def geo_others(cr, t, T):
    draw_geo(cr, joints(pose(x=250, nod=4, fua=60, ffa=100), k=K * 0.85), k=K * 0.85, c=PLUM, t=t + 1); draw_geo(cr, joints(pose(x=860, nod=4, bua=-60, bfa=-100), k=K * 0.85), k=K * 0.85, c=PLUM, t=t + 2, face=-1)
    draw_geo(cr, joints(pose(x=550, nod=8 * math.sin(t * 3))), t=t)
    gbubble(cr, 300, 800 - 8 * math.sin(t * 4), pop(t, 0.2), PLUM["m"], tail=-1); gbubble(cr, 800, 770 - 8 * math.sin(t * 4 + 1), pop(t, 0.6), PLUM["l"], tail=1)


def geo_decide(cr, t, T):
    poly(cr, [(740, GY - 380), (756, GY - 380), (756, GY), (740, GY)], G_DARK)
    for sg, y, col, ph in ((-1, GY - 360, TEAL["m"], 0), (1, GY - 270, MUST, math.pi)):
        lit = 0.5 + 0.5 * math.sin(t * 4 + ph); x = 748 + sg * 20; poly(cr, [(x, y - 34), (x + sg * 150, y - 34), (x + sg * 200, y), (x + sg * 150, y + 34), (x, y + 34)], col, 0.45 + 0.55 * lit)
    draw_geo(cr, joints(pose(x=360, fua=150, ffa=205 + 6 * math.sin(t * 8), nod=6 * math.sin(t * 2.5))), t=t)


def geo_alone(cr, t, T):
    poly(cr, [(330, GY - 130), (560, GY - 130), (560, GY), (330, GY)], PLUM["m"]); poly(cr, [(330, GY - 130), (560, GY - 130), (330, GY - 60)], PLUM["l"])
    J = joints(pose(x=450, hipy=142, torso=-6, fth=88, fsh=4, bth=80, bsh=0, fua=40, ffa=110, bua=30, bfa=104, nod=-10)); draw_geo(cr, J, t=t)
    hx, hy = J["fha"]; o = ease(t / 0.8); poly(cr, [(hx - 6, hy - 40), (hx + 70 * o, hy - 56), (hx + 70 * o, hy + 6), (hx - 6, hy + 18)], (0.98, 0.96, 0.92)); poly(cr, [(hx - 12, hy - 42), (hx - 4, hy - 42), (hx - 4, hy + 20), (hx - 12, hy + 20)], MUST_D)
    for i in range(4):
        u = (t * 0.5 + i / 4) % 1; gstar(cr, hx + 30 + 50 * math.sin(i * 2 + t), hy - 60 - 150 * u, 12, t, math.sin(math.pi * u))


def geo_negbias(cr, t, T):
    draw_geo(cr, joints(pose(x=220, fua=78, ffa=92, nod=-4)), t=t)
    for i in range(5):
        x = 430 + i * 130; on = i == 2; s = pop(t, 0.15 + i * 0.1) * (1.25 + 0.08 * math.sin(t * 6) if on and t > T * 0.45 else 1)
        if s > 0: poly(cr, [(x + 46 * s * math.cos(j * math.pi / 3), 900 + 46 * s * math.sin(j * math.pi / 3)) for j in range(6)], MUST if (on and t > T * 0.45) else G_FLOOR)


def geo_books(cr, t, T):
    draw_geo(cr, joints(pose(x=300, fua=70, ffa=95, nod=-4)), t=t)
    for i in range(5):
        s = pop(t, 0.2 + i * T * 0.14)
        if s > 0:
            y = GY - 62 * i - 62 * s; x = 640 + 16 * (i % 2); col = [TEAL["m"], MUST, PLUM["m"], TEAL["l"], MUST_D][i]
            poly(cr, [(x, y), (x + 260, y), (x + 260, y + 58), (x, y + 58)], col); poly(cr, [(x + 20, y + 8), (x + 240, y + 8), (x + 240, y + 18), (x + 20, y + 18)], (0.98, 0.96, 0.92), 0.8)


def geo_help(cr, t, T):
    g = ease((t - 0.4) / 0.6); A = joints(pose(x=380, fua=lerp(40, 82, g), ffa=lerp(60, 88, g))); draw_geo(cr, A, t=t)
    B = joints(pose(x=760, bua=lerp(-12, -82, g), bfa=lerp(-5, -88, g), fua=-12, ffa=-5), k=K * 0.9); draw_geo(cr, B, k=K * 0.9, c=PLUM, t=t + 1, face=-1)
    gstar(cr, lerp(A["fha"][0] + 30, B["bha"][0] - 30, ease((t - 0.9) / 0.7)), A["fha"][1] - 20 - 30 * math.sin(math.pi * clamp((t - 0.9) / 0.7)), 34, t * 2)


def geo_replay(cr, t, T):
    J = joints(pose(x=420, fua=150, ffa=205, nod=-8)); draw_geo(cr, J, t=t)
    for i, (bx, by) in enumerate(((640, 860), (790, 800), (940, 880))):
        s = pop(t, 0.2 + i * T * 0.16)
        if s > 0: poly(cr, [(bx + 62 * s * math.cos(j * math.pi / 3 + 0.5), by + 62 * s * math.sin(j * math.pi / 3 + 0.5) - 8 * math.sin(t * 3 + i)) for j in range(6)], [TEAL["hi"], MUST, PLUM["hi"]][i]); gstar(cr, bx, by - 8 * math.sin(t * 3 + i), 20 * s, t)


def geo_cloud(cr, t, T):
    u = ease((t - T * 0.45) / (T * 0.4)); J = joints(mix(pose(x=480, torso=-12, nod=-14), pose(x=480), u)); cx, cy = J["head"][0] + 350 * u, J["head"][1] - 210 - 60 * u
    poly(cr, [(cx - 130, cy + 40), (cx - 110, cy - 20), (cx - 40, cy - 60), (cx + 50, cy - 50), (cx + 120, cy), (cx + 130, cy + 40)], (0.45, 0.42, 0.48), 1 - 0.8 * u); poly(cr, [(cx - 110, cy - 20), (cx - 40, cy - 60), (cx - 20, cy + 40), (cx - 130, cy + 40)], (0.58, 0.55, 0.60), 1 - 0.8 * u)
    cr.set_source_rgba(0.30, 0.45, 0.60, (1 - u) ** 2); cr.set_line_width(5)
    for i in range(6):
        v = (t * 1.5 + i * 0.3) % 1; x = cx - 90 + i * 36; y = cy + 50 + 170 * v; cr.move_to(x, y); cr.line_to(x - 6, y + 22); cr.stroke()
    draw_geo(cr, J, t=t)


def geo_putdown(cr, t, T):
    draw_geo(cr, joints(pose(x=300, fua=80, ffa=100 + 5 * math.sin(t * 9), nod=-6)), t=t); gcard(cr, 520, 800, 400, 300)
    cr.set_source_rgb(*G_DARK); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        u = clamp((t - 0.3 - i * T * 0.2) / (T * 0.2))
        if u > 0: cr.move_to(570, 880 + i * 75); cr.line_to(570 + (300 - 80 * (i == 2)) * u, 880 + i * 75); cr.stroke()


def geo_opinions(cr, t, T):
    x = lerp(380, 620, t / T); draw_geo(cr, joints(walk(x, t * 5.2, amp=24)), t=t)
    for i, (sx, sy, t0) in enumerate(((1000, 800, 0.1), (90, 880, 0.6), (1010, 940, 1.1), (100, 780, 1.6))):
        u = (t - t0) / 1.2
        if 0 <= u <= 1: gbubble(cr, lerp(sx, x + (150 if sx > 540 else -150), ease(u)), lerp(sy, 860, ease(u)), min(1, u * 4) * (1 - ease((u - 0.6) / 0.4)), [PLUM["m"], PLUM["l"], PLUM["d"], PLUM["m"]][i], tail=1 if sx > 540 else -1)


def geo_heart(cr, t, T):
    u = ease((t - 0.2) / 0.5); J = joints(pose(x=540, fua=lerp(12, 28, u), ffa=lerp(5, -118, u), bua=lerp(-12, -28, u), bfa=lerp(-5, 118, u), nod=6 * u)); draw_geo(cr, J, t=t)
    for i in range(5):
        v = (t * 0.5 + i / 5) % 1
        if t > 0.6: heart(cr, J["head"][0] - 140 + i * 70 + 12 * math.sin(v * 6 + i), J["head"][1] - 80 - 170 * v, 18 * (0.6 + 0.4 * v), math.sin(math.pi * v), (0.71, 0.33, 0.29))


SCENES.update({f.__name__: f for f in (geo_hook, geo_outro, geo_unfinished, geo_lesson, geo_no, geo_wins, geo_door, geo_spotlight, geo_lookback, geo_walkpath, geo_sunrise, geo_night,
                                        geo_others, geo_decide, geo_alone, geo_negbias, geo_books, geo_help, geo_replay, geo_cloud, geo_putdown, geo_opinions, geo_heart)})


# ---------------- text ----------------
class Caption:
    def __init__(self, text, col, size=68, lh=106, top=270, maxw=930):
        self.f = MS.load_font(size); d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        words, lines, cur = text.split(), [], ""
        for w in words:
            test = (cur + " " + w).strip()
            if d.textlength(test, font=self.f) <= maxw or not cur: cur = test
            else: lines.append(cur); cur = w
        lines.append(cur)
        self.lines = [MS.clusters(l) for l in lines]; self.x0 = [(W - d.textlength(l, font=self.f)) / 2 for l in lines]
        self.total = sum(len(l) for l in self.lines); self.lh, self.top, self.col, self.cache = lh, top, col, (None, None)

    def surface(self, n):
        n = max(0, min(self.total, n))
        if self.cache[0] != n:
            im = Image.new("RGBA", (W, self.lh * len(self.lines) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); left = n
            for i, cl in enumerate(self.lines):
                k = min(left, len(cl)); left -= k
                if k: d.text((self.x0[i], 10 + i * self.lh), "".join(cl[:k]), font=self.f, fill=self.col)
                if left <= 0: break
            if self.col[0] > 200:   # light text on the dark theme gets a soft shadow
                sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), mask=im.getchannel("A")); im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)), im)
            self.cache = (n, MS.to_surface(im))
        return self.cache[1][0]


# ---------------- render ----------------
def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; style = spec["style"]; th = THEME[style]
    bg, _keep = {"ink": bg_ink, "match": bg_match, "geo": bg_geo}[style]()
    scenes = spec["scenes"]; starts = np.cumsum([0] + [s["dur"] for s in scenes]); total = float(starts[-1])
    caps = [Caption(s["text"], th["text"]) for s in scenes]
    brand = label("பேசும் மனம்", 54, th["text"])
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)

    def render(t):
        i = min(len(scenes) - 1, int(np.searchsorted(starts, t, side="right") - 1)); tin = t - starts[i]; T = scenes[i]["dur"]
        cr.set_source_surface(bg, 0, 0); cr.paint()
        if style == "geo": geo_under(cr, t)
        cr.save(); SCENES[scenes[i]["fn"]](cr, tin, T); cr.restore(); cr.new_path(); cr.set_dash([])
        if 0 < i < len(scenes) - 1:   # progress dots for the content scenes
            n = len(scenes) - 2
            for j in range(n):
                x = W / 2 + (j - (n - 1) / 2) * 46
                if j <= i - 1: cr.set_source_rgba(*th["dot"], 1); cr.arc(x, 205, 9 if j == i - 1 else 7, 0, 2 * math.pi)
                else: cr.set_source_rgba(*th["dot_off"]); cr.arc(x, 205, 6, 0, 2 * math.pi)
                cr.fill()
        c = caps[i]   # the hook is complete on frame 0 (cover); other lines type in with the voice
        n = c.total if i == 0 else int(c.total * clamp(tin / (T * 0.55)) + 0.999)
        cr.set_source_surface(c.surface(n), 0, c.top); cr.paint()
        cr.set_source_surface(brand, (W - brand.get_width()) / 2, 1520); cr.paint_with_alpha(0.9)

    os.makedirs("/tmp/styles", exist_ok=True)
    if os.environ.get("STILLS"):
        for v in os.environ["STILLS"].split(","):
            render(float(v)); surf.flush(); surf.write_to_png(f"/tmp/styles/still_{v}.png")
        print("stills ok"); return
    MS.music("/tmp/styles/music.wav", total)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if spec.get("voice"):
        cmd += ["-i", spec["voice"], "-i", "/tmp/styles/music.wav", "-filter_complex",
                "[1:a]highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,apad[v];[2:a]highpass=f=30:poles=2,bass=g=-4:f=100,volume=0.20,aresample=48000[m];"
                "[v][m]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.89[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-i", "/tmp/styles/music.wav", "-af", "highpass=f=30:poles=2,bass=g=-3:f=90"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        render(f / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); print("done", out, round(total, 2))


if __name__ == "__main__":
    main()

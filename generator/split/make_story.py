"""Paper-and-ink stick-figure story reel (Tamil), drawn fully in code. Original content.
Story: carrying a heavy rock uphill -> putting it down -> walking light to the top.
Usage: python3 make_story.py out.mp4        (STILLS=2,6,8,12,16 -> PNG previews in /tmp/story)
"""
import math, os, subprocess, sys, unicodedata, wave
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 17.0
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "BalooThambi2.ttf")
FONT_WGHT = 700
TEXT_COL = (38, 26, 20, 255)      # dark ink
ACCENT_COL = (150, 44, 28, 255)   # deep red-brown for the last line of each caption
INK = (0.11, 0.09, 0.08)
PAPER = (238, 226, 202)

TEXTS = [  # (start, end, lines)
    (0.0, 5.3, ["எல்லாச் சுமைகளையும்", "தூக்கிக்கொண்டே", "நடக்க வேண்டியதில்லை."]),
    (5.8, 9.5, ["சிலவற்றை", "இறக்கி வைக்கலாம்."]),
    (10.1, 99, ["அப்போதுதான்", "பாதை இலகுவாகும்."]),
]
ROCK_LABEL = "சுமை"
BRAND = "பேசும் மனம்"


def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t


def ground(x):
    return 1210 - 240 * ease((x - 150) / 650)


# ---------------- paper ----------------
def make_paper():
    rng = np.random.default_rng(7)
    low = Image.fromarray((rng.random((60, 34)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    low = (np.asarray(low, np.float32) / 255 - 0.5) * 7
    mid = Image.fromarray((rng.random((480, 270)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    mid = (np.asarray(mid, np.float32) / 255 - 0.5) * 4
    img = np.array(PAPER, np.float32)[None, None, :] + (low + mid)[..., None] + rng.normal(0, 2.2, (H, W, 1))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.75)) ** 2), 0, 1)
    img *= (1 - 0.12 * v ** 2.2)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for _ in range(420):  # paper fibres
        fx, fy = rng.random() * W, rng.random() * H; a = rng.random() * math.pi; L = 8 + rng.random() * 26
        col = (90, 66, 44, 26) if rng.random() < 0.6 else (255, 244, 224, 30)
        d.line([(fx, fy), (fx + L * math.cos(a), fy + L * math.sin(a))], fill=col, width=1)
    for _ in range(26):  # faint stains
        fx, fy, r = rng.random() * W, rng.random() * H, 20 + rng.random() * 60
        d.ellipse([fx - r, fy - r * 0.5, fx + r, fy + r * 0.5], fill=(120, 90, 60, 7))
    return Image.alpha_composite(im, ov.filter(ImageFilter.GaussianBlur(0.6)))


def to_surface(im):
    a = np.asarray(im.convert("RGBA"), np.float32)
    al = a[..., 3:4] / 255
    out = np.empty(a.shape, np.uint8)
    out[..., 0] = (a[..., 2:3] * al)[..., 0]; out[..., 1] = (a[..., 1:2] * al)[..., 0]
    out[..., 2] = (a[..., 0:1] * al)[..., 0]; out[..., 3] = a[..., 3]
    buf = bytearray(out.tobytes())
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, im.width, im.height), buf


# ---------------- static scenery ----------------
def draw_static(cr):
    rng = np.random.default_rng(11)
    cr.set_source_rgb(*INK); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    # sketchy ground line, drawn twice like a pen going over it
    for wdt, jit, al in ((4.5, 1.6, 1.0), (2.0, 3.5, 0.55)):
        cr.set_line_width(wdt); cr.set_source_rgba(*INK, al)
        x = -10
        cr.move_to(x, ground(x))
        while x < W + 10:
            x += 26
            cr.line_to(x, ground(x) + rng.normal(0, jit))
        cr.stroke()
    cr.set_source_rgba(*INK, 0.9)
    for _ in range(26):  # grass tufts
        x = rng.random() * W; y = ground(x) + 2
        cr.set_line_width(2.6)
        for k in (-1, 0, 1):
            cr.move_to(x + k * 4, y); cr.curve_to(x + k * 6, y - 10, x + k * 11, y - 18, x + k * 14 + rng.normal(0, 2), y - 22 - rng.random() * 10)
            cr.stroke()
    for _ in range(22):  # pebbles
        x = rng.random() * W; y = ground(x) + 14 + rng.random() * 70; r = 4 + rng.random() * 9
        cr.set_line_width(2.2); cr.save(); cr.translate(x, y); cr.scale(1, 0.55); cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore(); cr.stroke()
    cr.set_source_rgba(*INK, 0.5)
    for _ in range(160):  # soil dots and short dashes under the line
        x = rng.random() * W; y = ground(x) + 10 + rng.random() ** 1.6 * 190
        cr.set_line_width(2.0); cr.move_to(x, y); cr.line_to(x + rng.random() * 12, y + rng.normal(0, 1)); cr.stroke()
    # little flag waiting on the hilltop
    fx = 900; fy = ground(fx)
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(fx, fy); cr.line_to(fx, fy - 120); cr.stroke()
    cr.move_to(fx, fy - 120); cr.line_to(fx + 58, fy - 102); cr.line_to(fx, fy - 84); cr.close_path(); cr.fill()


# ---------------- figure ----------------
L_T, L_UA, L_FA, L_TH, L_SH, HEAD = 96, 46, 44, 56, 56, 31


def vec(p, ang, L):
    a = math.radians(ang); return (p[0] + L * math.sin(a), p[1] + L * math.cos(a))


def joints(P):
    hip = (P["x"], 0.0); up = 180 + P.get("torso", 0)
    J = {"hip": hip, "neck": vec(hip, up, L_T), "sh": vec(hip, up, L_T - 14), "head": vec(hip, up, L_T + HEAD - 6)}
    for s in ("f", "b"):
        e = vec(J["sh"], P[s + "ua"], L_UA); J[s + "el"] = e; J[s + "ha"] = vec(e, P[s + "fa"], L_FA)
        k = vec(hip, P[s + "th"], L_TH); J[s + "kn"] = k; J[s + "ft"] = vec(k, P[s + "sh"], L_SH)
    dy = min(ground(J[s + "ft"][0]) - 8 - J[s + "ft"][1] for s in ("f", "b")) - P.get("lift", 0)
    return {k: (v[0], v[1] + dy) for k, v in J.items()}


BASE = dict(x=540, torso=0, fua=10, ffa=4, bua=-10, bfa=-4, fth=10, fsh=4, bth=-10, bsh=-4)
def pose(**kw): P = dict(BASE); P.update(kw); return P


def mix(A, B, t):
    t = ease(t); return {k: lerp(A.get(k, B.get(k, 0)), B.get(k, A.get(k, 0)), t) for k in set(A) | set(B)}


def walk(x, ph, amp=26, torso=4):
    s = math.sin(ph)
    return pose(x=x, torso=torso, fth=amp * s, fsh=amp * s - 18 * max(0, -math.sin(ph + 0.9)) - 4,
                bth=-amp * s, bsh=-amp * s - 18 * max(0, math.sin(ph + 0.9)) - 4,
                fua=-24 * s, ffa=-24 * s + 16, bua=24 * s, bfa=24 * s + 16)


def draw_figure(cr, J):
    cr.set_source_rgb(*INK); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    def path(pts, w):
        cr.set_line_width(w); cr.move_to(*pts[0])
        for p in pts[1:]: cr.line_to(*p)
        cr.stroke()
    path([J["sh"], J["bel"], J["bha"]], 15); path([J["hip"], J["bkn"], J["bft"]], 17)
    path([J["hip"], J["neck"]], 21)
    path([J["hip"], J["fkn"], J["fft"]], 17); path([J["sh"], J["fel"], J["fha"]], 15)
    for s in ("f", "b"):  # feet
        fx, fy = J[s + "ft"]; path([(fx - 2, fy + 2), (fx + 20, fy + 3)], 13)
    cr.arc(J["head"][0], J["head"][1], HEAD, 0, 2 * math.pi); cr.fill()


# ---------------- props ----------------
ROCK_R = 84
_rr = np.random.default_rng(5)
ROCK_PTS = [(k / 15 * 2 * math.pi, ROCK_R * (0.86 + 0.2 * _rr.random())) for k in range(15)]
ROCK_HATCH = [(_rr.uniform(-50, 40), _rr.uniform(28, 62), _rr.uniform(14, 34)) for _ in range(9)]


def draw_rock(cr, cx, cy, rot, label):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot)
    cr.move_to(ROCK_PTS[0][1], 0)
    for a, r in ROCK_PTS[1:]: cr.line_to(r * math.cos(a), r * math.sin(a))
    cr.close_path()
    cr.set_source_rgb(0.66, 0.60, 0.52); cr.fill_preserve()
    cr.set_source_rgb(*INK); cr.set_line_width(6); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    cr.set_line_width(2.4); cr.set_source_rgba(*INK, 0.7)
    for hx, hy, hl in ROCK_HATCH:  # shading strokes on the lower side
        cr.move_to(hx, hy - 6); cr.line_to(hx + hl, hy + 2); cr.stroke()
    cr.set_source_surface(label, -label.get_width() / 2, -label.get_height() / 2 - 10); cr.paint()
    cr.restore()


def scribble_cloud(cr, cx, cy, alpha, seed):
    if alpha <= 0: return
    rng = np.random.default_rng(seed)
    cr.set_source_rgba(*INK, alpha * 0.92); cr.set_line_width(3.4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for lobes in range(2):
        pts = []
        for k in range(46):
            a = k / 46 * 2 * math.pi
            r = 1 + 0.16 * math.sin(a * 5 + lobes) + rng.normal(0, 0.035)
            pts.append((cx + 100 * r * math.cos(a), cy + 46 * r * math.sin(a)))
        cr.move_to(*pts[0])
        for p in pts[1:]: cr.line_to(*p)
        cr.close_path(); cr.stroke()
    cr.set_line_width(2.6)
    for k in range(16):  # dark scribble fill
        x0 = cx - 78 + k * 10 + rng.normal(0, 3); y0 = cy + rng.normal(0, 10)
        cr.move_to(x0, y0 - 22); cr.line_to(x0 + 14 + rng.normal(0, 4), y0 + 24); cr.stroke()


def rain(cr, cx, cy, t, alpha):
    if alpha <= 0: return
    cr.set_source_rgba(*INK, alpha * 0.75); cr.set_line_width(2.6)
    for k in range(9):
        u = (t * 1.5 + k * 0.37) % 1
        x = cx - 80 + (k * 53 % 170); y = cy + 50 + u * 190
        cr.move_to(x, y); cr.line_to(x - 7, y + 24); cr.stroke()


def sweat(cr, hx, hy, t):
    cr.set_source_rgb(*INK); cr.set_line_width(2.6)
    for k in range(3):
        u = (t * 1.2 + k / 3) % 1; a = -0.5 - k * 0.55
        x = hx + math.cos(a) * (HEAD + 12 + 30 * u); y = hy + math.sin(a) * (HEAD + 12 + 30 * u) + 20 * u * u
        cr.set_source_rgba(*INK, 1 - u)
        cr.move_to(x, y - 7); cr.curve_to(x + 6, y, x + 4, y + 7, x, y + 7); cr.curve_to(x - 4, y + 7, x - 6, y, x, y - 7); cr.stroke()


def sun(cr, cx, cy, r, t, seed):
    cr.save()
    cr.move_to(-10, -10)  # clip to the sky so the sun rises from behind the hill
    cr.line_to(-10, ground(-10))
    x = -10
    while x < W + 10:
        x += 20; cr.line_to(x, ground(x) - 3)
    cr.line_to(W + 10, -10); cr.close_path(); cr.clip()
    rng = np.random.default_rng(seed)
    cr.set_source_rgba(0.93, 0.72, 0.30, 0.55); cr.arc(cx, cy, r - 3, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(3.6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke()
    for k in range(16):
        a = k / 16 * 2 * math.pi + t * 0.25; L = (34 if k % 2 == 0 else 20) + rng.normal(0, 3)
        cr.move_to(cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a))
        cr.line_to(cx + (r + 14 + L) * math.cos(a), cy + (r + 14 + L) * math.sin(a)); cr.stroke()
    cr.restore()


def birds(cr, t, alpha):
    if alpha <= 0: return
    cr.set_source_rgba(*INK, alpha); cr.set_line_width(3.2); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (bx, by, sp) in enumerate([(250, 760, 34), (330, 715, 30), (190, 700, 38)]):
        x = bx + sp * t; y = by - 6 * t + 8 * math.sin(t * 2 + k); f = 10 + 7 * math.sin(t * 9 + k * 2)
        cr.move_to(x - 20, y - f); cr.curve_to(x - 10, y - f - 4, x - 4, y - 2, x, y)
        cr.curve_to(x + 4, y - 2, x + 10, y - f - 4, x + 20, y - f); cr.stroke()


# ---------------- text ----------------
def clusters(s):
    out = []
    for ch in s:
        if out and unicodedata.category(ch).startswith("M"): out[-1] += ch
        else: out.append(ch)
    return out


class Typer:
    def __init__(self, lines, size=72, lh=110, top=205):
        self.f = load_font(size); self.lh, self.top = lh, top
        self.lines = [clusters(l) for l in lines]
        d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        self.x0 = [(W - d.textlength(l, font=self.f)) / 2 for l in lines]
        self.total = sum(len(l) for l in self.lines); self.cache = {}

    def surface(self, n):
        n = max(0, min(self.total, n))
        if n not in self.cache:
            im = Image.new("RGBA", (W, self.lh * len(self.lines) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            left = n; cur = None
            for i, cl in enumerate(self.lines):
                k = min(left, len(cl)); left -= k
                if k:
                    s = "".join(cl[:k]); d.text((self.x0[i], 10 + i * self.lh), s, font=self.f, fill=ACCENT_COL if i == len(self.lines) - 1 else TEXT_COL)
                    cur = (self.x0[i] + d.textlength(s, font=self.f) + 6, 10 + i * self.lh)
                if left <= 0: break
            if cur and n < self.total:
                d.line([(cur[0], cur[1] + 20), (cur[0], cur[1] + 94)], fill=TEXT_COL, width=4)
            self.cache = {n: to_surface(im)}  # only the newest state is needed
        return self.cache[n][0]


def load_font(size):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([FONT_WGHT])
    except Exception: pass
    return f


def label_surface(s, size):
    f = load_font(size); d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    w = int(d.textlength(s, font=f)) + 20
    im = Image.new("RGBA", (w, int(size * 1.9)), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 4), s, font=f, fill=TEXT_COL)
    return to_surface(im)


# ---------------- music ----------------
def music(path, dur):
    SR = 44100; t = np.arange(int(SR * dur)) / SR; out = np.zeros_like(t)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67], [48, 52, 55, 60], [53, 57, 60, 65]]
    bar = 2.9
    for k in range(int(dur / bar) + 1):
        ch = prog[k % len(prog)]; s0 = int(k * bar * SR)
        if s0 >= len(t): break
        s1 = min(len(t), s0 + int((bar + 1.4) * SR)); tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - bar) * 2.0)
        for m in ch[:3]: out[s0:s1] += 0.02 * env * np.sin(2 * np.pi * note(m - 12) * tt)  # low pad, kept quiet
        for j, m in enumerate([ch[0], ch[2], ch[3], ch[1] + 12, ch[3], ch[2]]):
            a0 = s0 + int(j * bar / 6 * SR)
            if a0 >= len(t): break
            n = min(int(2.2 * SR), len(t) - a0); u = np.arange(n) / SR; f = note(m + 12)
            out[a0:a0 + n] += 0.05 * np.exp(-u * 2.6) * (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(4 * np.pi * f * u) + 0.1 * np.sin(6 * np.pi * f * u))
    for dl, g in [(0.09, 0.35), (0.23, 0.25), (0.41, 0.18), (0.67, 0.12)]:
        dd = int(dl * SR); y = out.copy(); y[dd:] += g * out[:-dd]; out = y
    out *= np.minimum(1, np.minimum(t / 1.2, (dur - t) / 1.8)); out /= np.max(np.abs(out)) * 1.2
    st = np.stack([out, np.roll(out, int(0.015 * SR))], 1)
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())


# ---------------- the story ----------------
X_STOP, X_TOP = 430, 770
CARRY = dict(torso=-30, fua=-158, ffa=-176, bua=-150, bfa=-170)


def figure_pose(t):
    if t < 5.4:  # trudging uphill under the rock
        x = lerp(150, X_STOP, t / 5.4); P = walk(x, t * 3.4, amp=15, torso=-30); P.update(CARRY)
        P["torso"] = -30 + 2 * math.sin(t * 3.4 * 2); return P
    stand_bent = pose(x=X_STOP, **CARRY)
    if t < 6.5:  # lowering the rock behind
        return mix(stand_bent, pose(x=X_STOP, torso=-22, fua=-70, ffa=-60, bua=-80, bfa=-70), (t - 5.4) / 1.1)
    if t < 7.4:  # straightening up
        return mix(pose(x=X_STOP, torso=-22, fua=-70, ffa=-60, bua=-80, bfa=-70), pose(x=X_STOP), (t - 6.5) / 0.9)
    if t < 9.6:  # a long stretch of relief
        up = ease((t - 7.5) / 0.6) * (1 - ease((t - 8.8) / 0.7))
        return mix(pose(x=X_STOP), pose(x=X_STOP, torso=4, fua=122, ffa=150, bua=-122, bfa=-150, lift=0), up)
    if t < 13.8:  # walking light to the top
        u = (t - 9.6) / 4.2; x = lerp(X_STOP, X_TOP, ease(u) * 0.5 + u * 0.5)
        return walk(x, (t - 9.6) * 6.2, amp=27, torso=-5)
    up = ease((t - 14.0) / 0.5); bob = max(0, math.sin((t - 14.4) * 5)) * 16 * up * (1 - ease((t - 15.6) / 0.6))
    return mix(pose(x=X_TOP), pose(x=X_TOP, fua=122, ffa=150, bua=-122, bfa=-150, lift=bob), up)


def rock_state(t, J):
    back = (J["sh"][0] - 74, J["sh"][1] - 66)
    gx = X_STOP - 150; rest = (gx, ground(gx) - ROCK_R * 0.86)
    if t < 5.4: return back[0], back[1] + 2 * math.sin(t * 6.8), 0.0
    if t < 6.5:
        u = ease((t - 5.4) / 1.1)
        return lerp(back[0], rest[0], u), lerp(back[1], rest[1], u) - 40 * math.sin(math.pi * u), -0.5 * u
    if t < 7.0: return rest[0], rest[1], -0.5
    d = 0.5 * 300 * (t - 7.0) ** 2; x = rest[0] - d
    return x, ground(x) - ROCK_R * 0.86, -0.5 - d / ROCK_R


def render(cr, t, bg, typers, lab, brand):
    cr.set_source_surface(bg, 0, 0); cr.paint()
    boil = int(t * 6)
    if t > 9.4:
        u = ease((t - 9.4) / 4.2); sun(cr, 985, lerp(1090, 745, u), 56, t, boil)
    birds(cr, t - 11.0, ease((t - 11.0) / 0.6))
    P = figure_pose(t); J = joints(P)
    heavy = 1 - ease((t - 6.6) / 1.0)
    scribble_cloud(cr, J["head"][0] - 30, J["head"][1] - 195 - 40 * (1 - heavy), heavy, boil)
    rain(cr, J["head"][0] - 30, J["head"][1] - 195, t, heavy * (1 if t < 6.2 else 0.5))
    rx, ry, rrot = rock_state(t, J)
    if t < 5.4:
        draw_figure(cr, J); draw_rock(cr, rx, ry, rrot, lab); sweat(cr, J["head"][0] + 10, J["head"][1], t)
    else:
        if rx > -200: draw_rock(cr, rx, ry, rrot, lab)
        draw_figure(cr, J)
    for k, ((t0, t1, _), ty) in enumerate(zip(TEXTS, typers)):
        if t0 <= t < t1 + 0.3:
            # the first frame is the cover: the first line is already written at t=0
            n = int((t - t0) / 0.06) + (len(ty.lines[0]) if k == 0 else 0); a = 1 - ease((t - t1) / 0.3)
            cr.set_source_surface(ty.surface(n), 0, ty.top); cr.paint_with_alpha(a)
    cr.set_source_surface(brand, (W - brand.get_width()) / 2, 1490); cr.paint_with_alpha(0.9)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "story.mp4"
    paper = make_paper(); bg, _b1 = to_surface(paper)
    draw_static(cairo.Context(bg))
    typers = [Typer(l) for _, _, l in TEXTS]
    lab, _b2 = label_surface(ROCK_LABEL, 46); brand, _b3 = label_surface(BRAND, 54)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)
    os.makedirs("/tmp/story", exist_ok=True)
    stills = os.environ.get("STILLS")
    if stills:
        for v in stills.split(","):
            render(cr, float(v), bg, typers, lab, brand); surf.flush(); surf.write_to_png(f"/tmp/story/still_{v}.png"); print("still", v)
        return
    music("/tmp/story/music.wav", DUR)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", "/tmp/story/music.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-af", "highpass=f=30:poles=2,bass=g=-3:f=90", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    nf = int(DUR * FPS)
    for i in range(nf):
        render(cr, i / FPS, bg, typers, lab, brand); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); print("done", out, DUR)


if __name__ == "__main__":
    main()

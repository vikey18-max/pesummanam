"""'N signs' minimal-figure reel (Tamil), drawn fully in code. Original content.
Style: dark warm vignette, glowing gold stick figure with reflection on a glossy floor,
one Tamil sentence per scene (v2: green theme, sprout character; v1 gold stick figure in make_signs_v1_gold.py), progress dots, soft piano bed.
Usage: python3 make_signs.py spec.json out.mp4      (STILLS=1.5,6,10 -> PNG previews in /tmp/signs)
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FLOOR = 1330
GOLD = (164, 232, 120)      # accent (lime) - name kept for compatibility
GOLD_D = (96, 176, 96)
CREAM = (247, 244, 232)
CREAM_D = (188, 204, 186)
OUTL = (28, 70, 54)
LEAF = (120, 222, 110)
LEAF_D = (62, 160, 84)
GLOWC = (150, 240, 170)
PROP = (86, 122, 110)
PROP_D = (48, 78, 68)
HERE = os.path.dirname(os.path.abspath(__file__))
PF = (HERE + "/") if os.path.isdir(os.path.join(HERE, "fonts")) else "/mnt/project-files/news-cards/"
FONT_B = PF + "fonts/NotoSansTamil-Bold.ttf"
FONT_X = PF + "fonts/NotoSansTamil-ExtraBold.ttf"

# supersampled layer for figure + props
LY0, LY1, SS = 520, 1345, 2


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def lerp(a, b, t): return a + (b - a) * t


# ---------------- background ----------------
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, 980
    r = np.sqrt(((x - cx) / 1.0) ** 2 + ((y - cy) / 1.15) ** 2)
    k = np.clip(r / 1050, 0, 1)
    c0 = np.array([34, 104, 78], np.float32); c1 = np.array([4, 18, 14], np.float32)
    img = c0 * (1 - k[..., None] ** 0.9) + c1 * (k[..., None] ** 0.9)
    ripple = 1 + 0.035 * np.cos(r / 46.0) * np.exp(-r / 700)
    img *= ripple[..., None]
    # floor slightly darker + a faint horizon line
    fl = y > FLOOR
    img[fl] *= 0.82
    band = np.exp(-((y - FLOOR) ** 2) / 6.0) * np.exp(-((x - cx) ** 2) / (2 * 330 ** 2))
    img += band[..., None] * np.array([50, 80, 60], np.float32)
    # top/bottom darkening for text and UI
    img *= (1 - 0.35 * np.clip((300 - y) / 300, 0, 1))[..., None]
    img *= (1 - 0.55 * np.clip((y - 1600) / 320, 0, 1))[..., None]
    noise = np.random.default_rng(3).normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(img + noise, 0, 255).astype(np.uint8))


def glow_sprite(rad, col, alpha):
    s = rad * 2
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((x - rad) ** 2 + (y - rad) ** 2) / rad
    a = np.clip(1 - d, 0, 1) ** 2 * alpha
    arr = np.zeros((s, s, 4), np.uint8); arr[..., :3] = col; arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr)


def sphere_sprite(rad):
    s = rad * 2 + 2
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    dx, dy = (x - rad) / rad, (y - rad) / rad
    d = np.sqrt(dx * dx + dy * dy)
    inside = np.clip((1 - d) * rad, 0, 1)
    l = np.clip(1 - np.sqrt((dx + 0.38) ** 2 + (dy + 0.42) ** 2) / 1.7, 0, 1)
    base = np.array(CREAM_D, np.float32) + (np.array([255, 253, 244], np.float32) - CREAM_D) * (l[..., None] ** 0.8)
    arr = np.zeros((s, s, 4), np.uint8); arr[..., :3] = np.clip(base, 0, 255); arr[..., 3] = (inside * 255).astype(np.uint8)
    return Image.fromarray(arr)


HEAD_R = 66
_SPH = {}
CUR_T = 0.0


def sphere(rad):
    if rad not in _SPH: _SPH[rad] = sphere_sprite(rad)
    return _SPH[rad]


def draw_head(d, layer, cx, cy, R, t=0.0, alpha=255, face=1):
    """Sprout character head. cx, cy, R in layer pixels. face=1 looks right, -1 left."""
    # sprout: stem + two leaves, gently swaying
    sw = math.sin(t * 2.4) * 0.12
    bx, by = cx - R * 0.05, cy - R * 0.93
    tx, ty = bx + R * (0.10 + sw), by - R * 0.55
    d.line([(bx, by + R * 0.1), (bx + R * 0.02, by - R * 0.25), (tx, ty)], fill=LEAF_D + (alpha,), width=max(2, int(R * 0.11)), joint="curve")
    for sgn, ln, ang in ((1, 0.62, -0.55 + sw), (-1, 0.46, -2.45 + sw)):
        ax, ay = math.cos(ang), math.sin(ang); px, py = -ay, ax
        L = R * ln; wv = L * 0.30
        pts = [(tx, ty), (tx + ax * L * 0.45 + px * wv, ty + ay * L * 0.45 + py * wv), (tx + ax * L, ty + ay * L),
               (tx + ax * L * 0.45 - px * wv, ty + ay * L * 0.45 - py * wv)]
        d.polygon(pts, fill=(LEAF if sgn == 1 else LEAF_D) + (alpha,))
        d.line([(tx, ty), (tx + ax * L * 0.8, ty + ay * L * 0.8)], fill=(40, 120, 60, alpha), width=max(1, int(R * 0.03)))
    r2 = int(R * 1.05)
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=OUTL + (alpha,))
    sp = sphere(int(R)); sp = sp if alpha == 255 else fade(sp, alpha)
    layer.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))
    # face
    blink = 0.12 if (t % 3.1) > 2.95 else 1.0
    ex, ey, eh = R * 0.14, R * 0.085, R * 0.13 * blink
    for off in (0.10, 0.52):
        x = cx + face * R * off; y = cy - R * 0.02
        d.ellipse([x - ey, y - eh, x + ey, y + eh], fill=(34, 52, 44, alpha))
        if blink == 1.0:
            d.ellipse([x - ey * 0.1, y - eh * 0.75, x + ey * 0.55, y - eh * 0.2], fill=(255, 255, 255, alpha))
    mx = cx + face * R * 0.31
    d.arc([mx - R * 0.16, cy + R * 0.10, mx + R * 0.16, cy + R * 0.36], 20, 160, fill=(34, 52, 44, alpha), width=max(2, int(R * 0.055)))
    for off in (-0.14, 0.76):
        x = cx + face * R * off; y = cy + R * 0.26
        d.ellipse([x - R * 0.11, y - R * 0.07, x + R * 0.11, y + R * 0.07], fill=(255, 170, 150, int(alpha * 0.45)))


# ---------------- figure ----------------
L_T, L_UA, L_FA, L_TH, L_SH = 132, 62, 58, 72, 74
SEAT = 128


def vec(p, ang, L):  # ang: degrees from straight down, + = towards right
    a = math.radians(ang); return (p[0] + L * math.sin(a), p[1] + L * math.cos(a))


def joints(P):
    hip = (P["x"], 0.0)
    neck = vec(hip, 180 + P.get("torso", 0), L_T)
    sh = vec(hip, 180 + P.get("torso", 0), L_T - 30)
    head = vec(hip, 180 + P.get("torso", 0) + P.get("headtilt", 0) * 0.3, L_T + HEAD_R - 22)
    J = {"hip": hip, "neck": neck, "sh": sh, "head": head}
    for side in ("f", "b"):
        e = vec(sh, P[side + "ua"], L_UA); J[side + "el"] = e; J[side + "ha"] = vec(e, P[side + "fa"], L_FA)
        k = vec(hip, P[side + "th"], L_TH); J[side + "kn"] = k; J[side + "ft"] = vec(k, P[side + "sh"], L_SH)
    return J


def place(P, floor_at):
    J = joints(P)
    if "y" in P:
        dy = P["y"]
    else:  # ground the lowest foot
        dy = min(floor_at(J[s + "ft"][0]) - 12 - J[s + "ft"][1] for s in ("f", "b"))
        dy -= P.get("lift", 0)
    return {k: (v[0], v[1] + dy) for k, v in J.items()}


def draw_figure(d, layer, J, alpha=255, face=1):
    def S(p): return (p[0] * SS, (p[1] - LY0) * SS)

    def seg(q, col, w):
        d.line(q, fill=col + (alpha,), width=int(w), joint="curve")
        for p in q:
            r = w / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col + (alpha,))

    def limb(pts, col, w, shoe=False, hand=False):
        q = [S(p) for p in pts]
        seg(q, OUTL, (w + 7) * SS); seg(q, col, w * SS)
        e = q[-1]
        if shoe:
            a, b = 24 * SS, 13 * SS; ox = face * 8 * SS
            d.ellipse([e[0] + ox - a - 3 * SS, e[1] - b - 3 * SS + 4 * SS, e[0] + ox + a + 3 * SS, e[1] + b + 3 * SS + 4 * SS], fill=OUTL + (alpha,))
            d.ellipse([e[0] + ox - a, e[1] - b + 4 * SS, e[0] + ox + a, e[1] + b + 4 * SS], fill=(LEAF if col == CREAM else LEAF_D) + (alpha,))
        if hand:
            r = 17 * SS
            d.ellipse([e[0] - r - 3 * SS, e[1] - r - 3 * SS, e[0] + r + 3 * SS, e[1] + r + 3 * SS], fill=OUTL + (alpha,))
            d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=col + (alpha,))

    limb([J["sh"], J["bel"], J["bha"]], CREAM_D, 24, hand=True)
    limb([J["hip"], J["bkn"], J["bft"]], CREAM_D, 28, shoe=True)
    # body: soft rounded capsule
    a, b = S(J["hip"]), S((J["neck"][0], J["neck"][1] + 26))
    w = 104 * SS
    seg([a, b], OUTL, w + 7 * SS); seg([a, b], CREAM_D, w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(ang), math.cos(ang)
    off = -w * 0.07
    seg([(a[0] + nx * off, a[1] + ny * off), (b[0] + nx * off, b[1] + ny * off)], CREAM, w * 0.84)
    # small leaf badge on the chest
    cxm, cym = (a[0] + b[0]) / 2 + face * 14 * SS, (a[1] + b[1]) / 2
    d.ellipse([cxm - 9 * SS, cym - 13 * SS, cxm + 9 * SS, cym + 13 * SS], fill=LEAF + (alpha,))
    limb([J["hip"], J["fkn"], J["fft"]], CREAM, 28, shoe=True)
    limb([J["sh"], J["fel"], J["fha"]], CREAM, 24, hand=True)
    h = S(J["head"])
    draw_head(d, layer, h[0], h[1], HEAD_R * SS, CUR_T, alpha, face)


def fade(im, alpha):
    im = im.copy(); a = im.getchannel("A").point(lambda v: v * alpha // 255); im.putalpha(a); return im


BASE = dict(x=540, torso=0, fua=8, ffa=4, bua=-8, bfa=-4, fth=5, fsh=3, bth=-5, bsh=-3)


def pose(**kw):
    P = dict(BASE); P.update(kw); return P


def mix(A, B, t):
    t = ease(t); out = dict(A)
    for k in B:
        out[k] = lerp(A.get(k, B[k]), B[k], t)
    return out


def walk(x, ph, amp=26):
    s = math.sin(ph)
    return pose(x=x, torso=3, fth=amp * s, fsh=amp * s - 16 * max(0, -math.sin(ph + 0.9)) - 4,
                bth=-amp * s, bsh=-amp * s - 16 * max(0, math.sin(ph + 0.9)) - 4,
                fua=-22 * s, ffa=-22 * s + 16, bua=22 * s, bfa=22 * s + 16)


# ---------------- props ----------------
def S2(x, y): return (x * SS, (y - LY0) * SS)


def bubble(d, x, y, s, a):
    a = int(a)
    if a <= 0: return
    rx, ry = 62 * s, 42 * s
    d.ellipse([*S2(x - rx, y - ry), *S2(x + rx, y + ry)], fill=PROP + (a,))
    d.polygon([S2(x - 20 * s, y + ry - 8 * s), S2(x - 40 * s, y + ry + 26 * s), S2(x + 4 * s, y + ry - 4 * s)], fill=PROP + (a,))
    for k in (-1, 0, 1):
        cx = x + k * 24 * s; r = 7 * s
        d.ellipse([*S2(cx - r, y - r), *S2(cx + r, y + r)], fill=PROP_D + (a,))


def box(d, x, y, s, a, col=PROP):
    a = int(a)
    if a <= 0: return
    d.rounded_rectangle([*S2(x - 46 * s, y - 92 * s), *S2(x + 46 * s, y)], radius=int(10 * SS * s), fill=col + (a,))
    d.line([S2(x - 30 * s, y - 62 * s), S2(x + 30 * s, y - 62 * s)], fill=PROP_D + (a,), width=int(6 * SS))
    d.line([S2(x - 30 * s, y - 42 * s), S2(x + 14 * s, y - 42 * s)], fill=PROP_D + (a,), width=int(6 * SS))


def star(d, x, y, r, a, rot=0):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        ang = rot + k * math.pi / 5 - math.pi / 2
        pts.append(S2(x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=(255, 214, 90, int(a)))


# ---------------- scenes ----------------
# each returns (pose, props_fn(draw, layer, glows), floor_at)
def flat(_x): return FLOOR


def sc_hook(t, T):
    # arms go up early so a short hook (about 1.6 s) still shows the full move
    t0, dd = min(1.2, T * 0.2), min(0.8, T * 0.35)
    P = mix(pose(x=540, fua=6, bua=-6), pose(x=540, fua=-128, ffa=-140, bua=128, bfa=140, headtilt=-10), (t - t0) / dd)
    def props(d, layer, G):
        G.append((540, FLOOR - 210, 340, 0.30 + 0.05 * math.sin(t * 2)))
    return P, props, flat


def sc_opinions(t, T):
    x = lerp(400, 640, t / T)
    P = walk(x, t * 5.2)
    def props(d, layer, G):
        for k, (sx, sy, t0) in enumerate([(980, 760, 0.1), (110, 860, 0.9), (1000, 960, 1.7), (120, 720, 2.4)]):
            u = (t - t0) / 1.6
            if 0 <= u <= 1:
                hx, hy = x, FLOOR - 330
                bx, by = lerp(sx, hx + (130 if sx > 540 else -130), ease(u)), lerp(sy, hy - 60, ease(u))
                a = 210 * min(1, u * 4) * (1 - ease((u - 0.55) / 0.45))
                bubble(d, bx, by, 1.0 - 0.5 * max(0, u - 0.55), a)
        G.append((x, FLOOR - 240, 260, 0.18))
    return P, props, flat


def sc_alone(t, T):
    bob = math.sin(t * 2.2) * 2
    P = pose(x=470, y=FLOOR - SEAT + bob, torso=4, fth=84, fsh=2, bth=78, bsh=-4,
             fua=46, ffa=112, bua=36, bfa=104, headtilt=10)
    def props(d, layer, G):
        # stool
        c = PROP + (255,)
        d.rounded_rectangle([*S2(390, FLOOR - SEAT + 46), *S2(550, FLOOR - SEAT + 64)], radius=6 * SS, fill=c)
        for lx in (408, 532):
            d.line([S2(lx, FLOOR - SEAT + 62), S2(lx + (10 if lx > 470 else -10), FLOOR)], fill=c, width=9 * SS)
        # glowing book in hands
        J = place(P, flat); hx, hy = J["fha"]
        open_ = ease(t / 1.0)
        d.polygon([S2(hx - 4, hy - 34), S2(hx + 58 * open_ + 6, hy - 50), S2(hx + 58 * open_ + 6, hy + 6), S2(hx - 4, hy + 18)], fill=(255, 240, 170, 255))
        d.line([S2(hx - 4, hy - 34), S2(hx - 4, hy + 18)], fill=(210, 170, 70, 255), width=5 * SS)
        G.append((hx + 20, hy + 10, 170, 0.45 + 0.08 * math.sin(t * 3)))
        # tiny floating dust in the light
        for k in range(7):
            px = hx + 20 + 70 * math.sin(k * 2.1 + t * 0.6); py = hy - 40 - ((t * 22 + k * 37) % 160)
            r = 3; d.ellipse([*S2(px - r, py - r), *S2(px + r, py + r)], fill=(200, 255, 200, 150))
    return P, props, flat


def sc_no(t, T):
    up = ease((t - 1.1) / 0.45)
    P = mix(pose(x=380, torso=0), pose(x=380, torso=-4, fua=92, ffa=100, bua=-8, bfa=-4, fth=10, fsh=6, bth=-10, bsh=-6), up)
    def props(d, layer, G):
        for k in range(3):
            t0 = k * 0.35
            u = (t - t0)
            xin = lerp(1180, 600 + k * 105, ease(u / 1.3))
            back = ease((t - 1.7 - k * 0.12) / 1.1)
            x = lerp(xin, 1250, back)
            box(d, x, FLOOR, 1.0 - 0.15 * k, 230 * (1 - back * 0.6))
        if up > 0:
            J = place(P, flat); G.append((J["fha"][0] + 20, J["fha"][1], 120, 0.4 * up))
    return P, props, flat


def sc_wins(t, T):
    cyc = (t - 1.4) % 1.1 if t > 1.4 else -1
    jump = math.sin(math.pi * cyc / 0.75) if 0 <= cyc <= 0.75 else 0
    crouch = math.sin(math.pi * (cyc - 0.75) / 0.35) if cyc > 0.75 else 0
    arms = ease((t - 1.2) / 0.3)
    P = pose(x=470, lift=jump * 120 - crouch * 18, fua=lerp(6, -122, arms), ffa=lerp(2, -150, arms),
             bua=lerp(-6, 122, arms), bfa=lerp(-2, 150, arms), fth=-8 * crouch + 8 * jump, fsh=10 * crouch + 2,
             bth=-8 * crouch - 8 * jump, bsh=10 * crouch - 4)
    def props(d, layer, G):
        # a small star rises from the floor in front of the figure
        r = ease(t / 1.2)
        sx, sy = 700, lerp(FLOOR - 10, FLOOR - 300, r)
        star(d, sx, sy, 34 * (0.4 + 0.6 * r), 255, t * 1.5)
        G.append((sx, sy, 160, 0.55))
        if t > 1.4:
            for k in range(14):
                u = ((t - 1.4) * 0.9 + k / 14) % 1
                ang = k * 2.4; rr = 40 + 220 * u
                star(d, sx + rr * math.cos(ang), sy + rr * math.sin(ang) * 0.8, 10 * (1 - u), 255 * (1 - u), ang)
    return P, props, flat


STEP_W, STEP_H, ST_X = 150, 62, 470


def stairs_floor(x):
    k = int((x - ST_X) // STEP_W) + 1 if x >= ST_X else 0
    return FLOOR - STEP_H * max(0, min(3, k))


def sc_lesson(t, T):
    x = lerp(230, 900, ease(t / (T - 0.3)) * 0.85 + 0.15 * t / T)
    P = walk(x, t * 6.0, amp=28)
    P["torso"] = 9 if ST_X - 40 < x < ST_X + 3 * STEP_W else 4
    def props(d, layer, G):
        for k in range(3):
            x0 = ST_X + k * STEP_W; top = FLOOR - STEP_H * (k + 1)
            d.rectangle([*S2(x0, top), *S2(ST_X + 3 * STEP_W + 140, FLOOR)], fill=(70 + k * 8, 104 + k * 10, 92 + k * 9, 255))
            d.line([S2(x0, top), S2(ST_X + 3 * STEP_W + 140, top)], fill=(150, 200, 170, 255), width=3 * SS)
        # a cracked block left behind on the floor (the "failure")
        d.rounded_rectangle([*S2(250, FLOOR - 44), *S2(330, FLOOR)], radius=6 * SS, fill=PROP + (255,))
        d.line([S2(282, FLOOR - 44), S2(296, FLOOR - 22), S2(286, FLOOR)], fill=PROP_D + (255,), width=4 * SS)
        G.append((ST_X + 3 * STEP_W + 70, FLOOR - 3 * STEP_H - 60, 150, 0.4))
    return P, props, stairs_floor


def sc_outro(t, T):
    wave_ = math.sin(t * 7) * 18
    P = pose(x=540, fua=-100, ffa=-155 + wave_ * 1.6, bua=-6, bfa=-2)
    def props(d, layer, G):
        G.append((540, FLOOR - 210, 320, 0.32))
    return P, props, flat


SCENES = {"hook": sc_hook, "opinions": sc_opinions, "alone": sc_alone, "no": sc_no,
          "wins": sc_wins, "lesson": sc_lesson, "outro": sc_outro}


# ---------------- scenes: overthinking reel ----------------
def signpost(d, x, a, flip=1, lit=0.0):
    c = PROP + (int(a),)
    d.line([S2(x, FLOOR), S2(x, FLOOR - 250)], fill=c, width=10 * SS)
    col = tuple(int(lerp(PROP[i], GOLD[i], lit)) for i in range(3)) + (int(a),)
    y0, y1 = FLOOR - 300, FLOOR - 220
    pts = [S2(x - 70 * flip, y0), S2(x + 60 * flip, y0), S2(x + 105 * flip, (y0 + y1) / 2), S2(x + 60 * flip, y1), S2(x - 70 * flip, y1)]
    d.polygon(pts, fill=col)


def cloud(d, x, y, s, a, col=PROP_D):
    for dx, dy, r in ((-58, 8, 34), (-20, -14, 44), (28, -8, 40), (64, 10, 30), (0, 14, 40)):
        d.ellipse([*S2(x + (dx - r) * s, y + (dy - r) * s), *S2(x + (dx + r) * s, y + (dy + r) * s)], fill=col + (int(a),))


def sc_replay(t, T):
    P = pose(x=540, fua=30, ffa=150, bua=-10, bfa=-6, headtilt=14 * math.sin(t * 1.6))
    def props(d, layer, G):
        for k in range(3):
            ang = t * 2.0 + k * 2 * math.pi / 3
            bx, by = 540 + 250 * math.cos(ang), 850 + 55 * math.sin(ang)
            bubble(d, bx, by, 0.62, 215 * ease(t / 0.6))
        G.append((540, FLOOR - 260, 250, 0.20))
    return P, props, flat


def sc_decide(t, T):
    s = math.sin(t * 2.3)
    P = pose(x=540 + 26 * s, torso=4 * s, headtilt=30 * s, fua=20 + 60 * max(0, s), ffa=60 + 60 * max(0, s),
             bua=-20 - 60 * max(0, -s), bfa=-60 - 60 * max(0, -s))
    def props(d, layer, G):
        a = 235 * ease(t / 0.5)
        signpost(d, 870, a, 1, max(0, s)); signpost(d, 210, a, -1, max(0, -s))
        if s > 0: G.append((900, FLOOR - 260, 170, 0.40 * s))
        else: G.append((180, FLOOR - 260, 170, 0.40 * -s))
    return P, props, flat


def sc_night(t, T):
    bob = math.sin(t * 2.0) * 2
    P = pose(x=470, y=FLOOR - SEAT + bob, torso=6, fth=84, fsh=2, bth=78, bsh=-4,
             fua=34, ffa=70, bua=26, bfa=62, headtilt=-18)
    def props(d, layer, G):
        c = PROP + (255,)
        d.rounded_rectangle([*S2(390, FLOOR - SEAT + 46), *S2(550, FLOOR - SEAT + 64)], radius=6 * SS, fill=c)
        for lx in (408, 532):
            d.line([S2(lx, FLOOR - SEAT + 62), S2(lx + (10 if lx > 470 else -10), FLOOR)], fill=c, width=9 * SS)
        mx, my, R = 860, 840, 58; pts = []
        for k in range(41):
            a = -math.pi / 2 + math.pi * k / 40; pts.append(S2(mx + R * math.cos(a), my + R * math.sin(a)))
        for k in range(41):
            a = math.pi / 2 - math.pi * k / 40; pts.append(S2(mx + R * 0.45 * math.cos(a), my + R * math.sin(a)))
        d.polygon(pts, fill=(255, 240, 170, 255))
        G.append((mx, my, 170, 0.35))
        for k, (sx, sy) in enumerate([(150, 800), (300, 880), (720, 790), (980, 960), (120, 1010)]):
            star(d, sx, sy, 9 + 3 * math.sin(t * 3 + k * 1.7), 200, 0)
        for k in range(3):
            u = ((t * 0.55 + k / 3) % 1)
            bubble(d, 600 + k * 70, 900 - 70 * u - k * 14, 0.42 + 0.25 * u, 215 * math.sin(math.pi * u))
    return P, props, flat


def sc_cloud(t, T):
    x = lerp(400, 650, t / T)
    P = walk(x, t * 4.2, amp=20); P["torso"] = 9; P["headtilt"] = 16
    def props(d, layer, G):
        cx, cy = x + 14 + 6 * math.sin(t * 1.3), 800
        cloud(d, cx, cy, 1.25, 235 * ease(t / 0.6))
        for k in range(6):
            u = (t * 1.3 + k * 0.37) % 1
            px = cx - 70 + k * 28; py = cy + 50 + 90 * u
            d.line([S2(px, py), S2(px - 4, py + 18)], fill=(150, 200, 220, int(200 * (1 - u))), width=3 * SS)
    return P, props, flat


def sc_others(t, T):
    s = math.sin(t * 2.0)
    P = pose(x=540, torso=0, headtilt=26 * s, fua=38, ffa=128, bua=30, bfa=118)
    def props(d, layer, G):
        a = int(230 * ease(t / 0.5))
        for sx, sgn in ((150, -1), (930, 1)):
            hy = FLOOR - 250
            d.rounded_rectangle([*S2(sx - 46, hy + 40), *S2(sx + 46, FLOOR)], radius=40 * SS, fill=PROP_D + (a,))
            d.ellipse([*S2(sx - 50, hy - 50), *S2(sx + 50, hy + 50)], fill=PROP + (a,))
            on = max(0, s * sgn)
            bubble(d, sx - sgn * 30, hy - 110, 0.7 + 0.25 * on, a * (0.35 + 0.65 * on))
        G.append((540, FLOOR - 250, 240, 0.20))
    return P, props, flat


def sc_tip(t, T):
    br = math.sin(t * 1.7)
    op = ease(t / 1.2)
    P = pose(x=540, lift=4 + 4 * br, fua=lerp(8, -62, op), ffa=lerp(4, -70, op), bua=lerp(-8, 62, op), bfa=lerp(-4, 70, op), headtilt=-8)
    def props(d, layer, G):
        G.append((540, FLOOR - 230, 300 + 70 * br, 0.34))
        for k in range(8):
            u = (t * 0.35 + k / 8) % 1; ang = k * 0.9
            px, py = 540 + (150 + 60 * math.sin(ang)) * math.cos(ang * 2.3), FLOOR - 60 - 420 * u
            r = 4; d.ellipse([*S2(px - r, py - r), *S2(px + r, py + r)], fill=(200, 255, 200, int(170 * math.sin(math.pi * u))))
    return P, props, flat


SCENES.update({"replay": sc_replay, "decide": sc_decide, "night": sc_night, "cloud": sc_cloud, "others": sc_others, "tip": sc_tip})
NOSIGN = ("hook", "outro", "tip")


# ---------------- scenes: batch 2 (self-development, psychology facts, emotional) ----------------
SUNC = (255, 214, 90)


def heart(d, x, y, r, a, col=(255, 140, 150)):
    pts = []
    for k in range(40):
        u = 2 * math.pi * k / 40
        hx = 16 * math.sin(u) ** 3
        hy = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
        pts.append(S2(x + hx * r / 16, y + hy * r / 16))
    d.polygon(pts, fill=col + (int(a),))


def silhouette(d, sx, a):
    hy = FLOOR - 250
    d.rounded_rectangle([*S2(sx - 46, hy + 40), *S2(sx + 46, FLOOR)], radius=40 * SS, fill=PROP_D + (int(a),))
    d.ellipse([*S2(sx - 50, hy - 50), *S2(sx + 50, hy + 50)], fill=PROP + (int(a),))


# --- self development ---
def sc_sunrise(t, T):
    up = (t - 1.3) / 0.9
    P = mix(pose(x=400), pose(x=400, fua=-150, ffa=-165, bua=150, bfa=165, headtilt=-10, lift=6), up)
    def props(d, layer, G):
        r = ease(t / 2.4); sx, sy = 790, lerp(FLOOR - 40, FLOOR - 330, r)
        for k in range(12):
            a = k * math.pi / 6 + t * 0.4
            d.line([S2(sx + 92 * math.cos(a), sy + 92 * math.sin(a)), S2(sx + (120 + 10 * math.sin(t * 3 + k)) * math.cos(a), sy + (120 + 10 * math.sin(t * 3 + k)) * math.sin(a))],
                   fill=SUNC + (int(200 * r),), width=6 * SS)
        d.ellipse([*S2(sx - 72, sy - 72), *S2(sx + 72, sy + 72)], fill=SUNC + (255,))
        G.append((sx, sy, 330, 0.25 + 0.3 * r))
    return P, props, flat


def sc_books(t, T):
    P = pose(x=370, fua=52, ffa=96, bua=-8, bfa=-4, headtilt=8 + 6 * math.sin(t * 2))
    cols = [LEAF_D, (226, 196, 110), PROP, LEAF, (236, 226, 200)]
    def props(d, layer, G):
        for k in range(5):
            u = ease((t - 0.25 - k * 0.6) / 0.45)
            if u <= 0: continue
            w = 190 - (k % 2) * 30; y = lerp(760, FLOOR - k * 40, u); x = 720 + (10 if k % 2 else -8)
            d.rounded_rectangle([*S2(x - w / 2, y - 38), *S2(x + w / 2, y)], radius=7 * SS, fill=cols[k] + (255,))
            d.line([S2(x - w / 2 + 16, y - 26), S2(x - w / 2 + 16, y - 12)], fill=OUTL + (255,), width=4 * SS)
        n = min(5, max(0, (t - 0.25) / 0.6))
        G.append((720, FLOOR - 100, 200, 0.12 + 0.06 * n))
    return P, props, flat


def sc_walkpath(t, T):
    P = walk(540, t * 6.2, amp=28)
    def props(d, layer, G):
        for k in range(5):
            x = ((k * 330 - t * 230) % 1650) - 280
            h = 150 + 40 * (k % 2)
            d.line([S2(x, FLOOR), S2(x, FLOOR - h)], fill=PROP_D + (255,), width=14 * SS)
            for dx, dy, r in ((0, -h - 30, 62), (-40, -h + 6, 44), (42, -h + 2, 46)):
                d.ellipse([*S2(x + dx - r, FLOOR + dy - r), *S2(x + dx + r, FLOOR + dy + r)], fill=(LEAF_D if k % 2 else (52, 140, 84)) + (255,))
        G.append((540, FLOOR - 240, 250, 0.2))
    return P, props, flat


def sc_heart(t, T):
    P = pose(x=400, fua=30, ffa=120, bua=-8, bfa=-4, headtilt=-10)
    def props(d, layer, G):
        r = ease(t / 1.6); hx, hy = lerp(480, 700, r), lerp(FLOOR - 250, 900, r)
        heart(d, hx, hy, (24 + 46 * r) * (1 + 0.07 * math.sin(t * 6)), 255)
        G.append((hx, hy, 210, 0.42))
        for k in range(6):
            u = (t * 0.45 + k / 6) % 1
            heart(d, hx + 150 * math.sin(k * 2.2), hy + 110 - 250 * u, 13, 210 * math.sin(math.pi * u) * r)
    return P, props, flat


# --- psychology facts ---
def sc_unfinished(t, T):
    P = pose(x=350, fua=30, ffa=150, bua=-10, bfa=-6, headtilt=12)
    def props(d, layer, G):
        x0, y0, x1, y1 = 620, FLOOR - 470, 920, FLOOR - 110
        d.rounded_rectangle([*S2(x0, y0), *S2(x1, y1)], radius=18 * SS, fill=PROP_D + (255,), outline=PROP + (255,), width=5 * SS)
        for k in range(3):
            by = y0 + 70 + k * 105; bx = x0 + 40
            done = ease((t - 0.5 - k * 0.6) / 0.3) if k < 2 else 0
            pulse = 0.5 + 0.5 * math.sin(t * 5) if k == 2 else 0
            oc = tuple(int(lerp(PROP[i], (255, 190, 90)[i], pulse)) for i in range(3))
            d.rounded_rectangle([*S2(bx, by - 26), *S2(bx + 52, by + 26)], radius=8 * SS, outline=oc + (255,), width=6 * SS)
            d.line([S2(bx + 80, by), S2(x1 - 40 - 30 * (k % 2), by)], fill=(PROP if k < 2 else (200, 210, 190)) + (255,), width=9 * SS)
            if done > 0:
                d.line([S2(bx + 10, by), S2(bx + 22, by + 14), S2(bx + 22 + 24 * done, by + 14 - 30 * done)], fill=GOLD + (255,), width=7 * SS, joint="curve")
            if k == 2: G.append((bx + 26, by, 110, 0.25 + 0.35 * pulse))
    return P, props, flat


def sc_negbias(t, T):
    P = pose(x=320, fua=72, ffa=84, bua=-8, bfa=-4, headtilt=8)
    def props(d, layer, G):
        for k in range(9):
            gx, gy = 640 + (k % 3) * 120, 900 + (k // 3) * 115
            a = 255 * ease((t - 0.06 * k) / 0.4)
            if k == 4:
                r = 30 + 16 * ease((t - 1.2) / 0.8) + 4 * math.sin(t * 5)
                d.ellipse([*S2(gx - r, gy - r), *S2(gx + r, gy + r)], fill=(226, 104, 96, int(a)))
                G.append((gx, gy, 150, 0.4 * ease((t - 1.2) / 0.8)))
            else:
                r = 30 * (1 - 0.35 * ease((t - 1.2) / 0.8))
                c = tuple(int(lerp(LEAF[i], PROP[i], 0.75 * ease((t - 1.2) / 0.8))) for i in range(3))
                d.ellipse([*S2(gx - r, gy - r), *S2(gx + r, gy + r)], fill=c + (int(a),))
    return P, props, flat


def sc_spotlight(t, T):
    off = ease((t - 1.9) / 1.2)
    P = mix(pose(x=540, fua=38, ffa=128, bua=30, bfa=118, headtilt=14, torso=3), pose(x=540, headtilt=0), off)
    def props(d, layer, G):
        silhouette(d, 150, 235); silhouette(d, 930, 235)
        a = int(105 * (1 - off) * ease(t / 0.4))
        if a > 0:
            d.polygon([S2(505, 840), S2(575, 840), S2(730, FLOOR), S2(350, FLOOR)], fill=(255, 250, 200, a))
            d.ellipse([*S2(350, FLOOR - 16), *S2(730, FLOOR + 12)], fill=(255, 250, 200, a))
        G.append((540, FLOOR - 250, 240, 0.15 + 0.2 * off))
    return P, props, flat


def sc_help(t, T):
    g = ease((t - 1.5) / 1.0)
    P = pose(x=lerp(300, 420, ease(t / 1.2)), fua=74, ffa=84, bua=-8, bfa=-4)
    P2 = pose(x=730, bua=-74, bfa=-84, fua=8, ffa=4, lift=10 * max(0, math.sin((t - 2.6) * 7)) if t > 2.6 else 0)
    def props(d, layer, G):
        J2 = place(P2, flat); draw_figure(d, layer, J2, face=-1)
        J1 = place(P, flat)
        sx = lerp(J1["fha"][0] + 14, J2["bha"][0] - 14, g); sy = lerp(J1["fha"][1] - 30, J2["bha"][1] - 30, g) - 40 * math.sin(math.pi * g)
        star(d, sx, sy, 30, 255, t * 1.2)
        G.append((sx, sy, 140, 0.5))
        G.append((J1["head"][0], J1["head"][1], 200, 0.35 * g)); G.append((J2["head"][0], J2["head"][1], 200, 0.35 * g))
        if g >= 1:
            for k in range(4):
                u = ((t - 2.5) * 0.7 + k / 4) % 1
                heart(d, J1["head"][0] + 40 * math.sin(k * 2.0), J1["head"][1] - 110 - 100 * u, 14, 220 * math.sin(math.pi * u))
    return P, props, flat


# --- emotional ---
def sc_lookback(t, T):
    P = pose(x=800, fua=-14, ffa=-40 + 10 * math.sin(t * 3), bua=-8, bfa=-4, headtilt=-8)
    def props(d, layer, G):
        d.line([S2(130, FLOOR), S2(130, FLOOR - 150)], fill=PROP + (255,), width=8 * SS)
        d.polygon([S2(134, FLOOR - 150), S2(210, FLOOR - 125), S2(134, FLOOR - 100)], fill=PROP + (255,))
        n = 14
        for k in range(n):
            if t < 0.15 * k: continue
            x = 190 + k * 40; a = 230 * ease((t - 0.15 * k) / 0.3)
            y = FLOOR - 9 - (5 if k % 2 else 0)
            d.ellipse([*S2(x - 13, y - 6), *S2(x + 13, y + 6)], fill=GOLD + (int(a),))
        G.append((440, FLOOR - 20, 300, 0.22 * ease(t / 2.2)))
        G.append((800, FLOOR - 250, 240, 0.2))
    return P, props, flat


def sc_putdown(t, T):
    g = ease((t - 1.7) / 1.0)
    A = pose(x=400, torso=5, fua=-158, ffa=-172, bua=158, bfa=172, fth=14, fsh=-10, bth=-12, bsh=-18, headtilt=14, lift=-10 + 3 * math.sin(t * 9))
    B = pose(x=400, fua=-120, ffa=-140, bua=120, bfa=140, headtilt=-10, lift=0)
    P = mix(A, B, g)
    def props(d, layer, G):
        JA = place(A, flat)
        bx = lerp(JA["head"][0], 740, g); by = lerp(JA["head"][1] - 70, FLOOR, g) - 90 * math.sin(math.pi * g)
        d.rounded_rectangle([*S2(bx - 95, by - 130), *S2(bx + 95, by)], radius=12 * SS, fill=PROP_D + (255,), outline=PROP + (255,), width=5 * SS)
        d.line([S2(bx - 60, by - 85), S2(bx + 60, by - 85)], fill=PROP + (255,), width=7 * SS)
        d.line([S2(bx - 60, by - 50), S2(bx + 20, by - 50)], fill=PROP + (255,), width=7 * SS)
        G.append((400, FLOOR - 250, 280, 0.12 + 0.3 * g))
    return P, props, flat


def sc_umbrella(t, T):
    op = ease((t - 1.2) / 0.7)
    P = mix(pose(x=520, torso=6, headtilt=18, fua=30, ffa=110, bua=20, bfa=100), pose(x=520, fua=22, ffa=162, bua=-8, bfa=-4, headtilt=-6), op)
    def props(d, layer, G):
        J = place(P, flat); hx, hy = J["fha"]; cx, cy, R = hx + 4, 880, 165 * op
        for k in range(26):
            u = (t * 1.25 + k * 0.137) % 1
            px = 80 + (k * 211) % 940; py = 770 + (FLOOR - 780) * u
            if op > 0.5 and abs(px - cx) < R - 6 and py > cy - 30: continue
            d.line([S2(px, py), S2(px - 5, py + 24)], fill=(150, 205, 225, 190), width=3 * SS)
        if op > 0:
            d.line([S2(hx + 4, hy), S2(cx, cy)], fill=PROP + (255,), width=7 * SS)
            d.pieslice([*S2(cx - R, cy - R * 0.9), *S2(cx + R, cy + R * 0.9)], 180, 360, fill=LEAF + (255,), outline=OUTL + (255,), width=5 * SS)
            G.append((cx, cy + 90, 230, 0.3 * op))
    return P, props, flat


def sc_door(t, T):
    x = lerp(280, 600, ease(t / (T - 0.6)))
    P = walk(x, t * 5.2, amp=22)
    def props(d, layer, G):
        op = ease(t / 1.6)
        dx0, dx1, top = 760, 930, FLOOR - 350
        d.polygon([S2(dx0, FLOOR), S2(dx1, FLOOR), S2(dx1 - 520 * op, FLOOR + 14), S2(dx0 - 560 * op, FLOOR + 14)], fill=(255, 245, 190, int(90 * op)))
        d.rounded_rectangle([*S2(dx0 - 14, top - 14), *S2(dx1 + 14, FLOOR)], radius=16 * SS, fill=PROP + (255,))
        c = tuple(int(lerp(PROP_D[i], (255, 245, 190)[i], op)) for i in range(3))
        d.rounded_rectangle([*S2(dx0, top), *S2(dx1, FLOOR)], radius=8 * SS, fill=c + (255,))
        G.append(((dx0 + dx1) / 2, FLOOR - 190, 360, 0.5 * op))
    return P, props, flat


SCENES.update({"sunrise": sc_sunrise, "books": sc_books, "walkpath": sc_walkpath, "heart": sc_heart,
               "unfinished": sc_unfinished, "negbias": sc_negbias, "spotlight": sc_spotlight, "help": sc_help,
               "lookback": sc_lookback, "putdown": sc_putdown, "umbrella": sc_umbrella, "door": sc_door})


# ---------------- scenes: 2026-12-18 emotional (permission to rest) ----------------
WATER = (140, 205, 228)


def sc_recharge(t, T):
    """Tired mascot straightens up as a big battery beside it fills."""
    g = ease((t - 0.2) / 1.2)
    P = mix(pose(x=330, torso=12, headtilt=22, fua=14, ffa=8, bua=4, bfa=2),
            pose(x=330, torso=0, headtilt=-6, fua=58, ffa=118, bua=-8, bfa=-4), g)
    def props(d, layer, G):
        x0, x1, top = 640, 860, FLOOR - 400
        d.rounded_rectangle([*S2(710, top - 26), *S2(790, top + 6)], radius=8 * SS, fill=PROP + (255,))
        d.rounded_rectangle([*S2(x0, top), *S2(x1, FLOOR)], radius=22 * SS, fill=PROP_D + (255,), outline=PROP + (255,), width=7 * SS)
        for k in range(4):
            u = ease((g * 4 - k) / 1.0)
            if u <= 0: continue
            y1 = FLOOR - 22 - k * 92; y0 = y1 - 76
            c = tuple(int(lerp(PROP[i], GOLD[i], u)) for i in range(3))
            d.rounded_rectangle([*S2(x0 + 24, y0), *S2(x1 - 24, y1)], radius=10 * SS, fill=c + (int(255 * u),))
        G.append((750, FLOOR - 200, 300, 0.12 + 0.36 * g))
        if g >= 1:
            for k in range(6):
                u = ((t - 1.4) * 0.6 + k / 6) % 1; ang = k * 1.05
                star(d, 750 + (170 + 40 * u) * math.cos(ang), FLOOR - 200 + (220 + 40 * u) * math.sin(ang) * 0.9, 12 * math.sin(math.pi * u), 255 * math.sin(math.pi * u), ang)
    return P, props, flat


def sc_cup(t, T):
    """Mascot pours from a jug; the empty cup fills and glows."""
    g = ease((t - 0.25) / 1.15)
    tilt = ease(t / 0.3) * (1 - ease((t - 1.5) / 0.4))
    P = pose(x=340, torso=2, fua=lerp(70, 96, tilt), ffa=lerp(92, 112, tilt), bua=-8, bfa=-4, headtilt=10)
    def props(d, layer, G):
        J = place(P, flat); hx, hy = J["fha"]
        cx, ptop = 610, FLOOR - 110
        d.rounded_rectangle([*S2(cx - 110, ptop), *S2(cx + 110, FLOOR)], radius=10 * SS, fill=PROP_D + (255,))
        d.line([S2(cx - 110, ptop), S2(cx + 110, ptop)], fill=PROP + (255,), width=6 * SS)
        ct, cb, hw = ptop - 120, ptop - 4, 78
        lvl = lerp(cb - 8, ct + 16, g)
        if tilt > 0.5 and g < 1:
            d.line([S2(hx + 74, hy + 18), S2(cx - 10, hy + 60), S2(cx - 6, lvl)], fill=WATER + (235,), width=9 * SS, joint="curve")
        # cup: wider at the rim, with a handle
        bw = hw - 22
        d.arc([*S2(cx + hw - 26, ct + 22), *S2(cx + hw + 44, cb - 30)], -90, 90, fill=CREAM + (255,), width=10 * SS)
        d.polygon([S2(cx - hw, ct), S2(cx + hw, ct), S2(cx + bw, cb), S2(cx - bw, cb)], fill=(50, 84, 72, 255))
        if g > 0:
            f = (cb - lvl) / (cb - ct); wl = bw + (hw - bw) * f
            d.polygon([S2(cx - wl, lvl), S2(cx + wl, lvl), S2(cx + bw, cb), S2(cx - bw, cb)], fill=WATER + (255,))
            d.line([S2(cx - wl + 8, lvl), S2(cx + wl - 8, lvl)], fill=(215, 240, 248, 255), width=5 * SS)
        d.line([S2(cx - hw, ct), S2(cx - bw, cb), S2(cx + bw, cb), S2(cx + hw, ct)], fill=CREAM + (255,), width=8 * SS, joint="curve")
        d.line([S2(cx - hw - 6, ct), S2(cx + hw + 6, ct)], fill=CREAM + (255,), width=8 * SS)
        # jug in the hand, tipping towards the cup
        a = math.radians(-34 * tilt); ca, sa = math.cos(a), math.sin(a)
        def R(px, py): return S2(hx + px * ca + py * sa, hy - px * sa + py * ca)
        d.line([R(2, -52), R(-34, -40), R(-34, 8), R(2, 20)], fill=LEAF_D + (255,), width=10 * SS, joint="curve")
        d.polygon([R(0, -70), R(60, -70), R(92, -84), R(72, -48), R(78, 34), R(-6, 34)], fill=LEAF + (255,), outline=OUTL + (255,))
        d.line([R(6, -44), R(66, -44)], fill=LEAF_D + (255,), width=6 * SS)
        G.append((cx, ct + 50, 230, 0.10 + 0.40 * g))
        if g >= 1:
            for k in range(5):
                u = ((t - 1.4) * 0.55 + k / 5) % 1
                r = 5; px = cx - 60 + k * 30; py = ct - 20 - 110 * u
                d.ellipse([*S2(px - r, py - r), *S2(px + r, py + r)], fill=(200, 255, 220, int(200 * math.sin(math.pi * u))))
    return P, props, flat


def sc_breathe(t, T):
    """Walks, stops, and takes one long breath: arms open, soft rings spread out."""
    stop = ease((t - 0.35) / 0.4)
    br = ease((t - 0.6) / 0.8) * (0.85 + 0.15 * math.sin((t - 1.4) * 2.2) if t > 1.4 else 1)
    A = walk(540, t * 6.0, amp=24)
    B = pose(x=540, torso=-2, headtilt=-14, fua=lerp(10, -78, br), ffa=lerp(6, -96, br), bua=lerp(-10, 78, br), bfa=lerp(-6, 96, br), lift=8 * br)
    P = mix(A, B, stop)
    def props(d, layer, G):
        cx, cy = 540, FLOOR - 250
        for k in range(3):
            u = ((t - 0.7) * 0.55 - k * 0.33)
            if u <= 0: continue
            u = u % 1; r = 110 + 150 * u; a = int(170 * math.sin(math.pi * u))
            d.ellipse([*S2(cx - r * 1.5, cy - r * 0.92), *S2(cx + r * 1.5, cy + r * 0.92)], outline=GLOWC + (a,), width=5 * SS)
        for k in range(7):
            u = (t * 0.22 + k / 7) % 1
            px = 90 + (k * 157) % 900 + 40 * math.sin(t * 1.4 + k); py = 860 + 440 * u; ang = t * 1.6 + k
            ax, ay = 20 * math.cos(ang), 11 * math.sin(ang)
            d.polygon([S2(px - ax, py - ay), S2(px + ay * 0.6, py - ax * 0.4), S2(px + ax, py + ay), S2(px - ay * 0.6, py + ax * 0.4)],
                      fill=(LEAF if k % 2 else LEAF_D) + (int(210 * math.sin(math.pi * u)),))
        G.append((cx, cy, 250 + 60 * br, 0.16 + 0.22 * br))
    return P, props, flat


def sc_sitrest(t, T):
    """Hurrying mascot slows down and sits on the floor against a cushion."""
    g = ease((t - 0.45) / 0.8)
    A = walk(520, t * 9.0, amp=30); A["y"] = FLOOR - 158; A["torso"] = 10
    B = pose(x=520, y=FLOOR - 58 + 2 * math.sin(t * 2.0), torso=-8, headtilt=-6, fth=75, fsh=80, bth=68, bsh=86,
             fua=24, ffa=72, bua=-34, bfa=-6)
    P = mix(A, B, g)
    def props(d, layer, G):
        # cushion behind the back
        a = int(255 * ease(t / 0.4))
        d.rounded_rectangle([*S2(376, FLOOR - 150), *S2(470, FLOOR - 4)], radius=34 * SS, fill=LEAF_D + (a,), outline=OUTL + (a,), width=4 * SS)
        d.line([S2(400, FLOOR - 108), S2(446, FLOOR - 108)], fill=LEAF + (a,), width=6 * SS)
        d.line([S2(400, FLOOR - 58), S2(446, FLOOR - 58)], fill=LEAF + (a,), width=6 * SS)
        # hurry marks while running, fading as it settles
        for k in range(3):
            y = FLOOR - 120 - k * 70; x = 330 - 30 * ((t * 3 + k * 0.4) % 1)
            d.line([S2(x - 90, y), S2(x, y)], fill=CREAM_D + (int(200 * (1 - g)),), width=6 * SS)
        G.append((540, FLOOR - 170, 300, 0.10 + 0.30 * g))
        if g > 0.6:
            for k in range(7):
                u = ((t - 1.0) * 0.4 + k / 7) % 1
                px = 380 + (k * 83) % 400; py = FLOOR - 250 - 200 * u; r = 5
                d.ellipse([*S2(px - r, py - r), *S2(px + r, py + r)], fill=(200, 255, 200, int(190 * math.sin(math.pi * u))))
    return P, props, flat


SCENES.update({"recharge": sc_recharge, "cup": sc_cup, "breathe": sc_breathe, "sitrest": sc_sitrest})


# ---------------- text ----------------
def wrap(d, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur); return lines


def draw_text(img, s, y, size, alpha, font_path=FONT_B, col=(246, 242, 234)):
    if alpha <= 0: return
    lay = Image.new("RGBA", (W, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(font_path, size)
    lines = wrap(d, s, f, W - 150)
    lh = int(size * 1.55); y0 = 10
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y0 + i * lh), ln, font=f, fill=col + (255,))
    sh = lay.copy(); sh = Image.composite(Image.new("RGBA", lay.size, (0, 0, 0, 170)), Image.new("RGBA", lay.size, (0, 0, 0, 0)), lay.getchannel("A")).filter(ImageFilter.GaussianBlur(8))
    out = Image.alpha_composite(sh, lay)
    if alpha < 255: out = fade(out, int(alpha))
    img.alpha_composite(out, (0, int(y)))


def dots(img, n, cur, p):
    d = ImageDraw.Draw(img); gap = 48; x0 = W / 2 - gap * (n - 1) / 2; y = 300
    for i in range(n):
        x = x0 + i * gap
        if i < cur:
            r = 7; d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (255,))
        elif i == cur:
            r = 7; d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (255,))
            rr = 12 + 2 * math.sin(p * 6)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=GOLD + (230,), width=3)
        else:
            r = 5; d.ellipse([x - r, y - r, x + r, y + r], fill=(84, 124, 104, 255))


# ---------------- music ----------------
def music(path, dur):
    SR = 44100; t = np.arange(int(SR * dur)) / SR; out = np.zeros_like(t)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]  # Am F C G
    bar = 3.2
    for k in range(int(dur / bar) + 1):
        ch = prog[k % 4]; s0 = int(k * bar * SR)
        if s0 >= len(t): break
        s1 = min(len(t), s0 + int((bar + 1.5) * SR)); tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.9) * np.exp(-np.maximum(0, tt - bar) * 2.0)
        for m in ch[:3]:
            out[s0:s1] += 0.035 * env * np.sin(2 * np.pi * note(m - 12) * tt)
        for j, m in enumerate([ch[0], ch[2], ch[3], ch[1] + 12, ch[3], ch[2]]):  # piano arpeggio
            a0 = s0 + int(j * bar / 6 * SR)
            if a0 >= len(t): break
            n = min(int(2.2 * SR), len(t) - a0); u = np.arange(n) / SR; f = note(m + 12)
            out[a0:a0 + n] += 0.05 * np.exp(-u * 2.6) * (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(4 * np.pi * f * u) + 0.1 * np.sin(6 * np.pi * f * u))
    for dl, g in [(0.09, 0.35), (0.23, 0.25), (0.41, 0.18), (0.67, 0.12)]:
        dd = int(dl * SR); y = out.copy(); y[dd:] += g * out[:-dd]; out = y
    out *= np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0)); out /= np.max(np.abs(out)) * 1.2
    st = np.stack([out, np.roll(out, int(0.015 * SR))], 1)
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())


# ---------------- render ----------------
def render_frame(bg, logo, spec, sc, t_in, T, idx, n_signs, prev_alpha):
    img = bg.copy().convert("RGBA")
    global CUR_T
    CUR_T = t_in
    fn = SCENES[sc["kind"]]
    P, props, floor_at = fn(t_in, T)
    # the hook is the first scene: its first frame is the reel's cover, so it must be complete at t=0 (no fade-in)
    first = sc["kind"] == "hook"
    fade_in = 1.0 if first else ease(t_in / 0.35); fade_out = 1 - ease((t_in - (T - 0.3)) / 0.3)
    a = fade_in * fade_out
    layer = Image.new("RGBA", (W * SS, (LY1 - LY0) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    G = []
    props(d, layer, G)
    J = place(P, floor_at)
    draw_figure(d, layer, J, face=sc.get("face", 1))
    small = layer.resize((W, LY1 - LY0), Image.LANCZOS)
    # glows (behind everything on this layer)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for gx, gy, gr, ga in G:
        sp = glow_sprite(int(gr), GLOWC, ga)
        gl.alpha_composite(sp, (int(gx - gr), int(gy - gr)))
    fig = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fig.alpha_composite(small, (0, LY0))
    # reflection
    above = fig.crop((0, FLOOR - 420, W, FLOOR)).transpose(Image.FLIP_TOP_BOTTOM)
    grad = Image.linear_gradient("L").resize((W, 420)).point(lambda v: int((255 - v) * 0.30))
    ra = Image.composite(above.getchannel("A"), Image.new("L", above.size, 0), Image.new("L", above.size, 255))
    ra = Image.fromarray((np.asarray(ra, np.float32) * np.asarray(grad, np.float32) / 255).astype(np.uint8))
    above.putalpha(ra); above = above.filter(ImageFilter.GaussianBlur(3))
    fig.alpha_composite(above, (0, FLOOR))
    comp = Image.alpha_composite(gl, fig)
    if a < 1: comp = fade(comp, int(255 * a))
    img.alpha_composite(comp)
    # text
    ta = 255 * ease((t_in - 0.15) / 0.45) * fade_out
    if sc["kind"] == "hook":
        draw_text(img, sc["text"], 360, 64, 255 * fade_out, FONT_X)
    elif sc["kind"] in ("outro", "tip"):
        draw_text(img, sc["text"], 380, 56, ta)
    else:
        dots(img, n_signs, idx, t_in)
        draw_text(img, sc["text"], 430 - 12 * (1 - ease((t_in - 0.15) / 0.45)), 60, ta)
    # brand
    img.alpha_composite(logo, (W - logo.width - 44, 150))
    return img.convert("RGB")


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    bg = make_bg()
    lp = spec.get("logo", PF + "brand/logo.png")
    if not os.path.isabs(lp): lp = os.path.join(HERE, lp)
    logo = Image.open(lp).convert("RGBA"); lw_ = spec.get("logo_w", 150)
    logo = logo.resize((lw_, int(lw_ * logo.height / logo.width)), Image.LANCZOS)
    logo = fade(logo, 215)
    scenes = spec["scenes"]; n_signs = sum(1 for s in scenes if s["kind"] not in NOSIGN)
    timeline, t0, sign_i = [], 0.0, 0
    for s in scenes:
        idx = sign_i if s["kind"] not in NOSIGN else -1
        if idx >= 0: sign_i += 1
        timeline.append((t0, s, idx)); t0 += s["dur"]
    total = t0
    stills = os.environ.get("STILLS")
    def frame_at(tt):
        for st, s, idx in timeline:
            if st <= tt < st + s["dur"]:
                return render_frame(bg, logo, spec, s, tt - st, s["dur"], idx, n_signs, 1)
        st, s, idx = timeline[-1]; return render_frame(bg, logo, spec, s, s["dur"] - 0.01, s["dur"], idx, n_signs, 1)
    if stills:
        os.makedirs("/tmp/signs", exist_ok=True)
        for v in stills.split(","):
            frame_at(float(v)).save(f"/tmp/signs/still_{v}.png"); print("still", v)
        return
    os.makedirs("/tmp/signs", exist_ok=True)
    music("/tmp/signs/music.wav", total)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", "/tmp/signs/music.wav", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    nf = int(total * FPS)
    for i in range(nf):
        p.stdin.write(frame_at(i / FPS).tobytes())
        if i % 60 == 0: print(f"{i}/{nf}", flush=True)
    p.stdin.close(); p.wait(); print("done", out, total)


if __name__ == "__main__":
    main()

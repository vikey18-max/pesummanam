"""On the last day of the year (emotional, 20:00 slot, 31 Dec 2026).
Same start: a person sits on a bench with the year's diary open on the lap; a calendar on a post shows 31 December.
Top: only the losses rise out of the diary (red minus tokens) and crowd over the head; a hand goes to the forehead,
then the diary slips to the ground, the tokens press down and the person sinks forward with closed eyes.
Bottom: the good moments rise out of the diary (stars, hearts, smiles) and form an arch overhead; then the person stands up,
holds the closed diary to the chest and waves the old calendar leaf goodbye: it flies away and a fresh green leaf appears.
Props of its own: the diary and the calendar (both), the minus tokens (top), the arch of good moments,
the flying calendar leaf and the new leaf (bottom).
"""
import math

TITLE = "ஆண்டின் கடைசி நாளில்"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("இழந்ததை ", RED), ("மட்டும் எண்ணுகிறார்", WHITE)], [("வருத்தத்தில் ", RED), ("மூழ்குகிறார்", WHITE)]]
BOT = [[("கிடைத்ததை ", GREEN), ("நினைத்துப் பார்க்கிறார்", WHITE)], [("நன்றியுடன் ", GREEN), ("விடை கொடுக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1098)

SX = 500                            # where the person sits
CX, CY = 870, 392                   # calendar centre
_lab = {}


def label(cr, E, txt, size, col, x, y, a=1.0):
    key = (txt, size, col)
    if key not in _lab: _lab[key] = E.text_surface([(txt, col)], size, shadow=0)[0]
    cr.set_source_surface(_lab[key], x - 540, y - size * 0.98); cr.paint_with_alpha(a)


def mixh(E, A, B, u):
    """E.mix that also blends the hip height between a sitting and a standing pose."""
    A, B = dict(A), dict(B)
    for P in (A, B):
        if "hipy" not in P: P["hipy"] = (E.GYL - E.joints(P)["hip"][1]) / E.KF
    return E.mix(A, B, u)


def leaf(cr, E, x, y, rot, s, a, new=False, dark=False):
    """One calendar leaf: the old one says December 31, the new one says 1."""
    if a <= 0.01 or s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-72, -84, 144, 168); cr.set_source_rgba(*((0.80, 0.84, 0.90) if dark else (1, 0.99, 0.95)), a); cr.fill()
    band = (0.20, 0.66, 0.40) if new else ((0.62, 0.26, 0.28) if dark else (0.86, 0.30, 0.28))
    cr.rectangle(-72, -84, 144, 44); cr.set_source_rgba(*band, a); cr.fill()
    cr.rectangle(-72, -84, 144, 168); cr.set_source_rgba(0.12, 0.12, 0.15, a); cr.set_line_width(5); cr.stroke()
    if new:
        label(cr, E, "ஜனவரி", 26, (255, 255, 255), 0, -62, a); label(cr, E, "1", 96, (30, 150, 86), 0, 24, a)
    else:
        label(cr, E, "டிசம்பர்", 26, (255, 255, 255), 0, -62, a); label(cr, E, "31", 96, (52, 58, 78) if dark else (60, 50, 50), 0, 24, a)
    cr.restore()


def post(cr, dark):
    cr.set_line_cap(1); cr.set_source_rgb(*((0.06, 0.08, 0.11) if dark else (0.45, 0.32, 0.20))); cr.set_line_width(14); cr.move_to(CX, 740); cr.line_to(CX, CY + 70); cr.stroke()
    cr.rectangle(CX - 84, CY - 98, 168, 194); cr.fill()


def book(cr, x, y, opened, dark, rot=0.0):
    """The diary: opened 1 = open on the lap, 0 = closed."""
    cover = (0.36, 0.42, 0.56) if dark else (0.62, 0.24, 0.26); page = (0.82, 0.85, 0.90) if dark else (1, 0.98, 0.92)
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.set_line_join(1)
    if opened > 0.5:
        for sgn in (-1, 1):
            cr.move_to(0, 12); cr.line_to(sgn * 56, -6); cr.line_to(sgn * 56, -46); cr.line_to(0, -28); cr.close_path()
            cr.set_source_rgb(*page); cr.fill_preserve(); cr.set_source_rgb(*cover); cr.set_line_width(6); cr.stroke()
            cr.set_source_rgba(0.35, 0.38, 0.46, 0.8); cr.set_line_width(3)
            for i in range(3): cr.move_to(sgn * 10, -16 + i * 9 - 3); cr.line_to(sgn * 46, -30 + i * 9 - 1); cr.stroke()
    else:
        cr.rectangle(-26, -36, 52, 72); cr.set_source_rgb(*cover); cr.fill_preserve(); cr.set_source_rgb(0.10, 0.10, 0.13); cr.set_line_width(4); cr.stroke()
        cr.set_source_rgb(*page); cr.rectangle(-14, -22, 28, 14); cr.fill()
    cr.restore()


def minus(cr, x, y, s, a=1.0):
    if s <= 0.02: return
    cr.set_source_rgba(0.84, 0.25, 0.24, a); cr.arc(x, y, 25 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(7 * s); cr.set_line_cap(1); cr.move_to(x - 11 * s, y); cr.line_to(x + 11 * s, y); cr.stroke()


def good(cr, E, kind, x, y, s, rot=0.0):
    """A good moment: a star, a heart or a smile."""
    if s <= 0.02: return
    cr.set_source_rgba(1, 1, 1, 0.8); cr.arc(x, y, 36 * s, 0, 2 * math.pi); cr.fill()          # a soft white disc so it reads against the tree
    if kind == 0: E.star(cr, x, y, 27 * s, (1.0, 0.78, 0.18), 1.0, rot)
    elif kind == 1: E.heart(cr, x, y, 23 * s, 1.0, (0.92, 0.34, 0.38))
    else:
        cr.set_source_rgb(1.0, 0.82, 0.25); cr.arc(x, y, 24 * s, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(0.35, 0.24, 0.10); cr.set_line_width(3.5); cr.stroke()
        for dx in (-8, 8): cr.arc(x + dx * s, y - 6 * s, 3 * s, 0, 2 * math.pi); cr.fill()
        cr.set_line_cap(1); cr.arc(x, y + 1 * s, 12 * s, 0.2 * math.pi, 0.8 * math.pi); cr.stroke()


def reading(E):
    return E.pose(x=SX, hipy=74, torso=-5, nod=-14, fth=86, fsh=3, bth=78, bsh=-2, fua=28, ffa=92, bua=20, bfa=84)


MSLOT = [(430, 348), (508, 312), (586, 342), (652, 396), (368, 400), (466, 258), (552, 254)]


def top(cr, t, E):   # counts only what was lost, then sinks into sorrow
    ts = t - T2; sad = E.clamp((t - T1) / 2.5)
    E.lamp(cr, on=0.65 - 0.4 * E.ease((ts - 1.0) / 1.5), x=120)
    post(cr, True); leaf(cr, E, CX, CY, 0.05 * E.ease(ts / 1.0), 1.0, 1.0, dark=True)
    E.block(cr, 380, 640, h=84)
    count = E.pose(x=SX, hipy=74, torso=-8, nod=-12, fth=86, fsh=3, bth=78, bsh=-2, fua=28, ffa=92, bua=52, bfa=158)       # a hand at the forehead
    slump = E.pose(x=SX, hipy=74, torso=-27, nod=-27, fth=86, fsh=3, bth=78, bsh=-2, fua=36, ffa=44, bua=28, bfa=38)
    P = E.mix(E.mix(reading(E), count, (t - T1 - 0.4) / 0.7), slump, (ts - 0.2) / 0.9)
    low = E.ease((ts - 0.3) / 0.9)
    face = dict(brow=-0.25 - 0.75 * sad, mouth=-0.1 - 0.7 * sad - 0.15 * low, lx=8, ly=4 + 5 * low, eyes="closed" if ts > 1.3 else "open")
    J = E.joints(P); hx, hy = E.joints(E.mix(reading(E), count, (t - T1 - 0.4) / 0.7))["fha"]; bx, by = hx + 4, hy - 16
    for i, (sx, sy) in enumerate(MSLOT):                   # the losses rise out of the diary and crowd overhead
        t0 = T1 + 0.15 + i * 0.42; u = E.ease((t - t0) / 0.7)
        if t <= t0: continue
        press = 44 * E.ease((ts - 0.1) / 1.0)
        x = E.lerp(bx, sx, u) + 4 * math.sin(t * 2.2 + i); y = E.lerp(by - 30, sy, u) + 5 * math.sin(t * 2.8 + i * 1.7) + press
        minus(cr, x, y, 0.4 + 0.6 * u + 0.12 * E.ease(ts / 1.0))
    d = E.clamp((ts - 0.15) / 0.6)                         # the diary slips off the lap
    if d <= 0: book(cr, bx, by, 1, True)
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    if d > 0: book(cr, E.lerp(bx, 672, d), E.lerp(by, 716, d * d), 1 if d < 0.5 else 0, True, rot=1.45 * d)
    E.rain(cr, t)


def bottom(cr, t, E):   # remembers what the year gave, then says goodbye with thanks
    tg = t - T2; up = E.ease((tg - 0.15) / 0.8); bye = E.ease((tg - 1.2) / 0.5); fly = E.clamp((tg - 1.7) / 2.0)
    warm = E.clamp((t - T1) / 2.5)
    E.rays(cr, t, E.ease(tg / 1.5))
    post(cr, False)
    leaf(cr, E, CX, CY, 0, 1.0, 1.0, new=True)                                             # the new leaf waits underneath
    if fly <= 0: leaf(cr, E, CX, CY, 0, 1.0, 1.0)
    E.block(cr, 380, 640, h=84, dark=False)
    look = E.pose(x=SX, hipy=74, torso=-2, nod=6, fth=86, fsh=3, bth=78, bsh=-2, fua=28, ffa=92, bua=20, bfa=84)            # looks up at the good moments
    hold = E.pose(x=SX + 30, torso=0, nod=3, fua=20, ffa=40, bua=34, bfa=128)                                           # standing, diary at the chest
    wave = E.pose(x=SX + 30, torso=0, nod=4, fua=112, ffa=158 + 17 * math.sin(t * 8.5), bua=34, bfa=128)
    P = E.mix(reading(E), look, (t - T1 - 0.5) / 0.8)
    if tg > 0: P = mixh(E, mixh(E, P, hold, (tg - 0.15) / 0.8), wave, (tg - 1.1) / 0.5)
    mood = E.clamp(0.55 * warm + 0.5 * up)
    face = dict(brow=-0.25 + 0.3 * mood, mouth=-0.1 + 1.1 * mood, lx=8, ly=4 - 4 * E.ease((t - T1 - 0.5) / 0.8), eyes="happy" if bye > 0.5 else "open")
    J = E.joints(P); hx, hy = E.joints(reading(E))["fha"]; bx, by = hx + 4, hy - 16
    ax, ay = J["head"][0] - 4, J["head"][1] + 26
    for i in range(7):                                    # the good moments rise and form an arch overhead
        t0 = T1 + 0.15 + i * 0.42; u = E.ease((t - t0) / 0.7)
        if t <= t0: continue
        a = math.radians(-156 + i * 22); sx, sy = ax + 222 * math.cos(a), ay + 212 * math.sin(a)
        x = E.lerp(bx, sx, u); y = E.lerp(by - 30, sy, u) + 5 * math.sin(t * 2.4 + i * 1.7)
        good(cr, E, i % 3, x, y, (0.4 + 0.6 * u) * (1 + 0.12 * bye * math.sin(t * 5 + i)), 0.15 * math.sin(t * 2 + i))
    cl = E.clamp((tg - 0.05) / 0.3)
    if cl < 1: book(cr, bx, by, 1, False)
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    if cl >= 1: book(cr, J["bha"][0] + 4, J["bha"][1] - 6, 0, False, rot=-0.12)
    if fly > 0:                                           # the old leaf flutters away into the sky
        fx = CX + 150 * fly + 40 * math.sin(fly * 9); fy = CY - 330 * fly * fly - 60 * fly
        leaf(cr, E, fx, fy, 0.5 * math.sin(fly * 11) + 0.6 * fly, 1 - 0.45 * fly, 1 - E.clamp((fly - 0.65) / 0.35))
        E.sparkles(cr, CX, CY, tg - 1.7, n=7)
    E.leaves(cr, t); E.birds(cr, t)

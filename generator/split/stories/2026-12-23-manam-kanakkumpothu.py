"""When the heart feels heavy (emotional, 20:00 slot, 23 Dec 2026).
Same start: a person stands by a bench, bent under a heavy stone (marked with a heart) carried on the back by a rope.
Top: starts to speak but swallows the words (the speech bubble is crossed out); the stone keeps growing until the person
sinks onto the bench under it, alone.
Bottom: a friend walks up and the person talks it through; the stone cracks and shrinks, then turns into a balloon
and the person stands tall, holding its string, the friend beside them.
Props of its own: heart stone on a rope and bench (both), crossed-out speech bubble (top), friend, talking bubble and balloon (bottom).
"""
import math

TITLE = "மனம் கனக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("யாரிடமும் ", WHITE), ("சொல்வதில்லை", RED)], [("தனியாகவே ", RED), ("சுமக்கிறார்", WHITE)]]
BOT = [[("நம்பியவரிடம் ", WHITE), ("பகிர்கிறார்", GREEN)], [("லேசாக ", GREEN), ("உணர்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1074)

INK = (0.05, 0.05, 0.07)
X0 = 500
SHAPE = [1.0, 0.90, 1.06, 0.95, 1.08, 0.92, 1.0, 0.88, 1.05, 0.96, 1.02, 0.93]


def stone(cr, E, x, y, r, dark, a=1.0, crack=0.0):
    if a <= 0 or r <= 1: return
    n = len(SHAPE); pts = [(x + r * SHAPE[i] * math.cos(2 * math.pi * i / n + 0.3), y + r * 0.92 * SHAPE[i] * math.sin(2 * math.pi * i / n + 0.3)) for i in range(n)]
    cr.set_line_join(1); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_source_rgba(*((0.50, 0.55, 0.63) if dark else (0.55, 0.56, 0.60)), a); cr.fill_preserve()
    cr.set_source_rgba(*((0.72, 0.80, 0.92) if dark else INK), a); cr.set_line_width(5); cr.stroke()
    E.heart(cr, x, y + r * 0.04, r * 0.40, a, col=(0.27, 0.29, 0.35))
    if crack > 0:
        cr.set_source_rgba(1, 1, 0.92, a * min(1, crack * 1.5)); cr.set_line_width(4); cr.set_line_cap(1)
        z = [(-0.1, -0.9), (0.12, -0.5), (-0.12, -0.15), (0.14, 0.25), (-0.05, 0.6), (0.1, 0.9)]; k = max(2, int(1 + crack * 5.99))
        cr.move_to(x + z[0][0] * r, y + z[0][1] * r)
        for q in z[1:k]: cr.line_to(x + q[0] * r, y + q[1] * r)
        cr.stroke()


def balloon(cr, x, y, r, a, hand):
    if a <= 0: return
    cr.set_source_rgba(0.30, 0.22, 0.16, a); cr.set_line_width(3); cr.move_to(x, y + r * 1.2); cr.curve_to(x - 14, y + r * 1.9, x + 14, hand[1] - 40, hand[0], hand[1]); cr.stroke()
    cr.save(); cr.translate(x, y); cr.scale(1, 1.14)
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.42, 0.38, a); cr.fill_preserve(); cr.set_source_rgba(0.55, 0.16, 0.14, a); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.55 * a); cr.set_line_width(6); cr.set_line_cap(1); cr.arc(0, 0, r * 0.66, 1.15 * math.pi, 1.45 * math.pi); cr.stroke()
    cr.restore()
    cr.set_source_rgba(0.55, 0.16, 0.14, a); cr.move_to(x, y + r * 1.12); cr.line_to(x - 8, y + r * 1.12 + 13); cr.line_to(x + 8, y + r * 1.12 + 13); cr.close_path(); cr.fill()


def bubble(cr, x, y, s, t, a=1.0, talk=True):
    """Small speech bubble with three dots, tail towards the lower left."""
    if s <= 0 or a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.save(); cr.scale(1, 0.72); cr.arc(0, 0, 70, 0, 2 * math.pi); cr.restore(); cr.move_to(-44, 32); cr.line_to(-76, 74); cr.line_to(-14, 46); cr.close_path()
    cr.set_source_rgba(1, 1, 1, 0.95 * a); cr.fill()
    for i in range(3):
        cr.set_source_rgba(0.25, 0.28, 0.34, a); cr.arc(-26 + i * 26, (-7 * abs(math.sin(t * 5 - i * 0.9)) if talk else 0), 8, 0, 2 * math.pi); cr.fill()
    cr.restore()


def carry(t): return dict(torso=-20, nod=-10 + 2 * math.sin(t * 1.8), fua=24, ffa=150, bua=-4, bfa=12, fth=8, fsh=-8, bth=-6, bsh=-16)


def load(cr, E, J, r, dark, a=1.0, crack=0.0, at=None):
    """The stone hanging on the back from a rope that runs over the shoulder into the front hand."""
    sx, sy = J["sh"]; cx, cy = at or (sx - 52 - r * 0.62, sy + 18 - r * 0.25)
    cr.set_source_rgba(*((0.78, 0.70, 0.52) if dark else (0.45, 0.33, 0.20)), a); cr.set_line_width(5); cr.set_line_cap(1); cr.set_line_join(1)
    cr.move_to(*J["fha"]); cr.line_to(sx - 2, sy - 12); cr.line_to(cx + r * 0.5, cy - r * 0.6); cr.stroke()
    stone(cr, E, cx, cy, r, dark, a, crack)
    return cx, cy


def top(cr, t, E):   # tells no one, then carries it alone
    E.lamp(cr, on=0.6 - 0.4 * E.ease((t - T2) / 1.0), x=100)
    E.block(cr, 380, 640)
    stand = E.pose(x=X0, hipy=119, **carry(t))
    hide = E.pose(x=X0, hipy=117, torso=-26, nod=-22, fua=26, ffa=150, bua=-2, bfa=14, fth=10, fsh=-10, bth=-6, bsh=-18)
    sit = E.pose(x=X0, hipy=84, torso=-36, nod=-22 + 1.5 * math.sin(t * 1.5), fua=30, ffa=140, bua=40, bfa=70, fth=84, fsh=2, bth=76, bsh=-4)
    J = E.joints(E.mix(E.mix(stand, hide, (t - T1 - 1.0) / 0.6), sit, (t - T2) / 0.9))
    r = 46 * (1 + 0.32 * E.ease((t - T1 - 0.8) / 2.0) + 0.62 * E.ease((t - T2) / 1.6))
    load(cr, E, J, r, True)
    sad = E.clamp((t - T1 - 0.9) / 0.6); deep = E.ease((t - T2) / 1.0)
    face = dict(brow=-0.45 - 0.3 * sad - 0.25 * deep, mouth=-0.3 - 0.3 * sad - 0.3 * deep, lx=8, ly=4 + 3 * sad + 3 * deep, eyes="closed" if t > T2 + 1.2 else "open")
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    bx, by = J["head"][0] + 150, J["head"][1] - 96
    gone = E.ease((t - T1 - 1.5) / 0.6); bs = E.pop(t, T1 + 0.2) * (1 - gone)
    bubble(cr, bx, by, bs, t, 1.0, talk=t < T1 + 0.9)
    if bs > 0.35: E.alert(cr, bx, by - 2, 1.5 * E.pop(t, T1 + 0.9) * bs, 0.95)
    E.rain(cr, t)


def friend(cr, E, c, P, face):
    """A second person, drawn mirrored so that they face left, towards the first one."""
    P = dict(P); P["x"] = c; J = E.joints(P)
    cr.save(); cr.translate(2 * c, 0); cr.scale(-1, 1); E.draw_fig(cr, J, face, (0.99, 0.90, 0.78), ink=(0.30, 0.17, 0.12)); cr.restore()


def bottom(cr, t, E):   # shares it with someone trusted, then feels light
    free = E.ease((t - T2) / 0.9)
    E.rays(cr, t, E.ease((t - T2) / 1.2))
    E.block(cr, 380, 640, dark=False)
    ta = T1 + 1.1
    stand = E.pose(x=X0, **carry(t))
    tell = E.pose(x=X0, torso=-12, nod=-2 + 3 * math.sin(t * 4), fua=24, ffa=150, bua=60, bfa=120 + 10 * math.sin(t * 5), fth=6, fsh=-6, bth=-6, bsh=-12)
    light = E.pose(x=X0, torso=1, nod=9, fua=100, ffa=150, bua=-20, bfa=-4, lift=10 * abs(math.sin((t - T2 - 1.6) * 5)) * (t > T2 + 1.6))
    J = E.joints(E.mix(E.mix(stand, tell, (t - T1 - 0.5) / 0.6), light, (t - T2) / 0.9))
    r = 46 * (1 - 0.3 * E.ease((t - ta) / 2.2))
    if free < 1: sc = load(cr, E, J, r * (1 - 0.15 * free), False, 1 - free, E.clamp((t - ta) / 2.0))
    hx, hy = J["fha"]
    if free > 0:
        sx, sy = J["sh"]; bx = E.lerp(sx - 80, hx + 14, free); by = E.lerp(sy, hy - 122 + 6 * math.sin(t * 2.4), free) - 70 * math.sin(math.pi * free)
        balloon(cr, bx + 5 * math.sin(t * 1.7) * free, by, E.lerp(28, 42, free), free, (hx, hy))
    m = E.clamp(0.5 * E.ease((t - ta) / 1.2) + 0.6 * free)
    face = dict(brow=-0.45 + 0.55 * m, mouth=-0.3 + 1.3 * m, lx=8, ly=4 - 5 * m, eyes="happy" if t > T2 + 1.3 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    c = E.lerp(1190, 760, E.ease((t - T1) / 1.1))   # the friend walks in from the right
    if t < ta: FP = E.walk(0, (t - T1) * 8, amp=22)
    else:
        listen = E.pose(x=0, torso=-5, nod=-4 + 4 * math.sin(t * 3.0), fua=30, ffa=95, bua=-6, bfa=10)
        cheer = E.pose(x=0, torso=0, nod=6, fua=140, ffa=170 + 12 * math.sin(t * 8), bua=-10, bfa=6)
        FP = E.mix(E.mix(E.walk(0, 0.0, amp=22), listen, (t - ta) / 0.4), cheer, (t - T2 - 0.5) / 0.6)
    if t > T1: friend(cr, E, c, FP, dict(brow=-0.1 + 0.2 * free, mouth=0.35 + 0.6 * free, lx=8, ly=1, eyes="happy" if t > T2 + 1.3 else "open"))
    bubble(cr, J["head"][0] + 128, J["head"][1] - 104, E.pop(t, ta + 0.2) * (1 - free), t, 1.0)
    if t > T2 + 1.6: E.sparkles(cr, hx + 14, hy - 122, t - T2 - 1.6, n=7)
    E.leaves(cr, t); E.birds(cr, t)

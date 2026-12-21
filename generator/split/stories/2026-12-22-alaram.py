"""When the alarm rings (self-development, 07:00 slot, 22 Dec 2026).
Same start: a sleepy person sits on the edge of the bed while the alarm clock rings on the bedside table.
Top: taps snooze ("five more minutes"), flops back on the pillow and sleeps on (Z's) while the clock hands race and it rings again.
Bottom: switches the alarm off, stands up at once and stretches, then walks off into the rising sun.
Props of its own: bed, bedside table and alarm clock (both), floating Z's (top), rising sun and green tick on the clock (bottom).
"""
import math

TITLE = "அலாரம் அடிக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("இன்னும் ஐந்து நிமிடம் ", RED), ("என்கிறார்", WHITE)], [("மீண்டும் ", WHITE), ("தூங்கிவிடுகிறார்", RED)]]
BOT = [[("உடனே ", GREEN), ("எழுந்து நிற்கிறார்", WHITE)], [("புத்துணர்வுடன் ", GREEN), ("நாளைத் தொடங்குகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1069)

BX0, BX1, BT = 240, 640, 644          # bed: left, right, mattress top
CX, CY = 722, 556                     # alarm clock centre
LEGS = dict(fth=84, fsh=2, bth=78, bsh=-2)
SIT = dict(x=560, hipy=84, torso=-6, nod=-14, fua=30, ffa=75, bua=20, bfa=70, **LEGS)
REACH = dict(x=560, hipy=84, torso=-20, nod=-6, fua=105, ffa=100, bua=10, bfa=40, **LEGS)


def bed(cr, dark):
    frame = (0.06, 0.08, 0.11) if dark else (0.45, 0.33, 0.22)
    line = (0.52, 0.62, 0.74) if dark else (0.30, 0.20, 0.12)
    cr.set_source_rgb(*frame); cr.rectangle(BX0 - 26, BT - 120, 30, 216); cr.fill()                 # headboard
    cr.rectangle(BX0, BT + 40, BX1 - BX0, 34); cr.fill()
    for x in (BX0 + 10, BX1 - 30): cr.rectangle(x, BT + 70, 20, 26); cr.fill()
    cr.rectangle(BX0, BT, BX1 - BX0, 44); cr.set_source_rgb(*((0.30, 0.37, 0.46) if dark else (0.99, 0.96, 0.90))); cr.fill_preserve()
    cr.set_source_rgb(*line); cr.set_line_width(4); cr.stroke()
    cr.rectangle(BX0 + 200, BT, BX1 - BX0 - 200, 44); cr.set_source_rgb(*((0.20, 0.27, 0.40) if dark else (0.90, 0.52, 0.38))); cr.fill_preserve()   # blanket
    cr.set_source_rgb(*line); cr.stroke()
    cr.save(); cr.translate(BX0 + 135, BT - 14); cr.scale(1, 0.32); cr.arc(0, 0, 82, 0, 2 * math.pi); cr.restore()                                   # pillow
    cr.set_source_rgb(*((0.42, 0.50, 0.60) if dark else (1, 1, 0.97))); cr.fill_preserve(); cr.set_source_rgb(*line); cr.stroke()


def table(cr, dark):
    cr.set_source_rgb(*((0.06, 0.08, 0.11) if dark else (0.45, 0.33, 0.22)))
    cr.rectangle(CX - 62, 600, 124, 14); cr.fill(); cr.rectangle(CX - 8, 612, 16, 128); cr.fill(); cr.rectangle(CX - 40, 730, 80, 10); cr.fill()
    if dark: cr.set_source_rgba(0.5, 0.6, 0.72, 0.35); cr.rectangle(CX - 62, 600, 124, 3); cr.fill()


def alarm(cr, t, ring, hands, dark, red=False, tick=0.0):
    """Twin-bell alarm clock. ring 0..1 shakes it and draws sound arcs; hands = angle of the minute hand."""
    x = CX + 5 * math.sin(t * 55) * ring; y = CY
    body = (0.80, 0.30, 0.26) if not dark else (0.55, 0.26, 0.26)
    ink = (0.05, 0.05, 0.07)
    cr.set_line_cap(1); cr.set_source_rgb(*ink); cr.set_line_width(8)
    for s in (-1, 1): cr.move_to(x + s * 22, y + 28); cr.line_to(x + s * 32, y + 43); cr.stroke()
    for s in (-1, 1):
        cr.set_source_rgb(*body); cr.arc(x + s * 25, y - 33, 16, math.pi, 2 * math.pi); cr.close_path(); cr.fill_preserve(); cr.set_source_rgb(*ink); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgb(*ink); cr.rectangle(x - 5, y - 50, 10, 12); cr.fill()
    cr.set_source_rgb(*body); cr.arc(x, y, 40, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(*ink); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgb(*((0.86, 0.89, 0.94) if dark else (1, 0.99, 0.95))); cr.arc(x, y, 30, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*ink)
    for a, L, w in ((hands, 22, 4), (hands / 12 - 1.05, 14, 6)):
        cr.set_line_width(w); cr.move_to(x, y); cr.line_to(x + L * math.sin(a), y - L * math.cos(a)); cr.stroke()
    if tick > 0:
        cr.set_source_rgba(0.16, 0.66, 0.36, min(1, tick)); cr.arc(x + 36, y - 40, 22 * tick, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, min(1, tick)); cr.set_line_width(6); cr.set_line_join(1)
        cr.move_to(x + 26, y - 40); cr.line_to(x + 33, y - 32); cr.line_to(x + 47, y - 49); cr.stroke()
    if ring > 0:
        col = (1.0, 0.42, 0.36) if red else ((0.85, 0.90, 0.98) if dark else (0.35, 0.25, 0.15))
        cr.set_line_width(5)
        for s in (-1, 1):
            for i in range(2):
                r = 62 + i * 20 + 5 * math.sin(t * 30); c = math.pi * (1.25 if s < 0 else 1.75)
                cr.set_source_rgba(*col, 0.9 - 0.35 * i); cr.arc(CX, CY - 6, r, c - 0.32, c + 0.32); cr.stroke()


def zed(cr, x, y, s, a):
    if a <= 0: return
    cr.set_source_rgba(0.82, 0.88, 0.97, a); cr.set_line_width(max(3, s * 0.3)); cr.set_line_cap(1); cr.set_line_join(1)
    cr.move_to(x - s, y - s); cr.line_to(x + s, y - s); cr.line_to(x - s, y + s); cr.line_to(x + s, y + s); cr.stroke()


def sun(cr, x, y, s, t):
    if s <= 0: return
    cr.set_line_cap(1); cr.set_source_rgba(1.0, 0.72, 0.20, 0.95); cr.set_line_width(8)
    for i in range(10):
        a = t * 0.5 + i * math.pi / 5; cr.move_to(x + 70 * s * math.cos(a), y + 70 * s * math.sin(a)); cr.line_to(x + 92 * s * math.cos(a), y + 92 * s * math.sin(a)); cr.stroke()
    cr.set_source_rgb(1.0, 0.80, 0.28); cr.arc(x, y, 54 * s, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(0.85, 0.55, 0.12); cr.set_line_width(5); cr.stroke()


def draw_rot(cr, E, P, face, deg, **kw):
    """Draw the figure tipped back by `deg` degrees around the hip (0 = upright). Returns real joint positions."""
    J = E.joints(P); hx, hy = J["hip"]; r = -math.radians(deg); c, s = math.cos(r), math.sin(r)
    cr.save(); cr.translate(hx, hy); cr.rotate(r); cr.translate(-hx, -hy); E.draw_fig(cr, J, face, **kw); cr.restore()
    return {n: (hx + (x - hx) * c - (y - hy) * s, hy + (x - hx) * s + (y - hy) * c) for n, (x, y) in J.items()}


def press(t, back): return (lambda e: e((t - T1) / 0.45) * (1 - e((t - T1 - back) / 0.45)))


def top(cr, t, E):   # snoozes, then sleeps on
    E.lamp(cr, on=0.55 - 0.35 * E.ease((t - T2) / 1.0), x=20)
    bed(cr, True); table(cr, True)
    again = t > T2 + 2.9
    alarm(cr, t, 1.0 if (t < T1 + 0.45 or again) else 0.0, (t - T1 - 0.45) * 5 if t > T1 + 0.45 else 0.0, True, red=again)
    sit = E.pose(**SIT); sit["nod"] = -14 + 4 * math.sin(t * 2.2)
    P = E.mix(sit, E.pose(**REACH), press(t, 1.0)(E.ease))
    lie = E.ease((t - T2 - 0.1) / 0.7)
    P = E.mix(P, E.pose(x=560, hipy=84, torso=0, nod=4, fua=2, ffa=26, bua=-4, bfa=12, **LEGS), lie)
    deg = 78 * lie + 1.5 * math.sin(t * 2) * lie
    for k in ("fth", "fsh", "bth", "bsh"): P[k] -= deg          # the legs stay hanging over the edge of the bed
    face = dict(brow=-0.35 - 0.45 * E.ease((t - T2 - 3.0) / 0.5), mouth=-0.25 - 0.2 * E.ease((t - T2 - 3.0) / 0.5), lx=8, ly=3, eyes="closed")
    J = draw_rot(cr, E, P, face, deg, head_fill=E.HEAD_DARK, rim=E.RIM)
    if t > T2 + 0.9:
        hx, hy = J["head"]
        for i in range(3):
            u = ((t - T2 - 0.9) * 0.42 + i / 3) % 1
            zed(cr, hx + 50 + 80 * u, hy - 80 - 170 * u, 12 + 16 * u, math.sin(math.pi * u) * E.clamp((t - T2 - 0.9) / 0.4))
    E.rain(cr, t)


def bottom(cr, t, E):   # gets up at once, then starts the day fresh
    E.rays(cr, t, E.ease((t - T2) / 1.2))
    sun(cr, 965, 350, E.pop(t, T2 + 0.4), t)
    bed(cr, False); table(cr, False)
    alarm(cr, t, 1.0 if t < T1 + 0.45 else 0.0, (t - T1) * 0.4 if t > T1 else 0.0, False, tick=E.pop(t, T1 + 0.5))
    ta = T1 + 0.9
    sit = E.pose(**SIT); sit["nod"] = -14 + 4 * math.sin(t * 2.2)
    stand = E.pose(x=650, hipy=120, torso=0, nod=0, fua=20, ffa=30, bua=-15, bfa=5)
    stretch = E.pose(x=650, hipy=120, torso=3 * math.sin(t * 3), nod=8, fua=128, ffa=162, bua=-128, bfa=-162)
    if t < ta: P = E.mix(sit, E.pose(**REACH), press(t, 0.6)(E.ease))
    elif t < T2: P = E.mix(E.mix(sit, stand, (t - ta) / 0.5), stretch, (t - ta - 0.4) / 0.5)
    else:
        x = E.lerp(650, 830, E.ease((t - T2) / 1.8)); P = E.walk(x, t * 7, amp=20, torso=-3); u = E.ease((t - T2) / 0.35)
        for k in ("fua", "ffa", "bua", "bfa"): P[k] = E.lerp(stretch[k], P[k], u)
        hop = 14 * abs(math.sin((t - T2 - 2.0) * 5)) * (t > T2 + 2.0)
        P = E.mix(P, E.pose(x=830, fua=122, ffa=142, bua=-122, bfa=-142, nod=6, lift=hop), (t - T2 - 1.6) / 0.4)
    m = E.clamp(0.35 * E.ease((t - T1 - 0.4) / 0.5) + 0.35 * E.ease((t - ta - 0.4) / 0.5) + 0.4 * E.ease((t - T2) / 0.6))
    happy = (ta + 0.7 < t < T2) or t > T2 + 2.0
    face = dict(brow=-0.35 + 0.45 * m, mouth=-0.25 + 1.25 * m, lx=8, ly=3 - 3 * m, eyes="closed" if t < T1 + 0.5 else ("happy" if happy else "open"))
    J = E.joints(P); E.draw_fig(cr, J, face, E.HEAD_WARM)
    if t > T2 + 2.0: E.sparkles(cr, J["head"][0], J["head"][1] - 20, t - T2 - 2.0)
    E.leaves(cr, t); E.birds(cr, t)

"""When a new opportunity comes (self-development, 07:00 slot, 25 Dec 2026).
Same start: a person stands in front of a tall ladder with a bright star at its top and points up at it.
Top: imagines the ladder breaking (fear bubble), backs away with folded arms and hunches; the star drifts off and fades.
Bottom: imagines the climb working out (bubble with a small ladder and a green tick), walks to the ladder,
climbs the first rungs (they turn green under the feet) and reaches for the glowing star.
Props of its own: ladder and star (both), fear bubble with a snapped ladder (top), tick bubble and green rungs (bottom).
"""
import math

TITLE = "புதிய வாய்ப்பு வரும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("என்னால் ", WHITE), ("முடியாது", RED), (" என்கிறார்", WHITE)], [("வாய்ப்பைத் ", WHITE), ("தவற விடுகிறார்", RED)]]
BOT = [[("கற்றுக்கொள்ளலாம்", GREEN), (" என நம்புகிறார்", WHITE)], [("முதல் படியில் ", WHITE), ("ஏறுகிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1078)

X0, LX0, LX1, LTOP = 470, 715, 795, 310     # figure x, ladder rails, ladder top
SX, SY = 755, 262                           # the star
RUNGS = [685 - 55 * i for i in range(7)]


def ladder(cr, dark, green=0.0, a=1.0):
    rail = (0.42, 0.50, 0.62) if dark else (0.50, 0.35, 0.20)
    cr.set_line_cap(1); cr.set_line_width(12)
    for i, y in enumerate(RUNGS):
        g = max(0.0, min(1.0, green - i))
        col = tuple(rail[j] + ((0.20, 0.70, 0.40)[j] - rail[j]) * g for j in range(3))
        cr.set_source_rgba(*col, a); cr.move_to(LX0, y); cr.line_to(LX1, y); cr.stroke()
    cr.set_source_rgba(*rail, a); cr.set_line_width(14)
    for x in (LX0, LX1): cr.move_to(x, 740); cr.line_to(x, LTOP); cr.stroke()


def big_star(cr, E, x, y, t, a=1.0, glow=0.0, grey=0.0):
    if a <= 0: return
    import cairocffi as cairo
    r = 150 + 60 * glow
    g = cairo.RadialGradient(x, y, 8, x, y, r); g.add_color_stop_rgba(0, 1, 0.93, 0.5, (0.45 + 0.4 * glow) * a * (1 - grey)); g.add_color_stop_rgba(1, 1, 0.93, 0.5, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    col = (1.0 - 0.45 * grey, 0.84 - 0.26 * grey, 0.25 + 0.40 * grey)
    E.star(cr, x, y, 42 + 3 * math.sin(t * 4) + 8 * glow, col, a, 0.12 * math.sin(t * 1.5))


def bubble(cr, x, y, s, a, tail=-1):
    """Thought bubble (white ellipse and two trailing dots towards the head)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.save(); cr.scale(1.25, 1.0); cr.arc(0, 0, 74, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.98, 0.98, 1.0, 0.95 * a); cr.fill_preserve(); cr.set_source_rgba(0.10, 0.12, 0.16, a); cr.set_line_width(4); cr.stroke()
    for dx, dy, r in ((58 * -tail, 88, 13), (78 * -tail, 116, 8)):
        cr.arc(dx, dy, r, 0, 2 * math.pi); cr.set_source_rgba(0.98, 0.98, 1.0, 0.95 * a); cr.fill_preserve(); cr.set_source_rgba(0.10, 0.12, 0.16, a); cr.stroke()
    cr.restore()


def mini_ladder(cr, x, y, col, a, snapped=0.0):
    cr.set_source_rgba(*col, a); cr.set_line_width(6); cr.set_line_cap(1)
    if snapped <= 0:
        for dx in (-16, 16): cr.move_to(x + dx, y + 46); cr.line_to(x + dx, y - 46); cr.stroke()
        for i in range(4): cr.move_to(x - 16, y + 34 - i * 22); cr.line_to(x + 16, y + 34 - i * 22); cr.stroke()
    else:
        for dx in (-16, 16): cr.move_to(x + dx, y + 46); cr.line_to(x + dx, y + 6); cr.stroke()
        cr.move_to(x - 16, y + 34); cr.line_to(x + 16, y + 34); cr.move_to(x - 16, y + 14); cr.line_to(x + 16, y + 14); cr.stroke()
        cr.save(); cr.translate(x + 10, y - 18); cr.rotate(0.55 * snapped)
        for dx in (-16, 16): cr.move_to(dx, 16); cr.line_to(dx, -30); cr.stroke()
        cr.move_to(-16, 4); cr.line_to(16, 4); cr.move_to(-16, -16); cr.line_to(16, -16); cr.stroke(); cr.restore()
        cr.set_source_rgba(0.88, 0.24, 0.22, a); cr.set_line_width(7); cr.set_line_join(1)
        cr.move_to(x - 34, y + 2); cr.line_to(x - 20, y - 8); cr.line_to(x - 8, y + 4); cr.line_to(x + 4, y - 6); cr.stroke()


def look(t, E):
    return E.pose(x=X0, fua=128 + 4 * math.sin(t * 3), ffa=118 + 5 * math.sin(t * 3), bua=-8, bfa=6, nod=7, torso=2)


def top(cr, t, E):   # says "I can't", then lets the chance go
    ladder(cr, True)
    gone = E.ease((t - T2 - 0.2) / 2.6)
    big_star(cr, E, SX + 120 * gone, SY - 150 * gone, t, a=1 - gone, grey=E.clamp(gone * 1.6))
    back = E.ease((t - T1 - 0.2) / 1.6); x = E.lerp(X0, 330, back)
    refuse = E.pose(x=x, fua=62, ffa=150 + 8 * math.sin(t * 10), bua=40, bfa=140 + 8 * math.sin(t * 10 + 1), nod=2, torso=6,
                    fth=6 + 9 * math.sin(t * 8) * (back < 1), bth=-6 - 9 * math.sin(t * 8) * (back < 1))
    closed = E.pose(x=330, fua=14, ffa=104, bua=6, bfa=96, nod=-26, torso=-5, fth=4, fsh=-6, bth=-6, bsh=-12)
    P = E.mix(E.mix(look(t, E), refuse, (t - T1) / 0.45), closed, (t - T2) / 0.9); P["x"] = x
    J = E.joints(P); hx, hy = J["head"]
    fear = E.clamp((t - T1) / 0.6); low = E.ease((t - T2) / 0.9)
    face = dict(brow=-0.25 - 0.6 * fear - 0.15 * low, mouth=0.1 - 0.6 * fear - 0.4 * low, lx=10 - 6 * low, ly=-5 + 5 * fear + 7 * low, eyes="closed" if t > T2 + 1.6 else "open")
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    b = E.pop(t, T1 + 0.25, 0.35) * (1 - E.ease((t - T2 - 0.3) / 0.8))
    if b > 0:
        bubble(cr, hx - 40, hy - 196, b, min(1.0, b), tail=-1)
        mini_ladder(cr, hx - 40, hy - 196, (0.30, 0.34, 0.42), min(1.0, b), snapped=E.ease((t - T1 - 0.8) / 0.5))
    E.rain(cr, t)


def bottom(cr, t, E):   # believes it can be learnt, then climbs the first rungs
    go = E.ease((t - T2) / 0.6)
    E.rays(cr, t, go)
    cx = 688                                             # where the person stands to climb
    rise = 55 * (E.ease((t - T2 - 1.3) / 0.7) + E.ease((t - T2 - 2.3) / 0.7))
    ladder(cr, False, green=rise / 55)
    reach = E.ease((t - T2 - 3.1) / 0.5)
    big_star(cr, E, SX, SY, t, glow=reach)
    sure = E.ease((t - T1) / 0.6)
    trust = E.pose(x=X0, fua=30, ffa=150, bua=-12, bfa=4, nod=4, torso=0)                       # fist at the chest
    x = E.lerp(X0, cx, E.clamp((t - T2 - 0.1) / 1.1))
    stride = E.walk(x, (t - T2) * 8, amp=20); stride.update(fua=80, ffa=100, bua=30, bfa=60)
    s1 = math.sin(math.pi * E.clamp((t - T2 - 1.3) / 0.7)); s2 = math.sin(math.pi * E.clamp((t - T2 - 2.3) / 0.7))
    climb = E.pose(x=cx, fua=104 - 18 * s2, ffa=120, bua=86 - 18 * s1, bfa=108, nod=6, torso=-3, fth=62 * s1, fsh=-22 * s1, bth=62 * s2, bsh=-22 * s2)
    top_ = E.pose(x=cx, fua=150, ffa=146, bua=84, bfa=100, nod=8, torso=-2)
    if t < T2: P = E.mix(look(t, E), trust, sure)
    else: P = E.mix(E.mix(E.mix(trust, stride, (t - T2) / 0.3), climb, (t - T2 - 1.0) / 0.35), top_, reach); P["x"] = x
    J = E.joints(P, gy=E.GYL - rise); hx, hy = J["head"]
    m = E.clamp(0.45 * sure + 0.35 * go + 0.4 * reach)
    face = dict(brow=-0.25 + 0.35 * m, mouth=0.1 + 0.9 * m, lx=10, ly=-5 + 3 * sure * (1 - go), eyes="happy" if t > T2 + 3.5 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    b = E.pop(t, T1 + 0.25, 0.35) * (1 - go)
    if b > 0:
        bubble(cr, hx - 40, hy - 196, b, min(1.0, b), tail=-1)
        mini_ladder(cr, hx - 62, hy - 196, (0.50, 0.35, 0.20), min(1.0, b))
        k = E.clamp((t - T1 - 0.8) / 0.4)
        if k > 0:
            cr.set_source_rgba(0.16, 0.66, 0.36, min(1.0, b)); cr.set_line_width(10); cr.set_line_cap(1); cr.set_line_join(1)
            pts = [(hx - 28, hy - 196), (hx - 10, hy - 178), (hx + 26, hy - 222)]
            cr.move_to(*pts[0]); cr.line_to(*pts[1])
            if k > 0.5: cr.line_to(pts[1][0] + (pts[2][0] - pts[1][0]) * (k - 0.5) * 2, pts[1][1] + (pts[2][1] - pts[1][1]) * (k - 0.5) * 2)
            cr.stroke()
    if reach > 0.5: E.sparkles(cr, SX, SY, t - T2 - 3.3, n=8)
    E.leaves(cr, t); E.birds(cr, t)

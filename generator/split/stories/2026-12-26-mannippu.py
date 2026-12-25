"""When you owe someone an apology (emotional, 20:00 slot, 26 Dec 2026).
Same start: two people joined by a thread that is fraying in the middle. The other person has turned away, hurt;
a dark speech bubble with a thorny twig (the harsh words) hangs between them.
Top: puts the hands on the hips and turns away too; the thread snaps, the other person walks off and a red arrow shows the gap growing.
Bottom: steps closer with a hand on the heart and says sorry (the thorny twig grows leaves); offers a flower, the other person
turns back and takes it, the thread is tied again with a green bow and hearts rise.
Props of its own: the fraying thread and the thorny-twig bubble (both), the snapped ends and the gap arrow (top),
the leafy twig, the flower, the green bow and the hearts (bottom).
"""
import math

TITLE = "மன்னிப்புக் கேட்க வேண்டியபோது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("பிடிவாதமாக ", RED), ("நிற்கிறார்", WHITE)], [("இடைவெளியை ", RED), ("வளர்க்கிறார்", WHITE)]]
BOT = [[("மனதார ", WHITE), ("மன்னிப்புக் ", GREEN), ("கேட்கிறார்", WHITE)], [("உறவைச் ", WHITE), ("சரிசெய்கிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1083)

XM, XO = 350, 760                     # main person, other person
BX, BY = 560, 338                     # the speech bubble with the twig
START = dict(x=XM, torso=-3, nod=-5, fua=38, ffa=64, bua=-8, bfa=10)
OTHER0 = dict(x=XO, torso=-6, nod=-14, fua=10, ffa=22, bua=-14, bfa=-2)


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def thread(cr, A, B, col, sag, fray=0.0, bow=0.0, t=0.0):
    """The thread between the two wrists; fray 0..1 shows the worn red middle, bow 0..1 ties a green bow there."""
    cr.set_line_cap(1); cr.set_source_rgb(*col); cr.set_line_width(6)
    c1 = (A[0] + (B[0] - A[0]) * 0.3, A[1] + (B[1] - A[1]) * 0.3 + sag); c2 = (A[0] + (B[0] - A[0]) * 0.7, A[1] + (B[1] - A[1]) * 0.7 + sag)
    cr.move_to(*A); cr.curve_to(*c1, *c2, *B); cr.stroke()
    mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 0.75 * sag
    if fray > 0:
        cr.set_source_rgba(0.95, 0.34, 0.30, fray); cr.set_line_width(5)
        for i in range(5):
            a = -2.6 + i * 0.52 + 0.25 * math.sin(t * 8 + i); r = 26 + 6 * math.sin(t * 6 + i * 2)
            cr.move_to(mx + (i - 2) * 5, my); cr.line_to(mx + (i - 2) * 5 + r * math.cos(a), my + r * math.sin(a)); cr.stroke()
        cr.arc(mx, my, 9, 0, 2 * math.pi); cr.fill()
    if bow > 0:
        cr.save(); cr.translate(mx, my); cr.scale(bow, bow); cr.set_source_rgb(0.18, 0.66, 0.38); cr.set_line_width(7); cr.set_line_join(1)
        for sg in (-1, 1):
            cr.move_to(0, 0); cr.curve_to(sg * 22, -40, sg * 58, -30, sg * 44, -4); cr.curve_to(sg * 36, 10, sg * 14, 8, 0, 0); cr.stroke()
            cr.move_to(0, 0); cr.line_to(sg * 20, 36); cr.stroke()
        cr.arc(0, 0, 10, 0, 2 * math.pi); cr.fill(); cr.restore()
    return mx, my


def dangle(cr, A, d, n, col, t):
    """A snapped end hanging from a wrist; d = +1 trails to the right, -1 to the left."""
    cr.set_line_cap(1); cr.set_source_rgb(*col); cr.set_line_width(6)
    sw = 10 * math.sin(t * 3)
    cr.move_to(*A); cr.curve_to(A[0] + sw, A[1] + 50, A[0] + d * 10 - sw, 700, A[0] + d * 26, 733); cr.curve_to(A[0] + d * 50, 742, A[0] + d * n * 0.6, 726, A[0] + d * n, 735); cr.stroke()
    cr.set_source_rgb(0.95, 0.34, 0.30); cr.set_line_width(4)
    for i in range(3): cr.move_to(A[0] + d * n, 735); cr.line_to(A[0] + d * (n + 16), 722 + i * 10); cr.stroke()


def twig_bubble(cr, t, s, dark, mood=0.0, leafy=0.0, a=1.0):
    """Speech bubble with a thorny twig: the harsh words. mood 0..1 makes it redder; leafy 0..1 grows green leaves over the thorns."""
    if s <= 0 or a <= 0: return
    cr.save(); cr.translate(BX, BY); cr.scale(s, s)
    base = (0.36, 0.40, 0.50) if dark else (0.50, 0.46, 0.50)
    col = tuple(base[i] + ((0.50, 0.20, 0.22)[i] - base[i]) * mood + ((1.0, 1.0, 0.97)[i] - base[i]) * leafy for i in range(3))
    cr.move_to(-58, 40); cr.line_to(-108, 88); cr.line_to(-20, 56); cr.close_path()
    x0, y0, w, h, r = -80, -50, 156, 108, 28
    cr.new_sub_path(); cr.arc(x0 + w - r, y0 + r, r, -math.pi / 2, 0); cr.arc(x0 + w - r, y0 + h - r, r, 0, math.pi / 2)
    cr.arc(x0 + r, y0 + h - r, r, math.pi / 2, math.pi); cr.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); cr.close_path()
    cr.set_source_rgba(*col, a); cr.fill()
    stem = (0.16, 0.14, 0.16) if leafy < 0.5 else (0.30, 0.46, 0.24)
    cr.set_source_rgba(*stem, a); cr.set_line_width(8); cr.set_line_cap(1); cr.move_to(-58, 30); cr.curve_to(-30, 0, 10, 20, 54, -24); cr.stroke()
    for i, (x, y, ang) in enumerate(((-40, 12, -1.9), (-16, 8, 1.2), (8, 6, -1.7), (30, -4, 1.0), (46, -16, -2.2))):
        th = (1 - leafy)
        if th > 0.02:                                   # thorns
            cr.set_source_rgba(0.92, 0.36, 0.32, a * th); L = (24 + 4 * math.sin(t * 7 + i)) * th
            cr.move_to(x - 6, y); cr.line_to(x + L * math.cos(ang), y + L * math.sin(ang)); cr.line_to(x + 6, y); cr.close_path(); cr.fill()
        if leafy > 0.02:                                # leaves
            cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(leafy, leafy); cr.set_source_rgba(0.22, 0.66, 0.36, a)
            cr.move_to(0, 0); cr.curve_to(10, -12, 28, -10, 34, 0); cr.curve_to(28, 10, 10, 12, 0, 0); cr.fill(); cr.restore()
    cr.restore()


def flower(cr, x, y, s, t):
    if s <= 0: return
    cr.set_line_cap(1); cr.set_source_rgb(0.25, 0.55, 0.28); cr.set_line_width(6); cr.move_to(x, y + 14); cr.line_to(x + 2, y - 46 * s); cr.stroke()
    cr.save(); cr.translate(x + 2, y - 46 * s - 14 * s); cr.scale(s, s); cr.rotate(0.15 * math.sin(t * 3))
    for i in range(6):
        a = i * math.pi / 3; cr.set_source_rgb(0.96, 0.42, 0.52); cr.arc(19 * math.cos(a), 19 * math.sin(a), 13, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1.0, 0.84, 0.30); cr.arc(0, 0, 12, 0, 2 * math.pi); cr.fill(); cr.restore()


def top(cr, t, E):   # stays stubborn, and the gap grows
    E.lamp(cr, on=0.7 - 0.5 * E.ease((t - T2 - 1.0) / 1.5), x=40)
    snap_t = T2 + 0.5
    stub = E.ease((t - T1) / 0.5); away = E.ease((t - T2 - 0.2) / 2.6); low = E.ease((t - T2 - 2.4) / 1.2)
    twig_bubble(cr, t, 1 + 0.22 * E.ease((t - T1) / 1.2), True, mood=E.ease((t - T1) / 1.5))
    # the other person: hurt, then walks away
    ox = E.lerp(XO, 950, away)
    OP = E.pose(**OTHER0) if away <= 0 else E.mix(E.walk(ox, t * 5.5, amp=16, torso=-6), E.pose(**dict(OTHER0, x=ox)), (away - 0.92) / 0.08)
    OP.update(nod=-14 - 6 * away)
    oface = dict(brow=-0.8, mouth=-0.6, lx=9, ly=6, eyes="closed" if away > 0.3 else "open")
    OJ = E.joints(OP)
    # the main person: hands on the hips, turned away, then the shoulders drop
    hips = E.pose(x=XM, torso=4, nod=9, fua=58, ffa=-42, bua=-52, bfa=40)
    slump = E.pose(x=XM, torso=-7, nod=-20, fua=14, ffa=22, bua=-6, bfa=6)
    if t < T1 + 0.25: P = E.mix(E.pose(**START), E.pose(x=XM, torso=0, nod=0, fua=14, ffa=24, bua=-8, bfa=8), stub); flip = False
    else: P = E.mix(E.mix(E.pose(x=XM, torso=0, nod=0, fua=14, ffa=24, bua=-8, bfa=8), hips, (t - T1 - 0.25) / 0.4), slump, low); flip = True
    face = dict(brow=-0.6 - 0.1 * stub - 0.3 * low, mouth=-0.4 - 0.25 * stub - 0.3 * low, lx=9, ly=10 * low,
                eyes="closed" if (T1 + 0.5 < t < T2 + 2.4) else "open")
    J0 = E.joints(P); MW = (2 * XM - J0["bha"][0], J0["bha"][1]) if flip else J0["bha"]
    grey = (0.74, 0.79, 0.88)
    if t < snap_t:
        thread(cr, MW, OJ["bha"], grey, 58 - 46 * E.clamp((t - T2 - 0.2) / 0.3), fray=E.clamp(0.75 + 0.25 * stub), t=t)
    else:
        f = E.ease((t - snap_t) / 0.35); dangle(cr, MW, 1, 30 + 90 * f, grey, t); dangle(cr, OJ["bha"], -1, 30 + 60 * f, grey, t + 1)
        if t < snap_t + 0.35:                              # the snap
            mx, my = (MW[0] + OJ["bha"][0]) / 2, (MW[1] + OJ["bha"][1]) / 2 + 10
            cr.set_source_rgba(1, 0.5, 0.45, 1 - f); cr.set_line_width(6); cr.set_line_cap(1)
            for i in range(6): a = i * math.pi / 3 + 0.3; cr.move_to(mx + 18 * math.cos(a), my + 18 * math.sin(a)); cr.line_to(mx + (30 + 40 * f) * math.cos(a), my + (30 + 40 * f) * math.sin(a)); cr.stroke()
    E.draw_fig(cr, OJ, oface, E.HEAD_DARK, rim=E.RIM)
    draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    g = E.ease((t - T2 - 1.0) / 0.5)                        # the growing gap: a red two-way arrow
    if g > 0:
        x0, x1, y = XM + 70, ox - 70, 610
        cr.set_source_rgba(0.95, 0.36, 0.32, 0.95 * g); cr.set_line_width(8); cr.set_line_cap(1); cr.set_line_join(1)
        cr.set_dash([22, 18], -t * 30); cr.move_to(x0 + 12, y); cr.line_to(x1 - 12, y); cr.stroke(); cr.set_dash([])
        for x, d in ((x0, 1), (x1, -1)): cr.move_to(x + d * 26, y - 22); cr.line_to(x, y); cr.line_to(x + d * 26, y + 22); cr.stroke()
    E.rain(cr, t)


def bottom(cr, t, E):   # says sorry from the heart, and mends it
    tb = T2 + 2.0                                           # the bow is tied
    sorry = E.ease((t - T1) / 0.9); give = E.ease((t - T2 - 0.2) / 0.7); near = E.ease((t - T2 - 0.9) / 1.0); done = E.ease((t - tb) / 0.5)
    E.rays(cr, t, done)
    twig_bubble(cr, t, 1.0, False, leafy=E.ease((t - T1 - 0.9) / 1.6), a=1 - E.ease((t - T2 - 0.1) / 0.6))
    # the other person: turns round at the apology, comes closer and takes the flower
    turned = t > T1 + 2.3
    ox = E.lerp(XO, 664, near)
    listen = dict(x=ox, torso=-2, nod=-2, fua=10, ffa=22, bua=-12, bfa=0)
    take = E.pose(x=ox, torso=-3, nod=2, fua=62, ffa=84, bua=-12, bfa=2)
    if not turned: OP = E.pose(**OTHER0)
    elif near <= 0 or near >= 1: OP = E.mix(E.pose(**listen), take, (t - T2 - 1.7) / 0.4)
    else: OP = E.walk(ox, t * 7, amp=14, torso=-3)
    soft = E.ease((t - T1 - 2.3) / 1.0)
    oface = dict(brow=-0.8 + 0.8 * soft, mouth=-0.6 + 0.6 * soft + 0.9 * E.ease((t - T2 - 1.6) / 0.6), lx=9, ly=6 - 6 * soft, eyes="happy" if done > 0.5 else "open")
    # the main person: steps closer with a hand on the heart, then holds out a flower
    x = E.lerp(XM, 440, E.ease((t - T1) / 1.1))
    heartp = E.pose(x=x, torso=-6, nod=-14, fua=24, ffa=150, bua=-8, bfa=8)
    offer = E.pose(x=x, torso=-4, nod=-2, fua=70, ffa=86, bua=-10, bfa=6)
    if t < T1 + 1.1 and t > T1: P = E.mix(E.walk(x, t * 7, amp=15), heartp, (t - T1 - 0.8) / 0.3); P.update(fua=E.lerp(38, 24, sorry), ffa=E.lerp(64, 150, sorry))
    elif t <= T1: P = E.pose(**START)
    else: P = E.mix(heartp, offer, give)
    face = dict(brow=-0.6 + 0.6 * done, mouth=-0.4 + 0.3 * give + 1.0 * E.ease((t - T2 - 1.6) / 0.6), lx=9, ly=4 * sorry * (1 - give),
                eyes="closed" if (T1 + 1.2 < t < T2) else ("happy" if done > 0.5 else "open"))
    J = E.joints(P); OJ0 = E.joints(OP)
    OW = (2 * ox - OJ0["bha"][0], OJ0["bha"][1]) if turned else OJ0["bha"]
    grey, green = (0.62, 0.50, 0.40), (0.18, 0.66, 0.38)
    col = tuple(grey[i] + (green[i] - grey[i]) * done for i in range(3))
    mx, my = thread(cr, J["bha"], OW, col, 58 + 30 * near, fray=0.75 * (1 - E.ease((t - tb + 0.3) / 0.3)), bow=E.pop(t, tb, 0.4), t=t)
    OJ = draw(cr, E, OP, oface, turned, head_fill=E.HEAD_WARM)
    fl = E.pop(t, T2 + 0.3, 0.4)
    if fl > 0: flower(cr, J["fha"][0] + 6, J["fha"][1] - 8, fl, t)
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    if T1 + 1.2 < t < T2 + 0.2:                              # the apology: small soft bubble with a heart
        s = E.pop(t, T1 + 1.2) * (1 - E.ease((t - T2 + 0.2) / 0.4)); bx, by = J["head"][0] + 104, J["head"][1] + 34
        if s > 0.02:
            cr.save(); cr.translate(bx, by); cr.scale(s, s)
            cr.move_to(-40, 18); cr.line_to(-62, 40); cr.line_to(-22, 34); cr.close_path(); cr.arc(0, 0, 44, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill(); cr.restore()
            E.heart(cr, bx, by + 2, 20 * s, 1, col=(0.22, 0.68, 0.40))
    if done > 0:
        for i in range(5):
            u = ((t - tb) * 0.45 + i / 5) % 1
            E.heart(cr, mx + (i - 2) * 46 + 14 * math.sin(t * 2 + i), my - 60 - 250 * u, 11 + 9 * math.sin(math.pi * u), math.sin(math.pi * u), col=(0.92, 0.36, 0.42))
    E.leaves(cr, t); E.birds(cr, t)

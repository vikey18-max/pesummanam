"""When just one flaw shows (thinking pattern, 13:00 slot, 2 Jan 2027). The pattern: seeing only the one thing that is
wrong and filtering out everything that is right.
Same start: a person stands, hand on the chin, in front of a shelf with five clay pots he has made. Four are fine,
the first one came out lopsided with a crack.
Top: leans in and points at the flawed pot; his view narrows like a tunnel until only that pot is lit, the good pots
sink into the dark, the flawed one looms larger and he ends sitting on the ground, hugging his knees, staring at it.
Bottom: notices the good ones too (counts them with a pointing hand, a star lights over each), then walks up and
reshapes the flawed pot with both hands until it stands straight; it gets a green tick badge and he cheers.
Props of its own: shelf with five clay pots (both), the closing tunnel of darkness and red alarm marks (top),
counting stars, flying clay crumbs and the green tick badge (bottom).
"""
import math

TITLE = "ஒரே ஒரு குறை தெரியும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("குறையை ", RED), ("மட்டுமே பார்க்கிறார்", WHITE)], [("மற்றதை ", WHITE), ("மறந்துவிடுகிறார்", RED)]]
BOT = [[("நல்லதையும் ", GREEN), ("கவனிக்கிறார்", WHITE)], [("குறையைச் ", WHITE), ("சரி செய்கிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1103)

PX = 340                                # where the person stands
SY = 520                                # top of the shelf
POTS = [600, 695, 790, 885, 980]        # the first pot is the flawed one
INK = (0.07, 0.07, 0.09)
TAU = 2 * math.pi


def shelf(cr, dark):
    col = (0.10, 0.13, 0.18) if dark else (0.50, 0.36, 0.23); top = (0.20, 0.25, 0.33) if dark else (0.66, 0.49, 0.32)
    cr.set_source_rgb(*col)
    for x in (556, 1012): cr.rectangle(x, SY, 14, 740 - SY); cr.fill()
    cr.rectangle(556, 640, 470, 10); cr.fill()
    cr.rectangle(536, SY, 510, 16); cr.set_source_rgb(*top); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()


def pot_path(cr, kind):
    if kind == 0:   # vase
        cr.move_to(-16, 0); cr.curve_to(-48, -14, -44, -54, -18, -68); cr.line_to(-23, -84); cr.line_to(23, -84); cr.line_to(18, -68); cr.curve_to(44, -54, 48, -14, 16, 0)
    else:           # round jar
        cr.move_to(-20, 0); cr.curve_to(-52, -10, -50, -58, -24, -64); cr.line_to(-28, -74); cr.line_to(28, -74); cr.line_to(24, -64); cr.curve_to(50, -58, 52, -10, 20, 0)
    cr.close_path()


def pot(cr, E, x, dark, kind=0, flaw=0.0, dim=0.0, s=1.0, rot=0.0):
    clay = (0.56, 0.42, 0.40) if dark else (0.88, 0.50, 0.30); band = (0.70, 0.58, 0.54) if dark else (0.99, 0.80, 0.52)
    k = 1 - 0.78 * dim; clay = [v * k for v in clay]; band = [v * k for v in band]
    cr.save(); cr.translate(x, SY); cr.scale(s, s); cr.rotate(rot); cr.set_line_join(1); cr.set_line_cap(1)
    cr.transform(E.cairo.Matrix(1, 0, -0.30 * flaw, 1, 0, 0))     # the flawed pot leans over
    pot_path(cr, kind); cr.set_source_rgb(*clay); cr.fill()
    cr.save(); pot_path(cr, kind); cr.clip(); cr.set_source_rgb(*band); cr.rectangle(-60, -46, 120, 9); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.16 * k); cr.rectangle(-60, -90, 34, 100); cr.fill(); cr.restore()
    pot_path(cr, kind); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    if flaw > 0.03:   # the crack
        cr.set_source_rgba(0.42, 0.10, 0.10, min(1, flaw * 1.4)); cr.set_line_width(4.5)
        cr.move_to(8, -82); cr.line_to(-3, -64); cr.line_to(9, -50); cr.line_to(-2, -34); cr.line_to(6, -22); cr.stroke()
    cr.restore()


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def think(E):   # the shared starting pose: hand on the chin, looking at the shelf
    return E.pose(x=PX, fua=25, ffa=178, nod=-2, torso=-2)


def with_hip(E, P):   # give a standing pose an explicit hip height so it can blend into a sitting pose
    P = dict(P); P["hipy"] = (E.GYL - E.joints(P)["hip"][1]) / E.KF; return P


def top(cr, t, E):   # looks only at the flaw, then forgets everything else
    ts = t - T2; low = E.ease((t - T1) / 0.8); gone = E.ease(ts / 1.0); sit = E.ease((ts - 0.5) / 0.9)
    E.lamp(cr, on=0.8 * (1 - 0.8 * low), x=90)
    shelf(cr, True)
    for i, x in enumerate(POTS[1:]): pot(cr, E, x, True, kind=(i + 1) % 2, dim=0.45 * low + 0.55 * gone)
    fx, fy = POTS[0], SY - 42
    if low > 0:   # tunnel vision: the dark closes in around the one flaw
        r = E.lerp(E.lerp(640, 165, low), 128, gone); a = 0.42 * low + 0.28 * gone
        for k in range(4):
            cr.rectangle(0, 0, 1080, 742); cr.new_sub_path(); cr.arc(fx, fy, r + k * 16, 0, TAU)
            cr.set_fill_rule(E.cairo.FILL_RULE_EVEN_ODD); cr.set_source_rgba(0.02, 0.03, 0.05, 1 - (1 - a) ** 0.25); cr.fill()
        cr.set_fill_rule(E.cairo.FILL_RULE_WINDING)
        g = E.cairo.RadialGradient(fx, fy, 20, fx, fy, r); g.add_color_stop_rgba(0, 1, 0.80, 0.70, 0.20 * low); g.add_color_stop_rgba(1, 1, 0.80, 0.70, 0); cr.set_source(g); cr.arc(fx, fy, r, 0, TAU); cr.fill()
    pot(cr, E, POTS[0], True, kind=0, flaw=1, s=1 + 0.30 * gone, rot=0.02 * math.sin(t * 2.2) * gone)
    m = E.pop(t, T1 + 0.5)
    if m > 0:   # red alarm marks around the flaw
        cr.set_line_cap(1); cr.set_line_width(6)
        for i in range(7):
            a = -math.pi * (0.08 + i * 0.14); p = 0.5 + 0.5 * math.sin(t * 7 - i * 0.5); r0 = (74 + 26 * gone) * m
            cr.set_source_rgba(0.92, 0.28, 0.25, 0.45 + 0.5 * p); cr.move_to(fx + r0 * math.cos(a), fy - 6 + r0 * math.sin(a)); cr.line_to(fx + (r0 + 16 + 8 * p) * math.cos(a), fy - 6 + (r0 + 16 + 8 * p) * math.sin(a)); cr.stroke()
    point = with_hip(E, E.pose(x=PX + 24, fua=78, ffa=86, torso=-10, nod=-5))
    start = with_hip(E, think(E))
    down = E.pose(x=PX + 50, hipy=37, torso=-18, nod=-10, fth=122, fsh=18, bth=112, bsh=12, fua=58, ffa=104, bua=50, bfa=98)
    P = E.mix(E.mix(start, point, low), down, sit)
    face = dict(brow=-0.2 - 0.8 * low, mouth=-0.1 - 0.8 * low, lx=9, ly=1 + 3 * sit, eyes="open")
    draw(cr, E, P, face, False, head_fill=E.HEAD_DARK, rim=E.RIM)
    E.rain(cr, t)


def bottom(cr, t, E):   # notices the good ones too, then fixes the flaw
    tg = t - T2; see = E.ease((t - T1) / 0.6); go = E.ease((tg - 0.1) / 0.9); fix = E.ease((tg - 1.3) / 1.3); done = E.ease((tg - 2.8) / 0.4)
    E.rays(cr, t, E.ease(tg / 1.5))
    shelf(cr, False)
    for i, x in enumerate(POTS[1:]):   # a star lights over every good pot as he counts it
        c = E.pop(t, T1 + 0.45 + i * 0.62)
        if c > 0:
            g = E.cairo.RadialGradient(x, SY - 44, 10, x, SY - 44, 92); g.add_color_stop_rgba(0, 0.62, 1, 0.66, 0.55); g.add_color_stop_rgba(1, 0.62, 1, 0.66, 0); cr.set_source(g); cr.arc(x, SY - 44, 92, 0, TAU); cr.fill()
        pot(cr, E, x, False, kind=(i + 1) % 2)
        E.star(cr, x, SY - 124 - 5 * math.sin(t * 4 + i), 20 * c, (1.0, 0.78, 0.20), 1.0, 0.2 * math.sin(t * 3 + i))
    working = 0 < fix < 1
    if done > 0:
        g = E.cairo.RadialGradient(POTS[0], SY - 44, 10, POTS[0], SY - 44, 110); g.add_color_stop_rgba(0, 0.62, 1, 0.66, 0.6 * done); g.add_color_stop_rgba(1, 0.62, 1, 0.66, 0); cr.set_source(g); cr.arc(POTS[0], SY - 44, 110, 0, TAU); cr.fill()
    pot(cr, E, POTS[0], False, kind=0, flaw=1 - fix, rot=0.05 * math.sin(t * 16) * working)
    count = E.pose(x=PX, fua=98, ffa=104 + 9 * math.sin((t - T1 - 0.45) / 0.62 * TAU), bua=-10, bfa=-2, nod=2, torso=0)
    x = E.lerp(PX, 488, go)
    walking = E.walk(x, t * 7, amp=20); walking.update(fua=70, ffa=90)
    mend = E.pose(x=488, fua=88 + 3 * math.sin(t * 16) * working, ffa=92, bua=78, bfa=96 - 4 * math.sin(t * 16) * working, nod=-4, torso=-3)
    cheer = E.pose(x=478, fua=138, ffa=168, bua=-138, bfa=-168, nod=3, torso=0, lift=13 * abs(math.sin(t * 6.5)) * done)
    if tg <= 0: P = E.mix(think(E), count, see)
    else: P = E.mix(E.mix(E.mix(count, walking, tg / 0.3), mend, (tg - 0.95) / 0.35), cheer, (tg - 2.8) / 0.4)
    if 0 < tg < 2.8: P.pop("lift", None)
    mood = E.clamp(0.55 * see + 0.45 * done)
    face = dict(brow=-0.2 + 0.25 * mood, mouth=-0.1 + 1.1 * mood, lx=9, ly=1, eyes="happy" if done > 0.5 else "open")
    draw(cr, E, P, face, False, head_fill=E.HEAD_WARM)
    if working:   # clay crumbs fly while he reshapes it
        for i in range(6):
            u = ((tg - 1.3) * 1.6 + i / 6) % 1; a = -0.4 - i * 0.45
            cr.arc(POTS[0] + (40 + 70 * u) * math.cos(a), SY - 50 + (40 + 70 * u) * math.sin(a) + 60 * u * u, 6 * (1 - u), 0, TAU); cr.set_source_rgba(0.80, 0.45, 0.28, 1 - u); cr.fill()
    b = E.pop(t, T2 + 2.75)
    if b > 0:   # the green tick badge
        bx, by = POTS[0], SY - 136
        cr.arc(bx, by, 28 * b, 0, TAU); cr.set_source_rgb(0.16, 0.64, 0.36); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(7 * b); cr.set_line_cap(1); cr.set_line_join(1); cr.move_to(bx - 13 * b, by + 1); cr.line_to(bx - 3 * b, by + 11 * b); cr.line_to(bx + 14 * b, by - 11 * b); cr.stroke()
        E.sparkles(cr, bx, by, tg - 2.75, n=6)
    E.leaves(cr, t); E.birds(cr, t)

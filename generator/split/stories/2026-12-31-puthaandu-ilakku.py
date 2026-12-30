"""When setting New Year goals (self-development, 07:00 slot, 31 Dec 2026).
Same start: a person stands at an easel board headed "2027", pencil raised, about to write the goals for the year.
Top: fills the whole board with a long list, then more and more list sheets pile up in the air around him; overwhelmed,
he drops the pencil, turns away and sits on the ground hugging his knees.
Bottom: writes one single line, circles it in green (a star pops), then turns and walks off to begin today: green footprints
light up behind him, a "1" badge marks the first step and he ends with a fist in the air.
Props of its own: the easel board and the pencil (both), the endless list and the floating list sheets (top),
the green circle, the footprints and the first-step badge (bottom).
"""
import math

TITLE = "புத்தாண்டு இலக்கு வைக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("நூறு ", RED), ("இலக்குகளை எழுதுகிறார்", WHITE)], [("மலைத்துப்போய் ", RED), ("அமர்கிறார்", WHITE)]]
BOT = [[("ஒரே ", GREEN), ("இலக்கைத் தேர்ந்தெடுக்கிறார்", WHITE)], [("இன்றே ", GREEN), ("முதல் அடி வைக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1096)

BX0, BX1, BY0, BY1 = 300, 540, 285, 610      # the board
FX = 665                                     # where the figure stands to write
_lab = {}


def label(cr, E, txt, size, col, x, y, a=1.0):
    key = (txt, size, col)
    if key not in _lab: _lab[key] = E.text_surface([(txt, col)], size, shadow=0)[0]
    cr.set_source_surface(_lab[key], x - 540, y - size * 0.98); cr.paint_with_alpha(a)


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def mixh(E, A, B, u):
    """E.mix that also blends the hip height between a standing and a sitting pose."""
    A, B = dict(A), dict(B)
    for P in (A, B):
        if "hipy" not in P: P["hipy"] = (E.GYL - E.joints(P)["hip"][1]) / E.KF
    return E.mix(A, B, u)


def board(cr, E, dark):
    cr.set_line_cap(1); cr.set_source_rgb(*((0.06, 0.08, 0.11) if dark else (0.45, 0.32, 0.20))); cr.set_line_width(12)
    for x0, x1 in ((BX0 + 40, BX0 + 6), (BX1 - 40, BX1 - 6)): cr.move_to(x0, BY1 - 10); cr.line_to(x1, 740); cr.stroke()
    cr.rectangle(BX0, BY0, BX1 - BX0, BY1 - BY0); cr.set_source_rgb(*((0.82, 0.86, 0.92) if dark else (1.0, 0.99, 0.94))); cr.fill_preserve()
    cr.set_source_rgb(*((0.42, 0.50, 0.63) if dark else (0.45, 0.32, 0.20))); cr.set_line_width(8); cr.stroke()
    label(cr, E, "2027", 46, (46, 60, 92) if dark else (196, 112, 30), (BX0 + BX1) / 2, BY0 + 40)
    cr.set_source_rgb(*((0.42, 0.50, 0.63) if dark else (0.90, 0.62, 0.24))); cr.set_line_width(4); cr.move_to(BX0 + 60, BY0 + 68); cr.line_to(BX1 - 60, BY0 + 68); cr.stroke()


def pencil(cr, x, y, ang, dark):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.set_line_cap(1)
    cr.set_source_rgb(*((0.93, 0.76, 0.30) if not dark else (0.80, 0.70, 0.42))); cr.set_line_width(9); cr.move_to(-8, 0); cr.line_to(34, 0); cr.stroke()
    cr.set_source_rgb(0.15, 0.15, 0.18); cr.move_to(-8, -4.5); cr.line_to(-22, 0); cr.line_to(-8, 4.5); cr.close_path(); cr.fill()
    cr.restore()


def sheet(cr, x, y, rot, s, a):
    """A small to-do sheet full of lines."""
    if s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-46, -60, 92, 120); cr.set_source_rgba(0.86, 0.89, 0.94, a); cr.fill_preserve(); cr.set_source_rgba(0.36, 0.44, 0.58, a); cr.set_line_width(4); cr.stroke()
    cr.set_line_cap(1); cr.set_line_width(5)
    for i in range(5):
        cr.set_source_rgba(*((0.82, 0.30, 0.28) if i % 2 == 0 else (0.38, 0.44, 0.56)), a)
        cr.rectangle(-36, -47 + i * 21, 9, 9); cr.fill(); cr.move_to(-18, -42 + i * 21); cr.line_to(14 + 20 * ((i * 7) % 3) / 2, -42 + i * 21); cr.stroke()
    cr.restore()


def ready(E):
    return E.pose(x=FX, fua=58, ffa=122, bua=8, bfa=24, nod=-3, torso=-2)


def writing(E, t, speed, x=FX):
    return E.pose(x=x, fua=96, ffa=104 + 7 * math.sin(t * speed), bua=8, bfa=24, nod=2, torso=-4)


SHEETS = [(232, 330, -0.18), (800, 300, 0.14), (420, 205, 0.06), (858, 392, -0.12), (226, 520, 0.12), (640, 215, -0.16), (960, 300, 0.2)]


def top(cr, t, E):   # writes an endless list, then sits down overwhelmed
    ts = t - T2
    E.lamp(cr, on=0.7 - 0.45 * E.ease((ts - 1.0) / 1.5), x=930)
    board(cr, E, True)
    cr.set_line_cap(1)
    for i in range(10):                       # the board fills up line after line
        u = E.clamp((t - T1 - 0.1 - i * 0.15) / 0.14)
        if u <= 0: continue
        y = BY0 + 92 + i * 23; col = (0.80, 0.26, 0.25) if i % 3 != 1 else (0.30, 0.36, 0.48)
        cr.set_source_rgb(*col); cr.rectangle(BX0 + 20, y - 5, 10, 10); cr.fill()
        cr.set_line_width(5.5); cr.move_to(BX0 + 42, y); cr.line_to(BX0 + 42 + (BX1 - BX0 - 66) * (0.62 + 0.38 * ((i * 5) % 4) / 3) * u, y); cr.stroke()
    sink = E.ease((ts - 0.2) / 1.2)
    for i, (sx, sy, rot) in enumerate(SHEETS):     # and still more lists pile up around him
        s = E.pop(t, T1 + 1.3 + i * 0.3)
        sheet(cr, sx + 5 * math.sin(t * 1.7 + i), sy + 8 * math.sin(t * 2.3 + i * 1.3) + 34 * sink, rot + 0.05 * math.sin(t * 2 + i) + 0.10 * sink * (1 if i % 2 else -1), s, 1.0)
    fr = E.ease((t - T1) / 0.4); worry = E.clamp((t - T1) / 2.8)
    wr = writing(E, t, 19, FX + 5 * math.sin(t * 6) * fr)
    if ts <= 0:
        P = E.mix(ready(E), wr, fr); flip = True
        face = dict(brow=-0.15 - 0.8 * worry, mouth=0.05 - 0.75 * worry, lx=8, ly=0, eyes="open")
    else:
        back = E.pose(x=FX + 40, torso=3, nod=-12, fua=10, ffa=18, bua=-8, bfa=6)
        sit = E.pose(x=FX + 70, hipy=9, torso=-9, nod=-17, fth=140, fsh=20, bth=132, bsh=24, fua=50, ffa=72, bua=42, bfa=66)
        P = mixh(E, mixh(E, wr, back, ts / 0.5), sit, (ts - 0.55) / 0.9); flip = ts < 0.32
        low = E.ease((ts - 0.7) / 1.0)
        face = dict(brow=-1.0, mouth=-0.75 - 0.2 * low, lx=8, ly=3 + 6 * low, eyes="closed" if ts > 1.5 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    hx, hy = J["fha"]
    if ts <= 0.1: pencil(cr, hx - 6, hy, 0.25 + 0.1 * math.sin(t * 19) * fr, True)
    else:
        d = E.clamp((ts - 0.1) / 0.55); pencil(cr, E.lerp(558, 590, d), E.lerp(470, 731, d * d), 0.25 + 2.9 * d, True)
    E.rain(cr, t)


def bottom(cr, t, E):   # chooses one goal, then takes the first step today
    tg = t - T2
    done = E.ease((tg - 2.5) / 0.4)
    E.rays(cr, t, E.ease(tg / 1.5))
    board(cr, E, False)
    ly = BY0 + 150; cr.set_line_cap(1)
    u = E.clamp((t - T1 - 0.15) / 0.55)
    if u > 0:                                  # the one goal
        cr.set_source_rgb(0.22, 0.24, 0.30); cr.set_line_width(9); cr.move_to(BX0 + 52, ly); cr.line_to(BX0 + 52 + (BX1 - BX0 - 104) * u, ly); cr.stroke()
    c = E.clamp((t - T1 - 0.95) / 0.8)
    if c > 0:                                  # circled in green
        cr.save(); cr.translate((BX0 + BX1) / 2, ly); cr.scale(1, 0.36); cr.new_path(); cr.arc(0, 0, 100, -2.2, -2.2 + 2 * math.pi * 1.04 * c); cr.restore()
        cr.set_source_rgb(0.16, 0.66, 0.36); cr.set_line_width(8); cr.stroke()
    E.star(cr, (BX0 + BX1) / 2, ly + 120, 46 * E.pop(t, T1 + 1.9), (1.0, 0.80, 0.22), 1.0, 0.1 * math.sin(t * 3))
    x = E.lerp(FX, 905, E.ease((tg - 0.3) / 2.2))
    for i, px in enumerate((725, 790, 855)):   # green footprints light up behind him
        a = E.ease((x - px - 22) / 30)
        if a > 0:
            g = E.cairo.RadialGradient(px, 748, 4, px, 748, 60); g.add_color_stop_rgba(0, 0.45, 1, 0.6, 0.55 * a); g.add_color_stop_rgba(1, 0.45, 1, 0.6, 0); cr.set_source(g); cr.arc(px, 748, 60, 0, 2 * math.pi); cr.fill()
            cr.save(); cr.translate(px, 750); cr.scale(1, 0.36); cr.arc(0, 0, 24, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0.14, 0.62, 0.34, a); cr.fill()
    w1 = E.ease((t - T1) / 0.4)
    mood = E.clamp(0.45 * E.ease((t - T1 - 1.0) / 0.8) + 0.6 * E.ease(tg / 0.8))
    if tg <= 0:
        wr = writing(E, t, 11 if t < T1 + 1.8 else 0)
        calm = E.pose(x=FX, fua=40, ffa=120, bua=8, bfa=24, nod=3, torso=0)
        P = E.mix(E.mix(ready(E), wr, w1), calm, (t - T1 - 1.9) / 0.5); flip = True
    else:
        calm = E.pose(x=FX, fua=40, ffa=120, bua=8, bfa=24, nod=3, torso=0)
        walking = E.walk(x, t * 7, amp=22)
        cheer = E.pose(x=x, fua=124, ffa=160, bua=-22, bfa=-34, nod=4, torso=1, lift=13 * abs(math.sin((tg - 2.5) * 6.5)) * (tg > 2.6))
        P = E.mix(calm, walking, tg / 0.4) if tg < 2.4 else E.mix(walking, cheer, (tg - 2.4) / 0.4); flip = tg < 0.2
        if tg < 2.6: P.pop("lift", None)
    face = dict(brow=-0.15 + 0.2 * mood, mouth=0.05 + 0.95 * mood, lx=8, ly=0, eyes="happy" if done > 0.5 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_WARM)
    hx, hy = J["fha"]
    if tg < 0.15: pencil(cr, hx - 6, hy, 0.25, False)
    b = E.pop(t, T2 + 1.25)                    # the first step is marked "1"
    if b > 0:
        cr.set_source_rgb(1, 1, 1); cr.arc(725, 672, 34 * b, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(0.16, 0.66, 0.36); cr.set_line_width(6); cr.stroke()
        if b > 0.9: label(cr, E, "1", 44, (36, 160, 90), 725, 672)
    if done > 0: E.sparkles(cr, J["fha"][0], J["fha"][1] - 30, tg - 2.5, n=7)
    E.leaves(cr, t); E.birds(cr, t)

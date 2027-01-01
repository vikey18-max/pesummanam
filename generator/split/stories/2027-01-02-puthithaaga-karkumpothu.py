"""When learning something new (self-development, 07:00 slot, 2 Jan 2027).
Same start: a person sits on a stool with a guitar, a music stand in front, and plays clumsily: wobbly notes come out.
Top: says "this will never come to me" (hand on the forehead, red broken notes hang in the air), then lets the guitar
slide to the wet ground, the sheet falls off the stand, the broken notes drop and he sits slumped with his eyes closed.
Bottom: slows down and practises (a metronome ticks, notes come out one at a time and turn green), then the notes climb
like a staircase up to a star, the sheet gets a green tick and he plays on with a happy face.
Props of its own: guitar, stool and music stand with a sheet (both), red broken notes, fallen guitar and fallen sheet (top),
metronome, staircase of green notes and the star on top (bottom).
"""
import math

TITLE = "புதிதாக ஒன்றைக் கற்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("எனக்கு ", WHITE), ("வராது ", RED), ("என்கிறார்", WHITE)], [("பாதியில் ", WHITE), ("விட்டுவிடுகிறார்", RED)]]
BOT = [[("மெதுவாகப் ", WHITE), ("பயிற்சி ", GREEN), ("செய்கிறார்", WHITE)], [("தினமும் ", WHITE), ("முன்னேறுகிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1102)

GX, SX = 540, 870                      # the player, the music stand
INK = (0.07, 0.07, 0.09)
TAU = 2 * math.pi


def seat(E, **kw):   # sitting on the stool, playing
    P = E.pose(x=GX, hipy=84, torso=-6, nod=-8, fth=84, fsh=2, bth=76, bsh=-4, fua=-20, ffa=80, bua=80, bfa=100); P.update(kw); return P


def guitar(cr, x, y, ang, dark):
    """Body centre at (x, y); the neck points along +x before rotation."""
    wood = (0.56, 0.44, 0.40) if dark else (0.92, 0.60, 0.26); neck = (0.30, 0.25, 0.26) if dark else (0.46, 0.29, 0.17)
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.set_line_cap(1); cr.set_line_join(1)
    for x0, y0, w, h in ((56, -9, 146, 18), (198, -15, 32, 30)):
        cr.rectangle(x0, y0, w, h); cr.set_source_rgb(*neck); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    for cx, r in ((-8, 46), (44, 35)): cr.new_sub_path(); cr.arc(cx, 0, r, 0, TAU)
    cr.set_source_rgb(*INK); cr.set_line_width(10); cr.stroke()
    for cx, r in ((-8, 46), (44, 35)): cr.new_sub_path(); cr.arc(cx, 0, r, 0, TAU)
    cr.set_source_rgb(*wood); cr.fill()
    cr.arc(22, 0, 14, 0, TAU); cr.set_source_rgb(0.16, 0.12, 0.12); cr.fill()
    cr.rectangle(-30, -13, 8, 26); cr.set_source_rgb(*neck); cr.fill()
    cr.set_source_rgba(0.96, 0.95, 0.88, 0.85); cr.set_line_width(1.8)
    for dy in (-5, 0, 5): cr.move_to(-26, dy); cr.line_to(214, dy); cr.stroke()
    for i in range(2):
        for sy in (-19, 19): cr.arc(207 + i * 14, sy, 4.5, 0, TAU); cr.set_source_rgb(0.80, 0.80, 0.78); cr.fill()
    cr.restore()


def note(cr, x, y, s, col, a=1.0, broken=0.0, rot=0.0):
    if a <= 0.01 or s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s); cr.set_source_rgba(*col, a); cr.set_line_cap(1); cr.set_line_join(1)
    cr.save(); cr.rotate(-0.35); cr.scale(1, 0.75); cr.arc(0, 0, 15, 0, TAU); cr.restore(); cr.fill()
    cr.set_line_width(5.5)
    if broken <= 0.02:
        cr.move_to(13, -4); cr.line_to(13, -58); cr.line_to(36, -44); cr.stroke()
    else:   # the stem is snapped and the top hangs askew
        o = 12 * broken
        cr.move_to(13, -4); cr.line_to(13, -24); cr.stroke()
        cr.move_to(15 + o, -32 - o * 0.3); cr.line_to(22 + 2 * o, -58); cr.line_to(46 + 2 * o, -40); cr.stroke()
    cr.restore()


def sheet(cr, x, y, rot, dark, tick=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.set_line_cap(1); cr.set_line_join(1)
    cr.rectangle(-46, -34, 92, 68); cr.set_source_rgb(*((0.80, 0.84, 0.90) if dark else (1.0, 0.99, 0.95))); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3.5); cr.stroke()
    cr.set_source_rgba(0.25, 0.28, 0.36, 0.8); cr.set_line_width(2)
    for i in range(4): cr.move_to(-36, -20 + i * 13); cr.line_to(36, -20 + i * 13); cr.stroke()
    for i, (dx, dy) in enumerate(((-24, -14), (-6, -1), (12, -20), (26, 6))): cr.arc(dx, dy, 4.5, 0, TAU); cr.fill()
    if tick > 0:
        cr.set_source_rgba(0.14, 0.62, 0.34, min(1, tick)); cr.set_line_width(10); cr.move_to(-20, 0); cr.line_to(-5, 16); cr.line_to(24, -20); cr.stroke()
    cr.restore()


def stand(cr, dark, drop=0.0, tick=0.0):
    col = (0.06, 0.08, 0.11) if dark else (0.36, 0.27, 0.20)
    cr.set_line_cap(1); cr.set_source_rgb(*col); cr.set_line_width(9)
    cr.move_to(SX, 700); cr.line_to(SX, 500); cr.stroke()
    for dx in (-44, 0, 44): cr.move_to(SX, 690); cr.line_to(SX + dx, 738); cr.stroke()
    cr.save(); cr.translate(SX, 468); cr.rotate(-0.10)
    cr.rectangle(-62, -44, 124, 88); cr.set_source_rgb(*((0.16, 0.20, 0.27) if dark else (0.58, 0.44, 0.30))); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.rectangle(-68, 40, 136, 10); cr.set_source_rgb(*col); cr.fill()
    cr.restore()
    d = drop * drop
    sheet(cr, SX + 50 * drop, 466 + (722 - 466) * d, -0.10 + 1.45 * drop, dark, tick)


def metronome(cr, t, s, ph):
    if s <= 0.02: return
    cr.save(); cr.translate(1004, 738); cr.scale(s, s); cr.set_line_cap(1); cr.set_line_join(1)
    cr.move_to(-40, 0); cr.line_to(-18, -112); cr.line_to(18, -112); cr.line_to(40, 0); cr.close_path()
    cr.set_source_rgb(0.62, 0.40, 0.24); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.move_to(-22, -18); cr.line_to(-12, -96); cr.line_to(12, -96); cr.line_to(22, -18); cr.close_path(); cr.set_source_rgb(0.98, 0.93, 0.80); cr.fill()
    a = 0.42 * math.sin(ph); cr.save(); cr.translate(0, -20); cr.rotate(a)
    cr.set_source_rgb(*INK); cr.set_line_width(4.5); cr.move_to(0, 0); cr.line_to(0, -104); cr.stroke()
    cr.rectangle(-8, -74, 16, 14); cr.set_source_rgb(0.86, 0.30, 0.26); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
    cr.restore(); cr.restore()


def early_notes(cr, t, col):   # the clumsy first tries: wobbly notes that drift off (the same in both halves)
    for i in range(5):
        u = (t - 0.25 - i * 0.55) / 2.1
        if 0 < u < 1:
            note(cr, GX + 100 + 330 * u, 520 - 190 * math.sin(min(1, u * 1.3) * math.pi / 2) + 16 * math.sin(u * 10 + i * 2), 0.95, col, math.sin(math.pi * u) ** 0.6, rot=0.45 * math.sin(t * 9 + i * 1.7))
    for i in range(3):   # "twang" marks by the neck
        k = (t * 2.2 + i / 3) % 1
        if t < T1 + 0.2:
            x, y = GX + 150 + 26 * i, 500 - 40 * i - 26 * k; cr.set_source_rgba(*col, (1 - k) * 0.9 * min(1, (T1 + 0.2 - t) * 4)); cr.set_line_width(4); cr.set_line_cap(1); cr.set_line_join(1)
            cr.move_to(x, y); cr.line_to(x + 9, y - 9); cr.line_to(x, y - 18); cr.line_to(x + 9, y - 27); cr.stroke()


def front_arm(cr, E, J):
    cr.set_line_cap(1); cr.set_line_join(1); cr.set_source_rgb(0.05, 0.05, 0.07); E.path(cr, [J["sh"], J["fel"], J["fha"]], 10 * E.KF)


def top(cr, t, E):   # "this will never come to me", then gives up half way
    ts = t - T2; low = E.ease((t - T1) / 0.6); quit = E.ease((ts - 0.2) / 0.9)
    E.lamp(cr, on=0.8, x=150)
    E.block(cr, 480, 600)
    stand(cr, True, drop=E.clamp((ts - 1.0) / 0.7))
    play = seat(E, ffa=80 + 12 * math.sin(10 * min(t, T1)) * (1 - low))
    doubt = seat(E, fua=100, ffa=143, nod=-14, torso=-10)
    slump = seat(E, torso=-22, nod=-15, fua=22, ffa=52, bua=14, bfa=46)
    J = E.joints(E.mix(E.mix(play, doubt, (t - T1) / 0.5), slump, (ts - 0.1) / 0.8))
    face = dict(brow=-0.3 - 0.7 * low, mouth=-0.15 - 0.75 * low, lx=8, ly=4 + 5 * low, eyes="closed" if ts > 1.7 else "open")
    early_notes(cr, t, (0.70, 0.76, 0.86))
    spots = ((690, 400, 410), (770, 318, 330), (960, 392, 1004), (1010, 300, 1058))
    for i, (nx, ny, gx) in enumerate(spots):   # the red broken notes, which later drop to the ground
        s = E.pop(t, T1 + 0.25 + i * 0.3); f = E.clamp((ts - 0.35 - i * 0.12) / 0.6); f2 = f * f
        note(cr, E.lerp(nx, gx, f), E.lerp(ny + 8 * math.sin(t * 3 + i), 704, f2), 1.15 * s, (0.90, 0.30, 0.27), 1 - 0.4 * f, broken=1, rot=0.2 * math.sin(t * 2 + i) * (1 - f) + 1.3 * f * (1 if i % 2 else -1))
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    hx, hy = J["hip"]
    guitar(cr, E.lerp(hx + 30, 716, quit), E.lerp(hy - 52, 700, quit * quit), E.lerp(-0.61, 0.05, quit), True)
    if quit < 0.25: front_arm(cr, E, J)
    E.rain(cr, t)


def bottom(cr, t, E):   # practises slowly, then gets better every day
    tg = t - T2; calm = E.ease((t - T1) / 0.6); flow = E.ease(tg / 0.8); fin = E.ease((tg - 3.4) / 0.4)
    E.rays(cr, t, E.ease(tg / 1.5))
    E.block(cr, 480, 600, dark=False)
    stand(cr, False, tick=E.pop(t, T2 + 2.9))
    ph = 10 * min(t, T1) + 4 * min(max(t - T1, 0), T2 - T1) + 7.5 * max(tg, 0)
    metronome(cr, t, E.pop(t, T1 + 0.2), ph / 2)
    play = seat(E, ffa=80 + 12 * math.sin(ph), nod=-8 + 9 * flow + 3 * math.sin(ph) * flow, torso=-6 + 5 * flow)
    J = E.joints(play)
    face = dict(brow=-0.3 + 0.35 * calm, mouth=-0.15 + 0.5 * calm + 0.65 * flow, lx=8, ly=4 - 4 * flow, eyes="happy" if tg > 1.3 else "open")
    early_notes(cr, t, (0.42, 0.33, 0.24))
    for i in range(3):   # one note at a time, each a little greener
        u = (t - T1 - 0.5 - i * 1.0) / 1.7
        if 0 < u < 1:
            g = i / 2; col = (0.80 - 0.66 * g, 0.55 + 0.07 * g, 0.18 + 0.16 * g)
            note(cr, 705 + 60 * i, 440 - 110 * u, 1.05, col, math.sin(math.pi * u) ** 0.5)
    for i in range(5):   # the staircase of notes
        s = E.pop(t, T2 + 0.35 + i * 0.45)
        if s > 0:
            x, y = 712 + 68 * i, 418 - 36 * i
            cr.set_source_rgba(0.16, 0.62, 0.34, 0.9); cr.set_line_width(10); cr.set_line_cap(1); cr.move_to(x - 26 * s, y + 24); cr.line_to(x + 34 * s, y + 24); cr.stroke()
            note(cr, x, y - 4 * abs(math.sin(t * 5 + i)), (0.9 + 0.06 * i) * s, (0.13, 0.56, 0.31), 1.0)
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    hx, hy = J["hip"]
    guitar(cr, hx + 30, hy - 52, -0.61, False)
    front_arm(cr, E, J)
    sp = E.pop(t, T2 + 2.7)
    if sp > 0:
        E.star(cr, 1036, 250, 30 * sp, (1.0, 0.80, 0.22), 1.0, 0.15 * math.sin(t * 3)); E.sparkles(cr, 1036, 250, tg - 2.7, n=6)
    E.leaves(cr, t); E.birds(cr, t)

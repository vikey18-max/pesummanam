"""When speaking in front of a group (thinking pattern, 13:00 slot, 31 Dec 2026).
The pattern: we overestimate how closely others watch and judge us (the spotlight effect); most listeners simply came to listen.
Same start: a person holding a small note card stands at a microphone; a row of listeners sits on the right.
Top: a harsh spotlight narrows on him, big staring eyes with red crosses pop up over the audience; he trembles,
drops the card, backs away from the microphone and hides his face in his hands.
Bottom: he puts a hand on his chest and looks again: the listeners have friendly faces. He speaks calmly with an open hand,
green sound waves travel from the microphone to the listeners, who clap at the end.
Props of its own: the microphone, the note card and the row of listeners (both), the spotlight, staring eyes and shiver marks (top),
the sound waves, small hearts and clap marks (bottom).
"""
import math

TITLE = "கூட்டத்தின் முன் பேசும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("எல்லோரும் ", WHITE), ("குறை ", RED), ("தேடுவதாக நினைக்கிறார்", WHITE)], [("பயந்து ", WHITE), ("பின்வாங்குகிறார்", RED)]]
BOT = [[("கேட்கவே ", GREEN), ("வந்தார்கள் என உணர்கிறார்", WHITE)], [("நிதானமாகப் ", GREEN), ("பேசுகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1097)

PX, MX = 370, 478                   # figure, microphone
SEATS = [(720, 632), (808, 622), (896, 634), (984, 624)]


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def mic(cr, dark):
    col = (0.06, 0.08, 0.11) if dark else (0.32, 0.26, 0.22)
    cr.set_line_cap(1); cr.set_source_rgb(*col); cr.set_line_width(8); cr.move_to(MX, 740); cr.line_to(MX, 528); cr.stroke()
    cr.save(); cr.translate(MX, 742); cr.scale(1, 0.3); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_line_width(7); cr.move_to(MX, 530); cr.line_to(MX - 16, 506); cr.stroke()
    cr.set_source_rgb(*((0.62, 0.70, 0.82) if dark else (0.55, 0.56, 0.60))); cr.arc(MX - 24, 494, 17, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*col); cr.set_line_width(3); cr.arc(MX - 24, 494, 17, 0, 2 * math.pi); cr.stroke()
    cr.move_to(MX - 38, 486); cr.line_to(MX - 10, 486); cr.move_to(MX - 40, 496); cr.line_to(MX - 8, 496); cr.stroke()


def audience(cr, E, dark, t, mood=0.0, clap=0.0):
    """A row of seated listeners facing left. mood 0..1 gives them friendly faces; clap 0..1 makes them clap."""
    for i, (x, y) in enumerate(SEATS):
        y = y - 7 * clap * abs(math.sin(t * 9 + i * 1.3))
        body = (0.07, 0.09, 0.13) if dark else [(0.80, 0.45, 0.32), (0.36, 0.56, 0.66), (0.86, 0.66, 0.30), (0.55, 0.45, 0.68)][i]
        cr.move_to(x - 50, 760); cr.curve_to(x - 50, y + 44, x - 30, y + 34, x, y + 34); cr.curve_to(x + 30, y + 34, x + 50, y + 44, x + 50, 760); cr.close_path()
        cr.set_source_rgb(*body); cr.fill_preserve()
        cr.set_source_rgba(*((0.50, 0.60, 0.74, 0.55) if dark else (0.20, 0.14, 0.10, 0.9))); cr.set_line_width(4); cr.stroke()
        cr.arc(x, y, 32, 0, 2 * math.pi); cr.set_source_rgb(*((0.16, 0.20, 0.27) if dark else (1.0, 0.95, 0.86))); cr.fill_preserve()
        cr.set_source_rgba(*((0.50, 0.60, 0.74, 0.7) if dark else (0.10, 0.08, 0.08, 1))); cr.set_line_width(4.5); cr.stroke()
        if not dark:
            cr.set_source_rgb(0.10, 0.08, 0.08); cr.set_line_cap(1)
            for dx in (-17, 1): cr.arc(x + dx, y - 4, 3.2, 0, 2 * math.pi); cr.fill()
            cr.set_line_width(3.4)
            if mood > 0.08: cr.arc(x - 8, y + 8 - 6 * mood, 10, (0.5 - 0.3 * mood) * math.pi, (0.5 + 0.3 * mood) * math.pi)
            else: cr.move_to(x - 15, y + 12); cr.line_to(x - 1, y + 12)
            cr.stroke()
            if clap > 0.05:                 # clap marks over the shoulder
                k = clap * (0.5 + 0.5 * abs(math.sin(t * 9 + i * 1.3))); cx, cy = x - 44, y + 46
                cr.set_source_rgba(0.95, 0.60, 0.15, k); cr.set_line_width(5)
                for a in (-2.5, -1.9, -1.3): cr.move_to(cx + 14 * math.cos(a), cy + 14 * math.sin(a)); cr.line_to(cx + 30 * math.cos(a), cy + 30 * math.sin(a)); cr.stroke()


def eye(cr, x, y, s, a, look):
    """A big staring eye that looks towards (look) the speaker."""
    if s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-46, 0); cr.curve_to(-22, -34, 22, -34, 46, 0); cr.curve_to(22, 34, -22, 34, -46, 0); cr.close_path()
    cr.set_source_rgba(0.95, 0.96, 1.0, a); cr.fill_preserve(); cr.set_source_rgba(0.86, 0.26, 0.24, a); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgba(0.10, 0.12, 0.18, a); cr.arc(look[0] * 14, look[1] * 8, 15, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, a); cr.arc(look[0] * 14 - 5, look[1] * 8 - 5, 4.5, 0, 2 * math.pi); cr.fill()
    cr.restore()


def card(cr, x, y, rot, dark):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    cr.rectangle(-22, -30, 44, 60); cr.set_source_rgb(*((0.80, 0.84, 0.90) if dark else (1, 0.99, 0.94))); cr.fill_preserve(); cr.set_source_rgb(0.10, 0.10, 0.13); cr.set_line_width(3.5); cr.stroke()
    cr.set_source_rgb(0.40, 0.45, 0.55); cr.set_line_width(3.5); cr.set_line_cap(1)
    for i in range(3): cr.move_to(-13, -14 + i * 13); cr.line_to(13 - 6 * (i == 2), -14 + i * 13); cr.stroke()
    cr.restore()


def stand(E):
    return E.pose(x=PX, fua=42, ffa=112, bua=4, bfa=18, nod=0, torso=-2)


EYES = [(650, 330), (790, 280), (930, 330), (720, 450), (880, 460), (1010, 430)]


def top(cr, t, E):   # believes everyone is hunting for faults, then backs away
    ts = t - T2; fear = E.ease((t - T1) / 0.6)
    away = E.ease((ts - 0.1) / 1.0)
    fx = PX - 130 * away                                   # he ends up left of where he stood
    w = 150 - 60 * fear                                    # the spotlight narrows on the microphone spot
    cr.move_to(PX + 10, -10); cr.line_to(PX + 70, -10); cr.line_to(PX + 40 + w, 740); cr.line_to(PX + 40 - w, 740); cr.close_path()
    cr.set_source_rgba(1, 0.97, 0.86, 0.10 + 0.12 * fear); cr.fill()
    cr.save(); cr.translate(PX + 40, 742); cr.scale(1, 0.14); cr.arc(0, 0, w, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(1, 0.97, 0.86, 0.10 + 0.14 * fear); cr.fill()
    audience(cr, E, True, t)
    if fear > 0:                                           # the listeners' eyes seem to glare
        cr.set_source_rgba(1, 0.92, 0.9, 0.9 * fear)
        for x, y in SEATS:
            for dx in (-17, 1): cr.arc(x + dx, y - 4, 4.2, 0, 2 * math.pi); cr.fill()
    mic(cr, True)
    shake = fear * (1 - away)
    trem = E.pose(x=PX + 3.5 * math.sin(t * 38) * shake, fua=36, ffa=118 + 5 * math.sin(t * 31), bua=14, bfa=62, nod=-6, torso=2, fth=4, bth=-4, fsh=-2, bsh=2)
    hide = E.pose(x=fx, torso=-20, nod=-18, fua=52, ffa=152, bua=40, bfa=146, fth=14, fsh=-6, bth=-6, bsh=-14)
    if ts <= 0: P = E.mix(stand(E), trem, fear); flip = False
    else:
        step = E.pose(x=fx, torso=4, nod=-8, fua=30, ffa=100, bua=10, bfa=40)
        P = E.mix(E.mix(trem, step, ts / 0.45), hide, (ts - 0.5) / 0.8); flip = ts > 0.45
    low = E.ease((ts - 0.6) / 0.8)
    face = dict(brow=-0.2 - 0.8 * fear, mouth=-0.75 * fear - 0.15 * low, lx=8, ly=1 + 5 * low, eyes="closed" if ts > 1.2 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    hx, hy = J["fha"]
    d = E.clamp((ts + 0.1) / 0.6)                          # the note card slips out of his hand
    if d <= 0: card(cr, hx + 8, hy - 22, 0.12 + 0.07 * math.sin(t * 31) * shake, True)
    else: card(cr, E.lerp(hx + 8, PX + 60, d) if ts < 0.5 else PX + 60, E.lerp(480, 728, d * d), 0.12 + 1.45 * d, True)
    if 0 < shake:                                          # shiver marks on both sides of the body
        cr.set_source_rgba(0.72, 0.82, 0.96, 0.8 * shake); cr.set_line_width(5); cr.set_line_cap(1)
        bx, by = J["hip"][0], J["hip"][1] - 70
        for sgn in (-1, 1):
            for j in range(2):
                x0 = bx + sgn * (66 + 22 * j); o = 6 * math.sin(t * 30 + j)
                cr.move_to(x0, by - 34 + o); cr.line_to(x0 + sgn * 9, by - 12 + o); cr.line_to(x0, by + 10 + o); cr.line_to(x0 + sgn * 9, by + 32 + o); cr.stroke()
    grow = 1 + 0.28 * E.ease(ts / 1.2)
    for i, (ex, ey) in enumerate(EYES):                    # staring eyes, each with a red fault-finding cross
        s = E.pop(t, T1 + 0.2 + i * 0.22) * grow; ex += 5 * math.sin(t * 2 + i) - 24 * E.ease(ts / 1.5); ey += 6 * math.sin(t * 2.6 + i * 2)
        tx, ty = J["head"]; dd = math.hypot(tx - ex, ty - ey) or 1
        eye(cr, ex, ey, s, 1.0, ((tx - ex) / dd, (ty - ey) / dd))
        if i % 2 == 0: E.alert(cr, ex + 44 * s, ey - 34 * s, 0.62 * E.pop(t, T1 + 0.9 + i * 0.22))
    E.rain(cr, t)


def bottom(cr, t, E):   # realises they came to listen, then speaks calmly
    tg = t - T2; see = E.ease((t - T1 - 0.3) / 0.8); talk = E.ease(tg / 0.6); clap = E.ease((tg - 2.7) / 0.4)
    E.rays(cr, t, E.ease(tg / 1.5))
    audience(cr, E, False, t, mood=see, clap=clap)
    for i, (x, y) in enumerate(SEATS):                    # small hearts over two friendly listeners
        if i % 2 == 0:
            s = E.pop(t, T1 + 1.3 + i * 0.3); u = max(0.0, t - T1 - 1.3 - i * 0.3)
            if s > 0: E.heart(cr, x + 6 * math.sin(u * 3), y - 62 - 14 * min(u, 1.5), 15 * s, 0.95, (0.93, 0.36, 0.40))
    if tg > 0.4:                                           # calm sound waves from the microphone to the listeners
        cr.set_line_cap(1)
        for i in range(4):
            u = ((tg - 0.4) * 0.55 + i / 4) % 1; r = 40 + 190 * u
            cr.set_source_rgba(0.16, 0.66, 0.36, 0.85 * math.sin(math.pi * u) * (1 - 0.5 * clap)); cr.set_line_width(7)
            cr.new_path(); cr.arc(MX - 10, 500, r, -0.55, 0.42); cr.stroke()
    mic(cr, False)
    breathe = E.pose(x=PX, fua=22, ffa=138, bua=4, bfa=16, nod=3, torso=1)                    # a hand on the chest, a steady breath
    speak = E.pose(x=PX, fua=62, ffa=104 + 9 * math.sin(t * 4.2), bua=-26, bfa=-58 + 8 * math.sin(t * 4.2 + 1), nod=3 + 2 * math.sin(t * 4.2), torso=-2)
    thanks = E.pose(x=PX, fua=120, ffa=150, bua=-120, bfa=-150, nod=4, torso=0)
    if tg <= 0: P = E.mix(stand(E), breathe, (t - T1) / 0.6)
    else: P = E.mix(E.mix(breathe, speak, tg / 0.5), thanks, (tg - 2.8) / 0.5)
    mood = E.clamp(0.4 * see + 0.4 * talk + 0.3 * clap)
    face = dict(brow=-0.2 + 0.25 * mood, mouth=-0.05 + 1.05 * mood, lx=8, ly=0, eyes="happy" if clap > 0.5 else "open")
    J = E.joints(P); hx, hy = J["fha"]
    hold = 1 - E.ease((t - T1) / 0.5)
    if tg <= 0: card(cr, E.lerp(J["bha"][0] + 6, hx + 8, hold), E.lerp(J["bha"][1] + 4, hy - 22, hold), 0.12, False)   # the card moves to the resting hand
    else: card(cr, J["bha"][0] + 6, J["bha"][1] + 4, 0.12 - 0.5 * talk, False)
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    if clap > 0: E.sparkles(cr, J["head"][0], J["head"][1] - 40, tg - 2.7, n=7)
    E.leaves(cr, t); E.birds(cr, t)

"""When thinking about tomorrow (thinking pattern, 13:00 slot, 1 Jan 2027).
The idea is the well-known one of separating what is in our control from what is not: worry about an unknown future
takes the attention away from the thing we can do today.
Same start: a person peers through a telescope at a cloud marked "tomorrow ?"; a paint brush hangs in the other hand and
behind him stands a bare fence with a sign "today" and a paint bucket.
Top: imagines the worst (the cloud grows dark, lightning and red alerts shoot out), drops the brush and backs off, then
crouches with the hands over the head; the fence stays bare and the "today" sign tips over.
Bottom: looks at the brush in his own hand (an idea bulb), then turns to the fence and paints it plank by plank;
the "today" sign gets a green tick and he ends with the brush in the air.
Props of its own: telescope, question cloud, fence with the "today" sign, bucket and brush (both), lightning and alerts (top),
the green paint and the ticked sign (bottom).
"""
import math

TITLE = "நாளையைப் பற்றி நினைக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("நடக்காததை எண்ணிப் ", WHITE), ("பயப்படுகிறார்", RED)], [("இன்றைய நாளை ", WHITE), ("இழக்கிறார்", RED)]]
BOT = [[("கையில் உள்ளதைப் ", GREEN), ("பார்க்கிறார்", WHITE)], [("இன்றைய ", GREEN), ("வேலையைச் செய்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1100)

FX = 690                                  # where the person stands at the telescope
PLX = [300, 348, 396, 444, 492]           # fence planks (each 42 wide)
PTOP = 470
SGX, SGY = 417, 400                       # the "today" sign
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
    A, B = dict(A), dict(B)
    for P in (A, B):
        if "hipy" not in P: P["hipy"] = (E.GYL - E.joints(P)["hip"][1]) / E.KF
    return E.mix(A, B, u)


def fence(cr, E, dark, paint=(0, 0, 0, 0, 0), tilt=0.0, dim=0.0, tick=0.0):
    wood = (0.34, 0.40, 0.50) if dark else (0.86, 0.74, 0.56); edge = (0.06, 0.08, 0.11) if dark else (0.42, 0.30, 0.19)
    cr.set_line_join(1)
    cr.set_source_rgb(*edge); cr.set_line_width(12); cr.set_line_cap(1); cr.move_to(SGX, PTOP + 30); cr.line_to(SGX, SGY + 20); cr.stroke()
    for y in (PTOP + 70, PTOP + 200): cr.rectangle(PLX[0] - 8, y, PLX[-1] + 50 - PLX[0] + 8, 16); cr.fill()
    for i, x in enumerate(PLX):
        def plank():
            cr.move_to(x, 740); cr.line_to(x, PTOP + 22); cr.line_to(x + 21, PTOP); cr.line_to(x + 42, PTOP + 22); cr.line_to(x + 42, 740); cr.close_path()
        plank(); cr.set_source_rgb(*wood); cr.fill()
        if paint[i] > 0:                   # fresh green paint, from the top down
            cr.save(); plank(); cr.clip(); cr.rectangle(x - 2, PTOP - 2, 46, (740 - PTOP + 4) * paint[i]); cr.set_source_rgb(0.30, 0.72, 0.42); cr.fill(); cr.restore()
        plank(); cr.set_source_rgb(*edge); cr.set_line_width(4.5); cr.stroke()
    cr.save(); cr.translate(SGX, SGY + 24); cr.rotate(tilt); cr.translate(0, -24)       # the sign
    cr.rectangle(-78, -34, 156, 68)
    base = (0.80, 0.84, 0.90) if dark else (1.0, 0.98, 0.90); cr.set_source_rgb(*[c * (1 - 0.45 * dim) for c in base]); cr.fill_preserve()
    cr.set_source_rgb(*edge); cr.set_line_width(6); cr.stroke()
    label(cr, E, "இன்று", 44, (40, 52, 80) if dark else (150, 84, 24), -24 * tick, 2, 1 - 0.45 * dim)
    if tick > 0:
        cr.set_source_rgba(0.14, 0.62, 0.34, tick); cr.set_line_width(9); cr.set_line_cap(1); cr.move_to(40, 2); cr.line_to(50, 14); cr.line_to(68, -14); cr.stroke()
    cr.restore()


def bucket(cr, dark):
    cr.set_source_rgb(*((0.30, 0.36, 0.46) if dark else (0.62, 0.66, 0.72)))
    cr.move_to(552, 688); cr.line_to(608, 688); cr.line_to(600, 740); cr.line_to(560, 740); cr.close_path(); cr.fill_preserve()
    cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(4.5); cr.stroke()
    cr.save(); cr.translate(580, 688); cr.scale(1, 0.26); cr.arc(0, 0, 28, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(*((0.20, 0.44, 0.32) if dark else (0.30, 0.72, 0.42))); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.stroke()
    cr.new_path(); cr.arc(580, 690, 30, math.pi, 2 * math.pi); cr.set_line_width(3.5); cr.stroke()


def brush(cr, x, y, ang, dark, glow=0.0):
    """Paint brush held at its handle; ang 0 = bristles pointing straight down."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.set_line_cap(1)
    if glow > 0:
        g = E_cairo.RadialGradient(0, 30, 6, 0, 30, 90); g.add_color_stop_rgba(0, 0.5, 1, 0.62, 0.4 * glow); g.add_color_stop_rgba(1, 0.5, 1, 0.62, 0); cr.set_source(g); cr.arc(0, 30, 90, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*((0.66, 0.56, 0.40) if dark else (0.80, 0.56, 0.28))); cr.set_line_width(10); cr.move_to(0, -14); cr.line_to(0, 26); cr.stroke()
    cr.rectangle(-13, 26, 26, 12); cr.set_source_rgb(0.62, 0.64, 0.70); cr.fill()
    cr.rectangle(-13, 38, 26, 24); cr.set_source_rgb(*((0.22, 0.50, 0.36) if dark else (0.30, 0.72, 0.42))); cr.fill()
    cr.rectangle(-13, 26, 26, 36); cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(3.5); cr.stroke()
    cr.restore()


def scope(cr, dark):
    edge = (0.06, 0.08, 0.11) if dark else (0.30, 0.22, 0.16)
    cr.set_line_cap(1); cr.set_source_rgb(*edge); cr.set_line_width(9)
    for fx in (772, 822, 872): cr.move_to(822, 426); cr.line_to(fx, 740); cr.stroke()
    cr.set_line_width(30); cr.move_to(778, 446); cr.line_to(892, 390); cr.stroke()
    cr.set_source_rgb(*((0.46, 0.54, 0.68) if dark else (0.86, 0.60, 0.26))); cr.set_line_width(20); cr.move_to(778, 446); cr.line_to(892, 390); cr.stroke()
    cr.set_source_rgb(*edge); cr.set_line_width(14); cr.move_to(762, 454); cr.line_to(778, 446); cr.stroke()
    cr.set_line_width(36); cr.move_to(886, 393); cr.line_to(896, 388); cr.stroke()


def cloud(cr, E, x, y, s, storm, dark, a=1.0):
    """The unknown tomorrow. storm 0..1 turns it dark and heavy."""
    lo = (0.70, 0.76, 0.86) if dark else (1.0, 1.0, 1.0); hi = (0.20, 0.22, 0.30)
    col = [l + (h - l) * storm for l, h in zip(lo, hi)]
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for pas in (0, 1):
        cr.new_path()
        for dx, dy, r in ((-66, 14, 40), (-28, -18, 50), (26, -22, 54), (68, 10, 42), (0, 22, 46)):
            cr.new_sub_path(); cr.arc(dx, dy, r + (5 if pas == 0 else 0), 0, 2 * math.pi)
        cr.set_source_rgba(*((0.07, 0.07, 0.10) if pas == 0 else col), a); cr.fill()
    tc = (40, 50, 78) if storm < 0.5 else (255, 190, 180)
    label(cr, E, "நாளை ?", 42, tc, 0, 4, a)
    cr.restore()


def bolt(cr, x, y, L, ang, a):
    if a <= 0.02: return
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(L / 100, L / 100)
    cr.move_to(8, 0); cr.line_to(-12, 52); cr.line_to(4, 52); cr.line_to(-8, 100); cr.line_to(22, 38); cr.line_to(6, 38); cr.line_to(22, 0); cr.close_path()
    cr.set_source_rgba(1.0, 0.86, 0.30, a); cr.fill_preserve(); cr.set_source_rgba(0.9, 0.5, 0.1, a); cr.set_line_width(3); cr.stroke(); cr.restore()


def peer(E):
    return E.pose(x=FX, fua=88, ffa=128, bua=-8, bfa=-2, nod=-5, torso=-5)


E_cairo = None


def top(cr, t, E):   # fears what has not happened, and loses today
    global E_cairo; E_cairo = E.cairo
    ts = t - T2; fear = E.ease((t - T1) / 0.6); low = E.ease((ts - 0.2) / 1.0)
    E.lamp(cr, on=0.7 - 0.5 * low, x=70)
    fence(cr, E, True, tilt=0.42 * E.ease((ts - 0.6) / 0.7), dim=low)
    bucket(cr, True); scope(cr, True)
    grow = E.ease((t - T1) / 1.2)
    cx, cy, cs = 950 - 60 * grow - 20 * low, 318 + 6 * low, 1 + 0.3 * grow + 0.2 * low
    recoil = E.pose(x=FX - 40, torso=7, nod=3, fua=108, ffa=158, bua=92, bfa=150, fth=16, fsh=4, bth=-14, bsh=-2)
    recoil["x"] += 3 * math.sin(t * 34) * fear
    crouch = E.pose(x=FX - 50, hipy=47, torso=-18, nod=-18, fth=100, fsh=-10, bth=92, bsh=-14, fua=148, ffa=212, bua=140, bfa=206)
    P = E.mix(peer(E), recoil, fear) if ts <= 0 else mixh(E, recoil, crouch, (ts - 0.1) / 0.9)
    face = dict(brow=-0.2 - 0.8 * fear, mouth=-0.1 - 0.75 * fear, lx=8, ly=1 + 4 * low, eyes="closed" if ts > 1.2 else "open")
    d = E.clamp((t - T1 - 0.15) / 0.55)    # the brush drops out of his hand
    J0 = E.joints(peer(E))
    if d > 0: brush(cr, E.lerp(J0["bha"][0], 716, d), E.lerp(J0["bha"][1] + 10, 728, d * d), 1.45 * d, True)
    J = draw(cr, E, P, face, False, head_fill=E.HEAD_DARK, rim=E.RIM)
    if d <= 0: brush(cr, J["bha"][0], J["bha"][1] + 10, 0.05, True)
    if ts > 0.9:                           # the hands lie over the head
        cr.set_source_rgb(0.05, 0.05, 0.07); cr.set_line_cap(1)
        for a in ("f", "b"): E.path(cr, [J[a + "el"], J[a + "ha"]], 10 * E.KF)
    for i, (dx, ang, L) in enumerate(((-30, 0.5, 112), (28, 0.2, 128), (76, -0.1, 104))):     # imagined lightning
        a = fear * (0.55 + 0.45 * math.sin(t * 11 + i * 2.1)) * (0.4 + 0.6 * (math.sin(t * 5 + i * 1.7) > -0.3))
        bolt(cr, cx + dx * cs, cy + 44 * cs, L * cs, ang, a)
    cloud(cr, E, cx, cy, cs, grow, True)
    hx, hy = J["head"]
    for i in range(5):                     # and a swarm of imagined troubles
        a0 = -2.7 + i * 0.6 + 0.1 * math.sin(t * 3 + i); r = 150 + 18 * (i % 2)
        ax = E.lerp(cx - 150 + i * 14, hx + r * math.cos(a0) + 30, E.ease((t - T1 - 0.9 - i * 0.2) / 1.2))
        ay = E.lerp(cy + 70, hy + r * math.sin(a0) * 0.8 - 6 * math.sin(t * 4 + i), E.ease((t - T1 - 0.9 - i * 0.2) / 1.2))
        E.alert(cr, ax, ay, 0.9 * E.pop(t, T1 + 0.8 + i * 0.2))
    E.rain(cr, t)


def bottom(cr, t, E):   # looks at what is in his own hand, and does today's work
    global E_cairo; E_cairo = E.cairo
    tg = t - T2; see = E.ease((t - T1) / 0.6)
    E.rays(cr, t, E.ease(tg / 1.5))
    paint = [E.clamp((tg - 0.75 - (4 - i) * 0.42) / 0.4) for i in range(5)]
    done = E.ease((tg - 3.0) / 0.4)
    fence(cr, E, False, paint=paint, tick=done)
    bucket(cr, False); scope(cr, False)
    cloud(cr, E, 950 + 20 * see, 318 - 14 * see, 1 - 0.25 * see, 0, False)
    hold = E.pose(x=FX - 70, torso=-2, nod=-9, fua=16, ffa=26, bua=62, bfa=100)
    x = E.lerp(FX - 70, 612, E.ease((tg - 0.1) / 0.5))
    work = E.pose(x=x, torso=-4, nod=-3, fua=10, ffa=24, bua=72 + 14 * math.sin(t * 7.5), bfa=88 + 26 * math.sin(t * 7.5))
    cheer = E.pose(x=x, torso=1, nod=3, fua=-30, ffa=-46, bua=150, bfa=176, lift=13 * abs(math.sin((tg - 3.0) * 6.5)) * (tg > 3.1))
    if tg <= 0: P = E.mix(peer(E), hold, see); flip = False
    else: P = E.mix(E.mix(hold, work, (tg - 0.1) / 0.5), cheer, (tg - 2.85) / 0.4); flip = tg > 0.3
    mood = E.clamp(0.45 * E.ease((t - T1 - 0.7) / 0.8) + 0.6 * E.ease(tg / 0.9))
    face = dict(brow=-0.2 + 0.25 * mood, mouth=-0.1 + 1.1 * mood, lx=8, ly=1 + 3 * see * (tg < 0), eyes="happy" if done > 0.5 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_WARM)
    bx, by = J["bha"]
    if tg <= 0.3: brush(cr, bx, by + 10 - 20 * see, 0.05 + (math.pi - 0.25) * see, False, glow=E.ease((t - T1 - 0.6) / 0.5) * (tg < 0))
    else:
        up = E.ease((tg - 2.85) / 0.4); brush(cr, bx, by, E.lerp(1.35, math.pi, up), False)
    E.bulb(cr, J["head"][0] - 120, J["head"][1] - 104, E.pop(t, T1 + 1.3) * (1 - E.ease(tg / 0.4)))
    if done > 0: E.sparkles(cr, SGX, SGY, tg - 3.0, n=7)
    E.leaves(cr, t); E.birds(cr, t)

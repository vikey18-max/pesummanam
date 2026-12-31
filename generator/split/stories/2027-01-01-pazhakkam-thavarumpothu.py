"""When a habit slips for one day (self-development, 07:00 slot, 1 Jan 2027).
Same start: a person looks up at a "habit chain": tick tokens hanging on a line between two poles. Four days are ticked,
yesterday's place is empty (red dashed ring), today's place is still open.
Top: decides everything is wasted (hands on the head, the ticked tokens turn grey with red crosses), then the line snaps,
all the tokens fall on the wet ground and he turns away with a hanging head.
Bottom: says "it is only one day" (open hands, the red ring fades, a green arc hops over the gap), then hangs today's token
in its place: it gets a green tick and glows, and he ends with a fist in the air.
Props of its own: the habit chain on its poles (both), the grey crossed tokens, the snapped line and the fallen tokens (top),
the green hop arc and the glowing new token (bottom).
"""
import math

TITLE = "பழக்கம் ஒரு நாள் தவறும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("எல்லாம் ", WHITE), ("வீண் ", RED), ("என்கிறார்", WHITE)], [("பழக்கத்தையே ", WHITE), ("விடுகிறார்", RED)]]
BOT = [[("ஒரு நாள்தானே ", GREEN), ("என்கிறார்", WHITE)], [("இன்றே ", GREEN), ("மீண்டும் தொடங்குகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1099)

FX = 900                                   # where the person stands (facing the chain on the left)
SLOTS = [410, 490, 570, 650, 730, 810]     # four ticked days, the missed day (730), today (810)
PL, PR, LY, TY, R = 340, 1052, 292, 352, 30


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def poles(cr, dark):
    cr.set_line_cap(1); cr.set_source_rgb(*((0.06, 0.08, 0.11) if dark else (0.45, 0.32, 0.20))); cr.set_line_width(13)
    for x in (PL, PR): cr.move_to(x, 740); cr.line_to(x, LY - 14); cr.stroke()


def line_col(cr, dark):
    cr.set_source_rgb(*((0.46, 0.54, 0.66) if dark else (0.40, 0.29, 0.19))); cr.set_line_width(5); cr.set_line_cap(1)


def token(cr, x, y, dark, tick=1.0, dead=0.0, rot=0.0, s=1.0, glow=0.0):
    """One day of the habit: a disc with a green tick. dead 0..1 turns it grey with a red cross."""
    if s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    if glow > 0:
        g = E_cairo.RadialGradient(0, 0, 8, 0, 0, 110); g.add_color_stop_rgba(0, 0.5, 1, 0.62, 0.65 * glow); g.add_color_stop_rgba(1, 0.5, 1, 0.62, 0); cr.set_source(g); cr.arc(0, 0, 110, 0, 2 * math.pi); cr.fill()
    base = (0.84, 0.88, 0.94) if dark else (1.0, 0.99, 0.94); grey = (0.40, 0.45, 0.53)
    cr.arc(0, 0, R, 0, 2 * math.pi); cr.set_source_rgb(*[b + (g_ - b) * dead for b, g_ in zip(base, grey)]); cr.fill_preserve()
    cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(5); cr.stroke()
    cr.set_line_cap(1); cr.set_line_join(1)
    if tick * (1 - dead) > 0.02:
        cr.set_source_rgba(0.14, 0.62, 0.34, tick * (1 - dead)); cr.set_line_width(8); cr.move_to(-14, 1); cr.line_to(-4, 12); cr.line_to(15, -12); cr.stroke()
    if dead > 0.02:
        cr.set_source_rgba(0.88, 0.24, 0.22, dead); cr.set_line_width(7); cr.move_to(-11, -11); cr.line_to(11, 11); cr.move_to(11, -11); cr.line_to(-11, 11); cr.stroke()
    cr.restore()


def ring(cr, x, y, col, a, pulse=0.0):
    """An empty place on the chain: a dashed ring."""
    if a <= 0.01: return
    cr.save(); cr.set_dash([11, 9]); cr.set_line_cap(1); cr.set_line_width(6); cr.set_source_rgba(*col, a)
    cr.arc(x, y, R - 2 + 4 * pulse, 0, 2 * math.pi); cr.stroke(); cr.restore()


def thread(cr, x, dark, a=1.0):
    cr.set_source_rgba(*((0.46, 0.54, 0.66) if dark else (0.40, 0.29, 0.19)), a); cr.set_line_width(3.5); cr.move_to(x, LY + 4); cr.line_to(x, TY - R); cr.stroke()


def look(E):
    return E.pose(x=FX, fua=52, ffa=126, bua=6, bfa=20, nod=5, torso=1)


E_cairo = None


def top(cr, t, E):   # everything is wasted; then gives the habit up
    global E_cairo; E_cairo = E.cairo
    ts = t - T2; snap = ts > 0.35
    E.lamp(cr, on=0.75 - 0.5 * E.ease((ts - 1.0) / 1.5), x=110)
    poles(cr, True); line_col(cr, True)
    if not snap:
        cr.move_to(PL, LY); cr.curve_to(560, LY + 12, 800, LY + 12, PR, LY); cr.stroke()
    else:                                  # the line has snapped: one end hangs down each pole
        u = E.ease((ts - 0.35) / 0.5)
        cr.move_to(PL, LY); cr.curve_to(E.lerp(560, PL + 40, u), E.lerp(LY + 12, 430, u), E.lerp(800, PL + 10, u), E.lerp(LY + 12, 560, u), E.lerp(PR, PL + 34, u), E.lerp(LY, 690, u)); cr.stroke()
        cr.move_to(PR, LY); cr.curve_to(PR - 10 * u, LY + 60 * u, PR + 6 * u, LY + 120 * u, PR - 8 * u, LY + 170 * u); cr.stroke()
    pulse = 0.5 + 0.5 * math.sin(t * 6)
    if not snap:
        ring(cr, SLOTS[4], TY, (0.95, 0.34, 0.30), 1.0, pulse); ring(cr, SLOTS[5], TY, (0.62, 0.70, 0.82), 0.8)
    for i in range(4):                     # one by one the ticked days look worthless to him
        dead = E.ease((t - T1 - 0.35 - (3 - i) * 0.38) / 0.35)
        if not snap:
            thread(cr, SLOTS[i], True); token(cr, SLOTS[i], TY, True, dead=dead)
        else:                              # and they all fall to the ground
            u = E.clamp((ts - 0.35 - (3 - i) * 0.07) / 0.55); b = E.clamp((ts - 0.9 - (3 - i) * 0.07) / 0.3)
            y = E.lerp(TY, 712, u * u) - 16 * math.sin(b * math.pi) * (b < 1)
            token(cr, SLOTS[i] + (i - 1.5) * 16 * u, y, True, dead=1, rot=(0.7 + 0.35 * i) * u * (1 if i % 2 else -1))
    de = E.ease((t - T1) / 0.5)
    despair = E.pose(x=FX, fua=140, ffa=215, bua=-140, bfa=-215, nod=-6 + 5 * math.sin(t * 8) * de, torso=-3)
    if ts <= 0: P = E.mix(look(E), despair, de); flip = True
    else:
        mid = E.pose(x=FX - 8, torso=0, nod=-14, fua=8, ffa=14, bua=-4, bfa=6)
        slump = E.pose(x=FX - 30, torso=-13, nod=-26, fua=7, ffa=13, bua=-3, bfa=7, fth=6, fsh=2, bth=-6, bsh=-2)
        P = E.mix(E.mix(despair, mid, ts / 0.5), slump, (ts - 0.55) / 0.9); flip = ts < 0.55
    low = E.ease((ts - 0.6) / 0.9)
    face = dict(brow=-0.3 - 0.7 * de, mouth=-0.2 - 0.6 * de - 0.15 * low, lx=8, ly=-3 + 3 * de + 8 * low, eyes="closed" if ts > 1.6 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    if de > 0.5 and ts < 0.25:             # the hands lie on top of the head
        cr.set_source_rgb(0.05, 0.05, 0.07); cr.set_line_cap(1)
        for a in ("f", "b"): E.path(cr, [J[a + "el"], J[a + "ha"]], 10 * E.KF)
    E.rain(cr, t)


def bottom(cr, t, E):   # it is only one day; then starts again today
    global E_cairo; E_cairo = E.cairo
    tg = t - T2; calm = E.ease((t - T1) / 0.6)
    E.rays(cr, t, E.ease(tg / 1.5))
    poles(cr, False); line_col(cr, False)
    cr.move_to(PL, LY); cr.curve_to(560, LY + 12, 800, LY + 12, PR, LY); cr.stroke()
    for i in range(4): thread(cr, SLOTS[i], False); token(cr, SLOTS[i], TY, False)
    pulse = (0.5 + 0.5 * math.sin(t * 6)) * (1 - calm)
    ring(cr, SLOTS[4], TY, (0.90 - 0.30 * calm, 0.30 + 0.28 * calm, 0.26 + 0.24 * calm), 1.0 - 0.45 * calm, pulse)
    placed = E.ease((tg - 0.95) / 0.3)
    ring(cr, SLOTS[5], TY, (0.55, 0.45, 0.32), 0.8 * (1 - placed))
    c = E.clamp((t - T1 - 0.8) / 0.9)      # a green arc hops over the missed day
    if c > 0:
        a0 = math.pi + math.acos(80 / 110); a1 = 2 * math.pi - math.acos(80 / 110); ae = a0 + (a1 - a0) * c
        cr.set_source_rgb(0.16, 0.66, 0.36); cr.set_line_width(8); cr.set_line_cap(1); cr.set_line_join(1)
        cr.new_path(); cr.arc(SLOTS[4], TY + 28, 110, a0, ae); cr.stroke()
        if c >= 1:
            ex, ey = SLOTS[4] + 110 * math.cos(a1), TY + 28 + 110 * math.sin(a1)
            cr.move_to(ex - 26, ey - 6); cr.line_to(ex + 1, ey + 2); cr.line_to(ex + 2, ey - 26); cr.stroke()
    shrug = E.pose(x=FX, fua=44, ffa=112, bua=-44, bfa=-112, nod=-3, torso=0, lift=5 * abs(math.sin(t * 3.2)) * calm)
    carry = E.pose(x=FX, fua=58, ffa=122, bua=4, bfa=18, nod=2, torso=0)
    reach = E.pose(x=FX, fua=140, ffa=156, bua=6, bfa=20, nod=6, torso=2)
    cheer = E.pose(x=FX, fua=150, ffa=178, bua=-30, bfa=-46, nod=3, torso=1, lift=14 * abs(math.sin((tg - 1.9) * 6.5)) * (tg > 2.0))
    if tg <= 0: P = E.mix(look(E), shrug, calm)
    else: P = E.mix(E.mix(E.mix(shrug, carry, tg / 0.4), reach, (tg - 0.45) / 0.5), cheer, (tg - 1.6) / 0.4)
    mood = E.clamp(0.5 * calm + 0.6 * E.ease(tg / 0.9))
    face = dict(brow=-0.3 + 0.35 * mood, mouth=-0.2 + 1.2 * mood, lx=8, ly=-3 + 2 * mood, eyes="happy" if tg > 2.0 else "open")
    J = draw(cr, E, P, face, True, head_fill=E.HEAD_WARM)
    s = E.pop(t, T2 + 0.12)                # today's token: in his hand first, then on the chain
    if s > 0:
        hx, hy = J["fha"]; x = E.lerp(hx - 14, SLOTS[5], placed); y = E.lerp(hy - 30, TY, placed); tk = E.ease((tg - 1.25) / 0.35)
        if placed > 0.6: thread(cr, SLOTS[5], False, placed)
        token(cr, x, y, False, tick=tk, s=s * (1 + 0.18 * math.sin(tk * math.pi)), glow=tk)
        if tk > 0: E.sparkles(cr, SLOTS[5], TY, tg - 1.25, n=7)
    E.leaves(cr, t); E.birds(cr, t)

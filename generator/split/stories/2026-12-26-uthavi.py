"""When you need help (self-development, 07:00 slot, 26 Dec 2026).
Same start: a person leans against a big heavy crate and pushes; it does not move. A small flag further right marks where it has to go.
Top: keeps struggling alone (sweat, strain marks, the crate slips back), then slides down and sits worn out against the crate.
Bottom: straightens up, turns and waves for help (speech bubble with a raised hand); a friend walks in, the two push together,
the crate glides to the flag, a green tick pops and both cheer.
Props of its own: the heavy crate and the goal flag (both), sweat drops, strain marks and a tired swirl (top),
the help bubble, the friend, glide lines and the tick (bottom).
"""
import math

TITLE = "உதவி தேவைப்படும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("தனியாகவே ", RED), ("போராடுகிறார்", WHITE)], [("களைத்துப்போய் ", RED), ("அமர்கிறார்", WHITE)]]
BOT = [[("தயங்காமல் ", WHITE), ("உதவி ", GREEN), ("கேட்கிறார்", WHITE)], [("சேர்ந்து ", GREEN), ("எளிதில் முடிக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1081)

CX, CW, CH = 560, 210, 210          # crate: left edge, width, height
FX = 1010                           # goal flag
X0 = 432                            # figure hip x at the start


def crate(cr, x, dark, tilt=0.0):
    wood, edge, band = ((0.30, 0.33, 0.40), (0.60, 0.68, 0.80), (0.20, 0.23, 0.29)) if dark else ((0.80, 0.58, 0.34), (0.36, 0.24, 0.14), (0.62, 0.42, 0.24))
    cr.save(); cr.translate(x, 740); cr.rotate(tilt)
    cr.rectangle(0, -CH, CW, CH); cr.set_source_rgb(*wood); cr.fill_preserve(); cr.set_source_rgb(*edge); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgb(*band); cr.set_line_width(12); cr.set_line_cap(1)
    cr.move_to(14, -CH + 14); cr.line_to(CW - 14, -14); cr.move_to(CW - 14, -CH + 14); cr.line_to(14, -14); cr.stroke()
    cr.set_source_rgb(*edge); cr.set_line_width(5); cr.rectangle(14, -CH + 14, CW - 28, CH - 28); cr.stroke()
    # a weight badge: a dark disc with a heavy down arrow
    cr.set_source_rgb(*((0.12, 0.14, 0.19) if dark else (0.30, 0.20, 0.12))); cr.arc(CW / 2, -CH / 2, 44, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*((0.80, 0.85, 0.92) if dark else (1.0, 0.92, 0.72))); cr.set_line_width(10); cr.set_line_join(1)
    cr.move_to(CW / 2, -CH / 2 - 24); cr.line_to(CW / 2, -CH / 2 + 20); cr.stroke()
    cr.move_to(CW / 2 - 18, -CH / 2 + 4); cr.line_to(CW / 2, -CH / 2 + 24); cr.line_to(CW / 2 + 18, -CH / 2 + 4); cr.stroke()
    cr.restore()


def flag(cr, dark, wave, won=0.0):
    cr.set_line_cap(1); cr.set_source_rgb(*((0.55, 0.62, 0.74) if dark else (0.40, 0.28, 0.18))); cr.set_line_width(8); cr.move_to(FX, 740); cr.line_to(FX, 560); cr.stroke()
    base = (0.55, 0.60, 0.70) if dark else (0.95, 0.62, 0.22)
    col = tuple(base[i] + ((0.20, 0.70, 0.40)[i] - base[i]) * won for i in range(3))
    cr.move_to(FX, 562); cr.curve_to(FX - 20, 556 + wave, FX - 40, 584 - wave, FX - 62, 578); cr.line_to(FX - 62, 618)
    cr.curve_to(FX - 40, 624 - wave, FX - 20, 596 + wave, FX, 604); cr.close_path(); cr.set_source_rgb(*col); cr.fill()


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def push(E, x, effort=0.0, wob=0.0):
    """Leaning into the crate with both hands."""
    return E.pose(x=x, torso=-16 - 12 * effort + wob, nod=-2 - 10 * effort, fua=82 + 4 * effort, ffa=92 + 4 * effort, bua=70 + 4 * effort, bfa=84 + 4 * effort,
                  fth=26 + 8 * effort, fsh=-12, bth=-30 - 8 * effort, bsh=-44 - 8 * effort)


def drops(cr, hx, hy, t, n, col):
    """Sweat drops flying off the head."""
    for i in range(n):
        u = (t * 1.1 + i / n) % 1; a = math.pi * (1.05 + 0.28 * i); r = 62 + 70 * u
        x, y = hx + r * math.cos(a) * 0.9, hy + r * math.sin(a) * 0.7 + 60 * u * u
        cr.set_source_rgba(*col, 1 - u); cr.move_to(x, y - 13); cr.curve_to(x + 9, y - 2, x + 7, y + 8, x, y + 8); cr.curve_to(x - 7, y + 8, x - 9, y - 2, x, y - 13); cr.fill()


def top(cr, t, E):   # struggles alone, then sits worn out
    E.lamp(cr, on=0.75 - 0.5 * E.ease((t - T2 - 1.0) / 1.5), x=60)
    eff = E.ease((t - T1) / 0.5); heave = max(0.0, math.sin((t - T1) * 5.2)) ** 2 * eff * (t < T2)
    slip = 16 * heave                                              # the crate gives a little and slides back every time
    flag(cr, True, 6 * math.sin(t * 3))
    crate(cr, CX + slip, True, tilt=0.012 * heave)
    ts = t - T2 - 0.15
    if ts <= 0:
        P = push(E, X0 + slip, 0.25 + 0.75 * eff + 0.25 * heave, wob=1.5 * math.sin(t * 7)); flip = False
        face = dict(brow=-0.5 - 0.5 * eff, mouth=-0.4 - 0.5 * eff, lx=9, ly=2, eyes="closed" if heave > 0.45 else "open")
    else:
        stand = E.pose(x=X0 + 40, torso=6, nod=-8, fua=14, ffa=26, bua=-10, bfa=6)            # has turned round, back to the crate
        sit = E.pose(x=X0 + 62, hipy=9, torso=13, nod=-30, fth=89, fsh=82, bth=80, bsh=60, fua=24, ffa=58, bua=10, bfa=30)
        P = E.mix(stand, sit, (ts - 0.25) / 0.9); flip = True
        low = E.ease((ts - 0.6) / 1.0)
        face = dict(brow=-1.0, mouth=-0.75 - 0.2 * low, lx=8, ly=4 + 6 * low, eyes="closed" if ts > 1.3 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    hx, hy = J["head"]
    if T1 < t < T2 + 0.3:
        drops(cr, hx, hy, t, 4, (0.62, 0.80, 0.98))
        cr.set_source_rgba(0.95, 0.36, 0.32, 0.9 * heave); cr.set_line_width(7); cr.set_line_cap(1)     # red strain marks where the hands press
        for i in range(3):
            a = math.pi + (i - 1) * 0.5; px, py = J["fha"][0] + 6, J["fha"][1] - 4
            cr.move_to(px + 22 * math.cos(a), py + 22 * math.sin(a)); cr.line_to(px + 50 * math.cos(a), py + 50 * math.sin(a)); cr.stroke()
    if ts > 1.3:                                                   # a tired swirl turning above the head
        a = E.ease((ts - 1.3) / 0.6); cr.set_source_rgba(0.78, 0.84, 0.94, 0.85 * a); cr.set_line_width(5); cr.set_line_cap(1); cr.new_path()
        for i in range(50):
            ang = i * 0.3 + t * 2.2; r = 4 + i * 0.72
            (cr.move_to if i == 0 else cr.line_to)(hx - 8 + r * math.cos(ang), hy - 96 + r * math.sin(ang) * 0.55)
        cr.stroke()
    E.rain(cr, t)


def bottom(cr, t, E):   # asks for help, then the two finish it together
    tg = T2 + 0.35                                                  # the two start pushing
    go = E.ease((t - tg) / 2.0); move = 190 * go
    won = E.ease((t - tg - 2.1) / 0.4)
    E.rays(cr, t, won)
    flag(cr, False, 6 * math.sin(t * 3), won)
    if 0 < go < 1:                                                  # glide lines behind the crate
        cr.set_source_rgba(1, 1, 1, 0.7 * math.sin(math.pi * go)); cr.set_line_width(5); cr.set_line_cap(1)
        for i in range(3): cr.move_to(CX + move - 250 - 26 * i, 716 - 12 * i); cr.line_to(CX + move - 330 - 26 * i, 716 - 12 * i); cr.stroke()
    crate(cr, CX + move, False)
    # the friend: walks in from the left, pushes beside the main figure, then cheers
    fin = E.ease((t - T1 - 1.2) / 1.9); fx = E.lerp(-90, 282, fin) + (move if t > tg else 0)
    fcheer = E.pose(x=fx, torso=0, nod=4, fua=150, ffa=172, bua=-150, bfa=-172, lift=12 * abs(math.sin((t - tg - 2.2) * 6.5)))
    if t < tg: FP = E.mix(E.walk(fx, t * 7.5, amp=22), push(E, fx, 0.2), (t - T2 + 0.15) / 0.5)
    else: FP = E.mix(push(E, fx, 0.45, wob=1.5 * math.sin(t * 9)), fcheer, (t - tg - 2.1) / 0.4)
    if "lift" not in FP or t < tg + 2.1: FP.pop("lift", None)
    fface = dict(brow=0.0, mouth=0.55 + 0.45 * won, lx=9, ly=0, eyes="happy" if won > 0.5 else "open")
    if fin > 0.02: E.draw_fig(cr, E.joints(FP), fface, E.HEAD_WARM)
    # the main figure
    ask = E.ease((t - T1) / 0.5); back = E.ease((t - T2 + 0.35) / 0.5)
    call = E.pose(x=X0 - 6, torso=2, nod=4, fua=158, ffa=178 + 16 * math.sin(t * 9), bua=-14, bfa=4)      # turned to the left, waving
    cheer = E.pose(x=X0 + move, torso=0, nod=4, fua=152, ffa=174, bua=-152, bfa=-174, lift=12 * abs(math.sin((t - tg - 2.2) * 6.5 + 1)))
    if t < T2 - 0.35: P = E.mix(push(E, X0, 0.25, wob=1.5 * math.sin(t * 7)), call, ask); flip = ask > 0.5
    elif t < tg: P = E.mix(call, push(E, X0, 0.3), back); flip = back < 0.5
    else:
        P = E.mix(push(E, X0 + move, 0.45, wob=1.5 * math.sin(t * 9 + 1)), cheer, (t - tg - 2.1) / 0.4); flip = False
        if t < tg + 2.1: P.pop("lift", None)
    hope = E.ease((t - T1 - 1.4) / 1.2)
    face = dict(brow=-0.5 + 0.5 * ask, mouth=-0.4 + 0.5 * ask + 0.5 * hope + 0.4 * won, lx=9, ly=2 - 2 * ask, eyes="happy" if won > 0.5 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_WARM)
    b = E.pop(t, T1 + 0.45) * (1 - E.ease((t - T2 + 0.5) / 0.4))     # help bubble with a raised hand
    if b > 0.02:
        bx, by = J["head"][0] - 150, J["head"][1] - 92
        cr.save(); cr.translate(bx, by); cr.scale(b, b)
        cr.move_to(42, 44); cr.line_to(84, 78); cr.line_to(62, 30); cr.close_path(); cr.arc(0, 0, 64, 0, 2 * math.pi)
        cr.set_source_rgb(1, 1, 1); cr.fill()
        cr.set_source_rgb(0.16, 0.62, 0.36); cr.set_line_cap(1); cr.set_line_width(11)
        for i, (dx, top_y) in enumerate(((-21, -24), (-7, -34), (7, -34), (21, -24))): cr.move_to(dx, 6); cr.line_to(dx, top_y); cr.stroke()
        cr.move_to(-26, 2); cr.line_to(26, 2); cr.line_to(22, 30); cr.line_to(-18, 30); cr.close_path(); cr.fill()
        cr.set_line_width(11); cr.move_to(26, 12); cr.line_to(40, -4); cr.stroke()
        cr.restore()
    if won > 0:                                                     # done: a green tick above the crate
        x, y = CX + move + CW / 2, 740 - CH - 78; s = E.pop(t, tg + 2.1)
        cr.set_source_rgb(1, 1, 1); cr.arc(x, y, 50 * s, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0.16, 0.66, 0.36); cr.set_line_width(13 * s); cr.set_line_cap(1); cr.set_line_join(1)
        cr.move_to(x - 24 * s, y + 2 * s); cr.line_to(x - 6 * s, y + 20 * s); cr.line_to(x + 26 * s, y - 20 * s); cr.stroke()
        E.sparkles(cr, x, y, t - tg - 2.1, n=7)
    E.leaves(cr, t); E.birds(cr, t)

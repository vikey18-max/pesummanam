"""When a plan goes wrong (thinking pattern, 13:00 slot, 22 Dec 2026).
The pattern: one setback is read as "everything is ruined" (all-or-nothing thinking) versus looking at what exactly failed and adjusting.
Same start: a person proudly points at a plan board (a dotted route to a flag); a red cross lands on the middle step.
Top: sees crosses on every step, a small rain cloud settles over the head; then turns away, the board tips over, and sits on the ground.
Bottom: steps closer and studies the broken step with a magnifying glass; then draws a green detour to the flag and cheers.
Props of its own: the plan board with a route (both), personal rain cloud (top), magnifying glass, pencil and green detour (bottom).
"""
import math

TITLE = "போட்ட திட்டம் தவறும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("எல்லாமே வீண் ", RED), ("என நினைக்கிறார்", WHITE)], [("திட்டத்தையே ", WHITE), ("கைவிடுகிறார்", RED)]]
BOT = [[("எங்கே தவறியது ", GREEN), ("எனப் பார்க்கிறார்", WHITE)], [("புதிய வழியைக் ", GREEN), ("கண்டுபிடிக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1070)

TX = 1.5                                            # the moment the plan breaks (same in both halves)
A, B, C = (715, 580), (768, 462), (915, 400)        # the three steps of the plan; C carries the flag
START = dict(x=480, fua=100, ffa=95, bua=-32, bfa=38, nod=2, torso=-2)      # pointing at the board, other hand on the hip
HIT = dict(x=480, fua=58, ffa=112, bua=-12, bfa=10, nod=0, torso=0)


def bez(u, p0, p1, p2, p3):
    v = 1 - u; return tuple(v ** 3 * p0[i] + 3 * v * v * u * p1[i] + 3 * v * u * u * p2[i] + u ** 3 * p3[i] for i in (0, 1))


def cross(cr, x, y, s, a=1.0, w=9):
    if s <= 0: return
    cr.set_source_rgba(0.90, 0.22, 0.20, a); cr.set_line_width(w * min(1, s)); cr.set_line_cap(1)
    cr.move_to(x - 20 * s, y - 20 * s); cr.line_to(x + 20 * s, y + 20 * s); cr.move_to(x + 20 * s, y - 20 * s); cr.line_to(x - 20 * s, y + 20 * s); cr.stroke()


def board(cr, dark, xs, tilt=0.0, detour=0.0, win=0.0, allred=0.0):
    """Plan board on an easel. xs = sizes of the red crosses on A, B, C; detour 0..1 draws the green new route; win turns the flag green."""
    ink = (0.05, 0.05, 0.07); wood = (0.06, 0.08, 0.11) if dark else (0.45, 0.33, 0.22)
    cr.save(); cr.translate(960, 740); cr.rotate(tilt); cr.translate(-960, -740)
    cr.set_line_cap(1); cr.set_source_rgb(*wood); cr.set_line_width(12)
    for x0, x1 in ((700, 672), (940, 968)): cr.move_to(x0, 610); cr.line_to(x1, 738); cr.stroke()
    cr.rectangle(660, 330, 320, 290); cr.set_source_rgb(*((0.78, 0.82, 0.88) if dark else (0.99, 0.97, 0.92))); cr.fill_preserve()
    cr.set_source_rgb(*(wood if not dark else (0.52, 0.62, 0.74))); cr.set_line_width(8); cr.stroke()
    cr.set_line_width(6); cr.set_dash([4, 16])
    cr.set_source_rgb(0.35 + 0.5 * allred, 0.38 - 0.15 * allred, 0.45 - 0.2 * allred); cr.move_to(*A); cr.line_to(*B); cr.line_to(*C); cr.stroke(); cr.set_dash([])
    if detour > 0:
        cr.set_source_rgb(0.16, 0.66, 0.36); cr.set_line_width(9); cr.set_line_join(1); n = max(2, int(40 * detour)); cr.move_to(*A)
        for i in range(1, n + 1): cr.line_to(*bez(detour * i / n, A, (850, 612), (950, 545), C))
        cr.stroke()
    for p in (A, B, C):
        cr.set_source_rgb(*ink); cr.arc(p[0], p[1], 13, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*ink); cr.set_line_width(6); cr.move_to(*C); cr.line_to(C[0], C[1] - 52); cr.stroke()
    cr.move_to(C[0], C[1] - 52); cr.line_to(C[0] + 40, C[1] - 40); cr.line_to(C[0], C[1] - 26); cr.close_path()
    cr.set_source_rgb(E_lerp(0.95, 0.16, win), E_lerp(0.62, 0.66, win), E_lerp(0.20, 0.36, win)); cr.fill()
    for p, s in zip((A, B, C), xs): cross(cr, p[0], p[1], s)
    cr.restore()


def E_lerp(a, b, u): return a + (b - a) * u


def cloud(cr, x, y, s, t):
    """A small private rain cloud."""
    if s <= 0: return
    cr.set_source_rgb(0.36, 0.42, 0.52)
    for dx, dy, r in ((-46, 6, 30), (-12, -14, 40), (30, -4, 34), (58, 10, 24), (0, 14, 34)): cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.62, 0.80, 0.98, 0.9); cr.set_line_width(5); cr.set_line_cap(1)
    for i in range(4):
        u = (t * 1.6 + i * 0.27) % 1; dx = -40 + i * 28; cr.move_to(x + dx * s, y + (44 + 50 * u) * s); cr.line_to(x + (dx - 4) * s, y + (60 + 50 * u) * s); cr.stroke()


def magnifier(cr, hx, hy, s, big):
    if s <= 0: return
    lx, ly = hx + 46 * s, hy - 24 * s; cr.set_line_cap(1)
    cr.set_source_rgb(0.30, 0.20, 0.12); cr.set_line_width(12 * s); cr.move_to(hx - 6, hy + 4); cr.line_to(lx - 28 * s, ly + 15 * s); cr.stroke()
    cr.arc(lx, ly, 38 * s, 0, 2 * math.pi); cr.set_source_rgba(0.85, 0.95, 1.0, 0.55); cr.fill_preserve(); cr.save(); cr.clip(); cross(cr, lx, ly, 1.35 * big, w=12); cr.restore()
    cr.arc(lx, ly, 38 * s, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.20, 0.12); cr.set_line_width(8 * s); cr.stroke()


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def top(cr, t, E):   # "it is all ruined", then drops the whole plan
    E.lamp(cr, on=0.6 * E.ease((t - T2 - 1.6) / 0.8), x=20)
    fall = E.ease((t - T2 - 0.3) / 0.6)
    board(cr, True, (E.pop(t, T1 + 0.25), E.pop(t, TX), E.pop(t, T1 + 0.75)), tilt=0.17 * fall + 0.02 * math.sin(t * 30) * (0 < fall < 1), allred=E.ease((t - T1) / 0.8))
    hit = E.ease((t - TX) / 0.35)
    slump = E.pose(x=465, torso=-9, nod=-22, fua=8, ffa=14, bua=-4, bfa=6)
    tw = t - T2 - 0.2
    if tw <= 0:
        P = E.mix(E.mix(E.pose(**START), E.pose(**HIT), hit), slump, (t - T1) / 0.6); flip = False
    else:
        x = E.lerp(465, 300, E.ease(tw / 1.6)); wk = E.walk(x, t * 5.5, amp=13, torso=-12); wk.update(nod=-22, fua=6, ffa=12, bua=-6, bfa=4, hipy=120)
        sitg = E.pose(x=300, hipy=37, torso=-24, nod=-26, fth=115, fsh=14, bth=108, bsh=10, fua=34, ffa=72, bua=26, bfa=66)      # on the ground, arms round the knees
        P = E.mix(wk, sitg, (tw - 1.5) / 0.6); flip = True
    sad = E.clamp(0.5 * hit + 0.5 * E.ease((t - T1) / 0.5))
    face = dict(brow=-1.0 * sad, mouth=0.3 - 1.2 * sad, lx=8, ly=6 * E.ease((t - T1) / 0.5), eyes="closed" if t > T2 + 2.3 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    cloud(cr, J["head"][0], J["head"][1] - 118, E.pop(t, T1 + 0.5), t)
    E.rain(cr, t)


def bottom(cr, t, E):   # looks at what exactly failed, then finds another way
    E.rays(cr, t, E.ease((t - T2 - 1.6) / 1.2))
    det = E.ease((t - T2 - 0.4) / 1.3); win = E.ease((t - T2 - 1.8) / 0.4)
    board(cr, False, (0, E.pop(t, TX) * (1 - 0.55 * det), 0), detour=det, win=win)
    hit = E.ease((t - TX) / 0.35)
    look = E.pose(x=585, torso=-10, nod=-4, fua=95, ffa=85, bua=-20, bfa=-30)
    drawp = E.pose(x=585, torso=-6, nod=0, fua=E.lerp(78, 104, det) + 3 * math.sin(t * 14) * (0 < det < 1), ffa=E.lerp(70, 108, det), bua=-20, bfa=-30)
    cheer = E.pose(x=560, torso=2, nod=6, fua=98, ffa=104, bua=-122, bfa=-150, lift=13 * abs(math.sin((t - T2 - 2.2) * 5)) * (t > T2 + 2.2))
    if t < T1: P = E.mix(E.pose(**START), E.pose(**HIT), hit)
    elif t < T2:
        x = E.lerp(480, 585, E.ease((t - T1) / 0.7)); P = E.mix(E.walk(x, t * 8, amp=14), look, (t - T1 - 0.45) / 0.35)
    else: P = E.mix(E.mix(look, drawp, (t - T2) / 0.35), cheer, (t - T2 - 1.8) / 0.4)
    calm = E.ease((t - T1) / 0.6); m = E.clamp(0.45 * calm + 0.3 * det + 0.4 * win)
    face = dict(brow=-1.0 * hit * (1 - calm) - 0.2 * calm * (1 - win), mouth=0.3 - 1.0 * hit * (1 - m) + 0.7 * hit * m, lx=9, ly=0, eyes="happy" if t > T2 + 2.2 else "open")
    J = E.joints(P); hx, hy = J["fha"]
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    magnifier(cr, hx, hy, E.pop(t, T1 + 0.75) * (1 - E.ease((t - T2) / 0.25)), E.clamp((t - T1 - 0.8) / 0.3))
    if t > T2 + 0.25:   # pencil
        cr.set_line_cap(1); cr.set_source_rgb(0.95, 0.72, 0.20); cr.set_line_width(9); cr.move_to(hx - 8, hy + 12); cr.line_to(hx + 26, hy - 20); cr.stroke()
        cr.set_source_rgb(0.15, 0.15, 0.18); cr.set_line_width(6); cr.move_to(hx + 26, hy - 20); cr.line_to(hx + 32, hy - 26); cr.stroke()
    E.bulb(cr, J["head"][0] - 110, J["head"][1] - 110, E.pop(t, T1 + 1.5) * (1 - E.ease((t - T2 - 0.2) / 0.5)))
    if win > 0: E.sparkles(cr, C[0] + 10, C[1] - 36, t - T2 - 1.8, n=7)
    E.leaves(cr, t); E.birds(cr, t)

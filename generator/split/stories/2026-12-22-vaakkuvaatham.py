"""After an argument (emotional, 20:00 slot, 22 Dec 2026).
Same start: a person stands upset in front of a door that has just been shut; a jagged red burst (the argument) fades over it.
Top: turns the face away with folded arms; then sits with the back to the door while a wall of bricks grows in between.
Bottom: closes the eyes and breathes out slowly; then walks up, knocks, the door opens to warm light and the two shake hands.
Props of its own: the door and the argument burst (both), the brick wall (top), breath puffs, knock marks, the open door with the other person (bottom).
"""
import math

TITLE = "வாக்குவாதத்திற்குப் பிறகு"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("முகத்தைத் ", WHITE), ("திருப்பிக்கொள்கிறார்", RED)], [("பேசாமலேயே ", RED), ("இருக்கிறார்", WHITE)]]
BOT = [[("சற்று ", WHITE), ("அமைதியாகிறார்", GREEN)], [("தானே முதலில் ", GREEN), ("பேசுகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1071)

DX0, DX1, DT = 650, 800, 372          # door opening: left, right, top (bottom is the ground line)
START = dict(x=430, torso=-5, nod=-4, fua=16, ffa=34, bua=-12, bfa=10)
FACE0 = dict(brow=-0.6, mouth=-0.55, lx=9, ly=0)


def frame(cr, dark, light=0.0):
    import cairocffi as cairo
    cr.set_source_rgb(*((0.06, 0.08, 0.11) if dark else (0.45, 0.33, 0.22))); cr.rectangle(DX0 - 14, DT - 14, DX1 - DX0 + 28, 740 - DT + 14); cr.fill()
    cr.set_source_rgb(*((0.03, 0.04, 0.06) if dark else (0.30, 0.22, 0.16))); cr.rectangle(DX0, DT, DX1 - DX0, 740 - DT); cr.fill()
    if light > 0:
        g = cairo.LinearGradient(0, DT, 0, 740); g.add_color_stop_rgba(0, 1, 0.93, 0.62, light); g.add_color_stop_rgba(1, 1, 0.84, 0.45, light)
        cr.set_source(g); cr.rectangle(DX0, DT, DX1 - DX0, 740 - DT); cr.fill()
        g = cairo.RadialGradient(725, 560, 40, 725, 560, 330); g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.45 * light); g.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        cr.set_source(g); cr.arc(725, 560, 330, 0, 2 * math.pi); cr.fill()


def panel(cr, dark, u=0.0, shake=0.0):
    """The door leaf, hinged on the left; u 0 closed .. 1 open (it folds away to a thin edge)."""
    w = max(12, (DX1 - DX0) * (1 - u)); x = DX0 + shake
    cr.rectangle(x, DT, w, 740 - DT); cr.set_source_rgb(*((0.20, 0.26, 0.34) if dark else (0.72, 0.50, 0.30))); cr.fill_preserve()
    cr.set_source_rgb(*((0.52, 0.62, 0.74) if dark else (0.30, 0.20, 0.12))); cr.set_line_width(4); cr.stroke()
    if w > 70:
        for y0, h in ((DT + 26, 130), (DT + 186, 150)): cr.rectangle(x + 20, y0, w - 40, h); cr.stroke()
        cr.set_source_rgb(*((0.80, 0.84, 0.90) if dark else (0.98, 0.82, 0.30))); cr.arc(x + w - 20, 572, 9, 0, 2 * math.pi); cr.fill()


def burst(cr, x, y, a, t):
    """Jagged red burst: the argument that just happened."""
    if a <= 0: return
    cr.new_path()
    for i in range(20):
        r = (84 if i % 2 == 0 else 46) * (1 + 0.07 * math.sin(t * 16 + i)); ang = i * math.pi / 10 + 0.1 * math.sin(t * 7)
        (cr.move_to if i == 0 else cr.line_to)(x + r * math.cos(ang), y + r * math.sin(ang))
    cr.close_path(); cr.set_source_rgba(0.90, 0.24, 0.20, 0.9 * a); cr.fill_preserve(); cr.set_source_rgba(1, 0.85, 0.8, a); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(9); cr.set_line_cap(1)                      # two crossing strokes inside
    cr.move_to(x - 22, y - 20); cr.line_to(x + 4, y + 2); cr.line_to(x - 10, y + 22); cr.stroke(); cr.move_to(x + 24, y - 20); cr.line_to(x + 14, y + 22); cr.stroke()


def brick(cr, x, y, s):
    if s <= 0: return
    w, h = 58 * min(1, s), 34 * min(1, s)
    cr.rectangle(x - w / 2, y - h / 2, w, h); cr.set_source_rgb(0.42, 0.24, 0.22); cr.fill_preserve(); cr.set_source_rgb(0.62, 0.66, 0.74); cr.set_line_width(3); cr.stroke()


def draw(cr, E, P, face, flip, **kw):
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def top(cr, t, E):   # turns away, then stays silent behind a growing wall
    E.lamp(cr, on=0.7 - 0.5 * E.ease((t - T2 - 1.0) / 1.5), x=20)
    frame(cr, True); panel(cr, True, shake=5 * math.sin(t * 60) * (t < 0.35))
    burst(cr, 725, 480, 1 - E.ease((t - 1.5) / 1.0), t)
    E.block(cr, 240, 392)
    for i in range(14):   # the wall of silence
        row, colm = i // 2, i % 2
        brick(cr, 500 + colm * 60 + (30 if row % 2 else 0), 740 - 19 - row * 36, E.pop(t, T2 + 1.3 + i * 0.17, 0.2))
    arms = dict(fua=26, ffa=150, bua=16, bfa=126)                # folded across the chest
    turn = E.pose(x=430, torso=3, nod=8, **arms)
    tw = t - T2 - 0.1
    if t < T1 + 0.25: P = E.mix(E.pose(**START), E.pose(x=430, torso=0, nod=0, fua=10, ffa=20, bua=-8, bfa=8), (t - T1) / 0.25); flip = False
    elif tw <= 0: P = E.mix(E.pose(x=430, torso=0, nod=0, fua=10, ffa=20, bua=-8, bfa=8), turn, (t - T1 - 0.25) / 0.4); flip = True
    else:
        x = E.lerp(430, 330, E.ease(tw / 1.0)); wk = E.walk(x, t * 6, amp=13, torso=-4); wk.update(hipy=120, nod=-6, **arms)
        sit = E.pose(x=330, hipy=84, torso=-14, nod=-22, fth=84, fsh=2, bth=77, bsh=-3, fua=26, ffa=96, bua=32, bfa=104)
        P = E.mix(wk, sit, (tw - 0.9) / 0.5); flip = True
    huff = E.ease((t - T1 - 0.2) / 0.4); low = E.ease((t - T2 - 1.6) / 1.0)
    face = dict(brow=-0.6 - 0.4 * low, mouth=-0.55 - 0.3 * low, lx=9, ly=10 * low, eyes="closed" if (huff > 0.5 and t < T2 + 1.9) else "open")
    draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    E.rain(cr, t)


def bottom(cr, t, E):   # calms down, then is the first to talk
    E.rays(cr, t, E.ease((t - T2 - 1.6) / 1.2))
    tk, to = T2 + 0.9, T2 + 1.8                                   # knocking starts, door opens
    u = E.ease((t - to) / 0.6)
    frame(cr, False, light=u)
    other = E.pose(x=E.lerp(772, 744, u), torso=0, nod=2, fua=E.lerp(14, 76, E.ease((t - to - 0.7) / 0.4)), ffa=E.lerp(30, 82, E.ease((t - to - 0.7) / 0.4)), bua=-10, bfa=8)
    oface = dict(brow=-0.3 + 0.3 * u, mouth=-0.2 + 1.1 * E.ease((t - to - 0.5) / 0.5), lx=9, ly=0, eyes="happy" if t > to + 1.5 else "open")
    if 0 < u < 1: draw(cr, E, other, oface, True, head_fill=E.HEAD_WARM)
    panel(cr, False, u, shake=5 * math.sin(t * 60) * (t < 0.35) + 3 * math.sin(t * 40) * (tk < t < to and math.sin((t - tk) * 14) > 0.3))
    if u >= 1: draw(cr, E, other, oface, True, head_fill=E.HEAD_WARM)
    burst(cr, 725, 480, 1 - E.ease((t - 1.5) / 1.0), t)
    br = math.sin((t - T1) * 1.9)                                 # slow breathing
    calm = E.pose(x=430, torso=-1, nod=2, fua=24, ffa=150, bua=-8, bfa=6, lift=5 * max(0, br))        # hand on the chest
    knock = E.pose(x=522, torso=-3, nod=2, fua=92, ffa=150 + 22 * math.sin((t - tk) * 14), bua=-8, bfa=8)
    shake = E.pose(x=522, torso=-2, nod=4, fua=76, ffa=82 + 4 * math.sin(t * 9), bua=-14, bfa=6)
    if t < T2: P = E.mix(E.pose(**START), calm, (t - T1) / 0.6)
    elif t < tk:
        x = E.lerp(430, 522, E.ease((t - T2) / 0.8)); P = E.mix(E.walk(x, t * 8, amp=15), knock, (t - T2 - 0.6) / 0.3)
    else: P = E.mix(knock, shake, (t - to - 0.6) / 0.5)
    c = E.ease((t - T1) / 1.2); glad = E.ease((t - to - 0.4) / 0.6)
    face = dict(brow=-0.6 + 0.5 * c + 0.1 * glad, mouth=-0.55 + 0.6 * c + 0.95 * glad, lx=9, ly=0,
                eyes="closed" if T1 + 0.4 < t < T2 - 0.5 else ("happy" if t > to + 1.5 else "open"))
    J = E.joints(P); E.draw_fig(cr, J, face, E.HEAD_WARM)
    if T1 + 0.5 < t < T2 - 0.2:   # breath puffs
        hx, hy = J["head"]
        for i in range(3):
            v = ((t - T1 - 0.5) * 0.55 + i / 3) % 1
            cr.set_source_rgba(1, 1, 1, 0.75 * math.sin(math.pi * v)); cr.arc(hx + 66 + 110 * v, hy + 22 - 34 * v, 8 + 16 * v, 0, 2 * math.pi); cr.fill()
    if tk < t < to:               # knock marks
        k = (t - tk) * 14 / (2 * math.pi) % 1; cr.set_source_rgba(0.30, 0.20, 0.12, 1 - k); cr.set_line_width(5); cr.set_line_cap(1)
        for i in range(3): a = math.pi + (i - 1) * 0.6; cr.arc(J["fha"][0] + 14, J["fha"][1], 22 + 26 * k, a - 0.2, a + 0.2); cr.stroke()
    if t > to + 1.5: E.sparkles(cr, (J["fha"][0] + 640) / 2 + 6, J["fha"][1] - 10, t - to - 1.5, n=7)
    E.leaves(cr, t); E.birds(cr, t)

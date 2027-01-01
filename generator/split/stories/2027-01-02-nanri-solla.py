"""When you want to say thank you (emotional, 20:00 slot, 2 Jan 2027).
Same start: a friend has just brought the person a tiffin carrier of food. The person stands holding it by the handle,
a small warm heart glowing at the chest (the thankful feeling); the friend stands opposite, smiling.
Top: the words start to come out (a speech bubble with a heart) but he locks them in (a padlock snaps onto the bubble,
it turns grey, his hand goes to his chest), then he turns and walks away without saying it, hunched, the locked bubble
trailing behind him; the friend half raises a hand and is left looking after him.
Bottom: says it with an open heart (hand on the heart, a speech bubble with the word for thanks, the friend glows),
then puts the carrier down, walks over and takes the friend's hand; a band of light joins their two hearts.
Props of its own: tiffin carrier and the chest heart (both), the padlocked speech bubble (top), the thank-you bubble,
the friend's glow and the band of light between two hearts (bottom).
"""
import math

TITLE = "நன்றி சொல்ல நினைக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("மனதுக்குள் ", WHITE), ("பூட்டி ", RED), ("வைக்கிறார்", WHITE)], [("சொல்லாமலே ", RED), ("செல்கிறார்", WHITE)]]
BOT = [[("மனம் திறந்து ", GREEN), ("சொல்கிறார்", WHITE)], [("உறவை ", WHITE), ("வலுவாக்குகிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1104)

PX, QX = 400, 775                     # the person, the friend
INK = (0.07, 0.07, 0.09)
TAU = 2 * math.pi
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


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2); cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def tiffin(cr, x, y, dark):
    """A three-tier tiffin carrier hanging from its handle at (x, y)."""
    steel = (0.58, 0.65, 0.75) if dark else (0.84, 0.88, 0.92); shine = (0.78, 0.84, 0.92) if dark else (1, 1, 1)
    cr.set_line_cap(1); cr.set_line_join(1); cr.set_source_rgb(*INK); cr.set_line_width(5)
    cr.move_to(x - 38, y + 112); cr.line_to(x - 38, y + 16); cr.curve_to(x - 38, y - 4, x + 38, y - 4, x + 38, y + 16); cr.line_to(x + 38, y + 112); cr.stroke()
    for i in range(3):
        rrect(cr, x - 33, y + 26 + i * 31, 66, 29, 8); cr.set_source_rgb(*steel); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
        cr.set_source_rgba(*shine, 0.75); cr.set_line_width(4); cr.move_to(x - 22, y + 35 + i * 31); cr.line_to(x - 4, y + 35 + i * 31); cr.stroke()
    cr.arc(x, y + 22, 6, 0, TAU); cr.set_source_rgb(*INK); cr.fill()


def chest(J, d=1):
    return J["sh"][0] + 5 * d, J["sh"][1] + 34


def padlock(cr, x, y, s):
    if s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_cap(1)
    cr.set_source_rgb(*INK); cr.set_line_width(8); cr.arc(0, -12, 15, math.pi, TAU); cr.line_to(15, 0); cr.move_to(-15, -12); cr.line_to(-15, 0); cr.stroke()
    rrect(cr, -24, -2, 48, 38, 7); cr.set_source_rgb(0.86, 0.30, 0.27); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4.5); cr.stroke()
    cr.arc(0, 13, 5.5, 0, TAU); cr.set_source_rgb(*INK); cr.fill(); cr.set_line_width(4); cr.move_to(0, 15); cr.line_to(0, 26); cr.stroke()
    cr.restore()


def bubble(cr, x, y, w, h, s, fill, tx, ty):
    """A speech bubble centred at (x, y) with a pointed tail towards (tx, ty)."""
    if s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_join(1)
    dx, dy = tx - x, ty - y; n = math.hypot(dx, dy) or 1; ux, uy = dx / n, dy / n
    cr.move_to(ux * h * 0.30 - uy * 16, uy * h * 0.30 + ux * 16); cr.line_to(ux * (h * 0.5 + 40), uy * (h * 0.5 + 40)); cr.line_to(ux * h * 0.30 + uy * 16, uy * h * 0.30 - ux * 16)
    cr.set_source_rgb(*INK); cr.set_line_width(9); cr.stroke_preserve(); cr.set_source_rgb(*fill); cr.fill()
    cr.save(); cr.scale(w / 2, h / 2); cr.arc(0, 0, 1, 0, TAU); cr.restore(); cr.set_source_rgb(*INK); cr.set_line_width(9); cr.stroke_preserve(); cr.set_source_rgb(*fill); cr.fill()
    cr.restore()


def start(E):   # the shared starting pose: holding the carrier, looking at the friend
    return E.pose(x=PX, fua=30, ffa=62, bua=-6, bfa=2, nod=0, torso=-1)


def friend_start(E):   # the hand that has just given the carrier is still half open
    return E.pose(x=QX, fua=50, ffa=100, bua=-8, bfa=0, nod=0, torso=-1)


def top(cr, t, E):   # locks the words inside, then leaves without saying them
    ts = t - T2; hold = E.ease((t - T1 - 0.9) / 0.6); shy = E.ease((t - T1) / 0.6); away = E.ease((ts - 0.4) / 1.7)
    E.lamp(cr, on=0.8, x=560)
    rest = E.pose(x=QX, fua=16, ffa=24, bua=-10, bfa=-2, nod=-2, torso=-1)
    reach = E.pose(x=QX, fua=66, ffa=112, bua=-10, bfa=-2, nod=-3, torso=-5)
    left = E.pose(x=QX, fua=12, ffa=18, bua=-10, bfa=-2, nod=-9, torso=-3)
    fr = E.mix(E.mix(E.mix(friend_start(E), rest, (t - T1 - 1.2) / 0.6), reach, (ts - 0.6) / 0.5), left, (ts - 2.3) / 0.7)
    draw(cr, E, fr, dict(brow=-0.15 * hold - 0.5 * away, mouth=0.8 - 0.65 * hold - 0.6 * away, lx=8, ly=1 + 2 * away, eyes="open"), True, head_fill=E.HEAD_DARK, rim=E.RIM)
    x = PX - 200 * away
    closed = E.pose(x=PX, fua=24, ffa=50, bua=60, bfa=-5 - 90 * hold, nod=-5 - 11 * hold, torso=-2 - 4 * hold)
    walking = E.walk(x, t * 6, amp=16, torso=-8); walking.update(nod=-18, fua=18, ffa=36, bua=60, bfa=-95)
    apart = E.pose(x=x, torso=-11, nod=-22, fua=18, ffa=36, bua=60, bfa=-95, fth=5, fsh=1, bth=-5, bsh=-1)
    if ts <= 0: P = E.mix(start(E), closed, shy); flip = False
    else: P = E.mix(E.mix(closed, walking, (ts - 0.3) / 0.3), apart, (ts - 2.1) / 0.5); flip = ts > 0.4
    face = dict(brow=-0.1 - 0.5 * shy - 0.4 * hold, mouth=0.35 - 0.6 * shy - 0.5 * hold, lx=8, ly=1 + 4 * hold + 3 * away, eyes="closed" if ts > 2.7 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    d = -1 if flip else 1
    tiffin(cr, J["fha"][0], J["fha"][1], True)
    cx, cy = chest(J, d); p = 1 + 0.12 * math.sin(t * 5) * (1 - hold)
    E.heart(cr, cx, cy, 12 * p, 1.0, (0.90 - 0.42 * hold, 0.36 + 0.06 * hold, 0.40 + 0.12 * hold))
    b = E.pop(t, T1 + 0.25)
    if b > 0:   # the words that never come out
        hx, hy = J["head"]; k = b * (1 - 0.22 * hold) * (1 - 0.15 * away); bx, by = hx + 128, hy - 112 + 14 * hold
        g = 0.55 * hold
        bubble(cr, bx, by, 150, 104, k, (0.86 - 0.30 * g, 0.89 - 0.30 * g, 0.94 - 0.28 * g), hx + 40, hy - 30)
        E.heart(cr, bx, by - 2, 24 * k, 1.0, (0.90 - 0.45 * hold, 0.34 + 0.12 * hold, 0.38 + 0.16 * hold))
        padlock(cr, bx + 6, by + 6, 1.15 * E.pop(t, T1 + 1.25) * k)
    E.rain(cr, t)


def bottom(cr, t, E):   # says it with an open heart, then the bond grows stronger
    tg = t - T2; say = E.ease((t - T1) / 0.5); put = E.ease((tg - 0.05) / 0.45); go = E.ease((tg - 0.85) / 0.9); shake = E.ease((tg - 1.75) / 0.35); joy = E.ease((tg - 2.4) / 0.5)
    E.rays(cr, t, E.ease(tg / 1.5))
    glow = say * (0.75 + 0.25 * math.sin(t * 3))
    g = E.cairo.RadialGradient(QX, 500, 30, QX, 500, 250); g.add_color_stop_rgba(0, 1, 0.93, 0.55, 0.55 * glow); g.add_color_stop_rgba(1, 1, 0.93, 0.55, 0); cr.set_source(g); cr.arc(QX, 500, 250, 0, TAU); cr.fill()
    touched = E.pose(x=QX, fua=20, ffa=150, bua=-12, bfa=-4, nod=3, torso=0, lift=7 * abs(math.sin(t * 5)) * say * (tg < 0))
    give = E.pose(x=QX, fua=75, ffa=86, bua=-12, bfa=-4, nod=2, torso=-2)
    fr = E.mix(E.mix(friend_start(E), touched, (t - T1 - 0.5) / 0.5), give, (tg - 1.5) / 0.4)
    if joy > 0: fr["lift"] = 10 * abs(math.sin(t * 6)) * joy
    Jf0 = E.joints(fr); fx, fy = 2 * QX - Jf0["sh"][0] - 5, Jf0["sh"][1] + 34
    FACE_F = dict(brow=0.05, mouth=0.8 + 0.2 * say, lx=8, ly=1, eyes="happy" if say > 0.9 and (tg < 0.2 or joy > 0.4) else "open")
    speak = E.pose(x=PX, fua=30, ffa=62, bua=60, bfa=-95, nod=4, torso=1)
    bend = E.pose(x=PX, torso=-38, nod=-8, fua=14, ffa=18, bua=22, bfa=30, fth=18, fsh=-8, bth=-4, bsh=-16)
    Jb = E.joints(bend); tx0, ty0 = Jb["fha"][0], 740 - 116
    x = E.lerp(PX, 548, go)
    walking = E.walk(x, t * 7, amp=20); walking.update(fua=40, ffa=70)
    hand = E.pose(x=548, fua=75, ffa=86, bua=-130 * joy, bfa=-165 * joy, nod=3, torso=-1, lift=10 * abs(math.sin(t * 6 + 1.2)) * joy)
    if tg <= 0: P = E.mix(start(E), speak, say)
    elif tg < 0.6: P = E.mix(speak, bend, put)
    else: P = E.mix(E.mix(bend, walking, (tg - 0.6) / 0.28), hand, (tg - 1.7) / 0.3)
    if tg > 0.5: tiffin(cr, tx0, ty0, False)          # it now stands on the grass
    mood = E.clamp(0.25 + 0.75 * say)
    face = dict(brow=-0.1 + 0.15 * mood, mouth=0.35 + 0.65 * say, lx=8, ly=1, eyes="happy" if joy > 0.4 else "open")
    cx, cy = chest(E.joints(P)); link = E.ease((tg - 2.0) / 0.7)
    if link > 0:   # a band of light joins the two hearts (drawn behind the two figures)
        my = min(cy, fy) - 270; n = 40
        for w, a in ((22, 0.22), (10, 0.55), (4, 0.95)):
            cr.set_line_width(w); cr.set_line_cap(1); cr.set_source_rgba(1.0, 0.80, 0.30, a)
            for i in range(int(n * link) + 1):
                u = i / n; px = (1 - u) ** 2 * cx + 2 * u * (1 - u) * (cx + fx) / 2 + u * u * fx; py = (1 - u) ** 2 * cy + 2 * u * (1 - u) * my + u * u * fy
                (cr.move_to if i == 0 else cr.line_to)(px, py)
            cr.stroke()
        for i in range(3):
            u = ((tg - 2.0) * 0.6 + i / 3) % 1
            if u < link:
                px = (1 - u) ** 2 * cx + 2 * u * (1 - u) * (cx + fx) / 2 + u * u * fx; py = (1 - u) ** 2 * cy + 2 * u * (1 - u) * my + u * u * fy
                E.star(cr, px, py, 15, (1.0, 0.86, 0.35), 1.0, t * 2 + i)
    Jf = draw(cr, E, fr, FACE_F, True, head_fill=E.HEAD_WARM)
    J = draw(cr, E, P, face, False, head_fill=E.HEAD_WARM)
    if tg <= 0.5: tiffin(cr, J["fha"][0], E.lerp(J["fha"][1], ty0, put if tg > 0 else 0), False)
    p = 1 + 0.12 * math.sin(t * 5) + 0.35 * joy
    E.heart(cr, cx, cy, 12 * p, 1.0, (0.92, 0.32, 0.38))
    if link > 0.9: E.heart(cr, fx, fy, 12 * p * E.pop(t, T2 + 2.65), 1.0, (0.92, 0.32, 0.38))
    b = E.pop(t, T1 + 0.2) * (1 - E.ease((tg - 0.05) / 0.3))
    if b > 0:   # the thank-you, said out loud
        hx, hy = J["head"]; bx, by = hx + 165, hy - 128
        bubble(cr, bx, by, 262, 118, b, (1.0, 0.99, 0.94), hx + 40, hy - 30)
        if b > 0.75: label(cr, E, "நன்றி!", 54, (34, 140, 80), bx, by + 6, E.clamp((b - 0.75) * 4))
    if joy > 0: E.sparkles(cr, (cx + fx) / 2, min(cy, fy) - 140, tg - 2.4, n=7)
    E.leaves(cr, t); E.birds(cr, t)

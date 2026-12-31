"""When a friend succeeds (emotional, 20:00 slot, 1 Jan 2027).
Same start: a friend stands on a winner's podium with a medal, arms up, confetti falling. The person stands a few steps
away holding a small bouquet, having come to congratulate.
Top: starts measuring himself against the friend (a thought bubble with a tall gold bar and a tiny grey bar), the bouquet
sinks; then he turns, lets the bouquet fall and stands apart with his back turned and his arms wrapped around himself.
The friend lowers the arms and looks after him.
Bottom: lifts the bouquet high and waves (hearts fly across), then walks up, hands the bouquet over and both cheer together.
Props of its own: podium, medal, confetti and bouquet (both), the measuring bubble and the fallen bouquet (top),
the flying hearts and the shared cheer star (bottom).
"""
import math

TITLE = "நண்பர் வெற்றி பெறும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("தன்னைத் ", WHITE), ("தாழ்வாக ", RED), ("நினைக்கிறார்", WHITE)], [("மனம் சுருங்கி ", WHITE), ("விலகுகிறார்", RED)]]
BOT = [[("மனதார ", GREEN), ("வாழ்த்துகிறார்", WHITE)], [("மகிழ்ச்சியில் ", GREEN), ("பங்கு கொள்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1101)

PX, QX = 410, 810                     # the person, the friend
PODY = 672                            # top of the podium
_lab = {}


def label(cr, E, txt, size, col, x, y, a=1.0):
    key = (txt, size, col)
    if key not in _lab: _lab[key] = E.text_surface([(txt, col)], size, shadow=0)[0]
    cr.set_source_surface(_lab[key], x - 540, y - size * 0.98); cr.paint_with_alpha(a)


def draw(cr, E, P, face, flip, gy=None, **kw):
    J = E.joints(P, gy=gy if gy else E.GYL); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def podium(cr, E, dark):
    cr.rectangle(QX - 86, PODY, 172, 740 - PODY); cr.set_source_rgb(*((0.30, 0.36, 0.48) if dark else (0.93, 0.66, 0.26))); cr.fill_preserve()
    cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(5); cr.stroke()
    cr.rectangle(QX - 96, PODY - 8, 192, 14); cr.set_source_rgb(*((0.42, 0.50, 0.63) if dark else (1.0, 0.84, 0.42))); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.stroke()
    label(cr, E, "1", 46, (200, 212, 232) if dark else (120, 66, 14), QX, PODY + 40)


def medal(cr, J, dark):
    nx, ny = J["neck"]; hx, hy = J["hip"]; mx, my = nx + (hx - nx) * 0.42, ny + (hy - ny) * 0.42
    cr.set_line_cap(1); cr.set_source_rgb(*((0.70, 0.30, 0.32) if dark else (0.86, 0.26, 0.26))); cr.set_line_width(6)
    cr.move_to(nx - 12, ny + 2); cr.line_to(mx, my); cr.line_to(nx + 12, ny + 2); cr.stroke()
    cr.arc(mx, my + 6, 17, 0, 2 * math.pi); cr.set_source_rgb(*((0.86, 0.74, 0.36) if dark else (1.0, 0.82, 0.22))); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(4); cr.stroke()


def confetti(cr, t, a, dark, n=16, spread=150):
    if a <= 0.01: return
    cols = ((0.95, 0.40, 0.36), (1.0, 0.82, 0.25), (0.40, 0.75, 0.50), (0.45, 0.62, 0.95), (0.90, 0.50, 0.80))
    for i in range(n):
        x = QX + ((i * 67) % (2 * spread)) - spread + 10 * math.sin(t * 3 + i); y = 285 + (i * 41 + t * 95 * (0.7 + 0.12 * (i % 4))) % 360
        c = cols[i % 5]; c = [v * 0.8 for v in c] if dark else c
        cr.save(); cr.translate(x, y); cr.rotate(t * 3 + i); cr.rectangle(-7, -4, 14, 8); cr.set_source_rgba(*c, a * min(1, (645 - y) / 60 + 0.2)); cr.fill(); cr.restore()


def bouquet(cr, x, y, ang, dark, wilt=0.0):
    """A small bouquet held at the wrap; ang 0 = flowers pointing straight up."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.set_line_cap(1)
    cr.set_source_rgb(*((0.22, 0.44, 0.32) if dark else (0.22, 0.56, 0.30))); cr.set_line_width(4.5)
    heads = ((-20, -58), (0, -70), (20, -58))
    for hx, hy in heads: cr.move_to(0, 0); cr.line_to(hx, hy + 8); cr.stroke()
    cr.move_to(-18, -34); cr.line_to(0, 26); cr.line_to(18, -34); cr.close_path()
    cr.set_source_rgb(*((0.74, 0.78, 0.86) if dark else (1.0, 0.95, 0.80))); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(4); cr.stroke()
    for i, (hx, hy) in enumerate(heads):
        c = ((0.92, 0.38, 0.36), (1.0, 0.80, 0.25), (0.92, 0.50, 0.72))[i]; c = [v * (0.72 - 0.2 * wilt) for v in c] if dark else c
        cr.arc(hx, hy, 13, 0, 2 * math.pi); cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(3.5); cr.stroke()
        cr.arc(hx, hy, 4, 0, 2 * math.pi); cr.set_source_rgb(0.30, 0.20, 0.10); cr.fill()
    cr.restore()


def come(E):   # the shared starting pose: standing with the bouquet, looking at the friend
    return E.pose(x=PX, fua=44, ffa=112, bua=-6, bfa=2, nod=0, torso=-1)


def friend_up(E, t, amt=1.0):
    return E.pose(x=QX, fua=126, ffa=164, bua=-126, bfa=-164, nod=2, torso=0, lift=10 * abs(math.sin(t * 5)) * amt)


def top(cr, t, E):   # thinks less of himself, then shrinks back and stands apart
    ts = t - T2; low = E.ease((t - T1) / 0.7); away = E.ease((ts - 0.5) / 1.3)
    E.lamp(cr, on=0.85, x=560)
    podium(cr, E, True)
    notice = E.ease((ts - 0.9) / 0.8)      # the friend notices and lowers the arms
    confetti(cr, t, 1 - notice, True)
    fr = E.mix(friend_up(E, t, 1 - notice), E.pose(x=QX, fua=30, ffa=70, bua=-14, bfa=-6, nod=-4, torso=-2), notice)
    Jf = draw(cr, E, fr, dict(brow=-0.5 * notice, mouth=0.9 - 1.15 * notice, lx=8, ly=1, eyes="open" if notice > 0.3 else "happy"), True, gy=PODY - 4, head_fill=E.HEAD_DARK, rim=E.RIM)
    medal(cr, Jf, True)
    x = PX - 170 * away
    small = E.pose(x=PX, torso=-7, nod=-17, fua=18, ffa=34, bua=-2, bfa=6)
    walking = E.walk(x, t * 6, amp=16, torso=-8); walking.update(nod=-18, fua=10, ffa=22, bua=4, bfa=14)
    apart = E.pose(x=x, torso=-11, nod=-24, fua=34, ffa=128, bua=24, bfa=118, fth=5, fsh=1, bth=-5, bsh=-1)
    if ts <= 0: P = E.mix(come(E), small, low); flip = False
    else: P = E.mix(E.mix(small, walking, (ts - 0.3) / 0.3), apart, (ts - 1.7) / 0.5); flip = ts > 0.4
    face = dict(brow=-0.2 - 0.8 * low, mouth=-0.75 * low - 0.15 * away, lx=8, ly=1 + 5 * low + 3 * away, eyes="closed" if ts > 2.4 else "open")
    d = E.clamp((ts - 0.05) / 0.6)         # the bouquet slips out of his hand
    J0 = E.joints(small)
    if d > 0: bouquet(cr, E.lerp(J0["fha"][0] + 6, PX + 70, d), E.lerp(J0["fha"][1], 724, d * d), 0.9 + 0.7 * d, True, wilt=1)
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    if d <= 0: bouquet(cr, J["fha"][0] + 6, J["fha"][1], 0.25 + 0.65 * low, True, wilt=low)
    b = E.pop(t, T1 + 0.5) * (1 - 0.35 * away)      # the measuring bubble: the friend's tall bar, his own tiny bar
    if b > 0:
        hx, hy = J["head"]; bx, by = hx - 150 + 60 * away, hy - 160
        for k, (ox, oy, r) in enumerate(((-52, -74, 9), (-76, -98, 13))): cr.arc(hx + ox + 30 * away, hy + oy, r * b, 0, 2 * math.pi); cr.set_source_rgb(0.84, 0.88, 0.94); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(3.5); cr.stroke()
        cr.save(); cr.translate(bx, by); cr.scale(b, b)
        cr.save(); cr.scale(1, 0.68); cr.arc(0, 0, 112, 0, 2 * math.pi); cr.restore(); cr.set_source_rgb(0.84, 0.88, 0.94); cr.fill_preserve(); cr.set_source_rgb(0.07, 0.07, 0.09); cr.set_line_width(5); cr.stroke()
        g = E.clamp((t - T1 - 0.8) / 0.7)
        cr.set_source_rgb(0.30, 0.34, 0.42); cr.set_line_width(4); cr.move_to(-66, 46); cr.line_to(66, 46); cr.stroke()
        cr.rectangle(8, 46 - 96 * g, 34, 96 * g); cr.set_source_rgb(0.90, 0.72, 0.24); cr.fill()
        E.star(cr, 25, 46 - 96 * g - 2, 15 * g, (0.90, 0.72, 0.24), 1.0)
        sh = E.clamp((t - T1 - 1.5) / 0.8)
        cr.rectangle(-44, 46 - 40 + 26 * sh, 30, 40 - 26 * sh); cr.set_source_rgb(0.50, 0.55, 0.64); cr.fill()
        if sh > 0:
            cr.set_source_rgba(0.88, 0.26, 0.24, sh); cr.set_line_width(6); cr.set_line_cap(1); cr.set_line_join(1)
            cr.move_to(-29, -38); cr.line_to(-29, 2); cr.move_to(-40, -9); cr.line_to(-29, 4); cr.line_to(-18, -9); cr.stroke()
        cr.restore()
    E.rain(cr, t)


def bottom(cr, t, E):   # congratulates wholeheartedly, then shares the joy
    tg = t - T2; glad = E.ease((t - T1) / 0.6); go = E.ease((tg - 0.1) / 1.1); give = E.ease((tg - 1.25) / 0.4); joy = E.ease((tg - 2.1) / 0.4)
    E.rays(cr, t, E.ease(tg / 1.5))
    podium(cr, E, False)
    confetti(cr, t, 1.0, False, n=16 + int(10 * joy), spread=150 + 60 * joy)
    take = E.pose(x=QX, fua=60, ffa=-35, bua=-20, bfa=-34, nod=-4, torso=-3)
    up2 = E.pose(x=QX, fua=128, ffa=166, bua=-126, bfa=-164, nod=2, torso=0, lift=12 * abs(math.sin(t * 6.5)))
    fr = E.mix(E.mix(friend_up(E, t), take, (tg - 0.7) / 0.5), up2, (tg - 2.0) / 0.4)
    Jf = draw(cr, E, fr, dict(brow=0, mouth=0.95, lx=8, ly=1, eyes="open" if 0.7 < tg < 2.1 else "happy"), True, gy=PODY - 4, head_fill=E.HEAD_WARM)
    medal(cr, Jf, False)
    x = E.lerp(PX, 625, go)
    hail = E.pose(x=PX, fua=124, ffa=160, bua=-124, bfa=-160 + 16 * math.sin(t * 9), nod=2, torso=0, lift=9 * abs(math.sin(t * 5.5)) * glad)
    walking = E.walk(x, t * 7, amp=20); walking.update(fua=110, ffa=130)
    offer = E.pose(x=x, fua=100, ffa=110, bua=-8, bfa=4, nod=1, torso=-3)
    cheer = E.pose(x=x, fua=126, ffa=164, bua=-126, bfa=-164, nod=3, torso=0, lift=14 * abs(math.sin(t * 6.5 + 1.2)) * joy)
    if tg <= 0: P = E.mix(come(E), hail, glad)
    else: P = E.mix(E.mix(E.mix(hail, walking, tg / 0.3), offer, (tg - 0.95) / 0.3), cheer, (tg - 2.0) / 0.4)
    if 0 < tg < 2.0: P.pop("lift", None)
    mood = E.clamp(glad)
    face = dict(brow=-0.2 + 0.25 * mood, mouth=1.0 * mood, lx=8, ly=1, eyes="happy" if (glad > 0.9 and tg < 0.2) or joy > 0.5 else "open")
    J = draw(cr, E, P, face, False, head_fill=E.HEAD_WARM)
    px, py = J["fha"]; qx, qy = Jf["fha"]
    bouquet(cr, E.lerp(px + 6, qx - 4, give), E.lerp(py, qy, give), E.lerp(0.25 - 0.2 * glad, -0.1, give), False)
    if 0 < glad and tg < 1.2:              # warm wishes fly across to the friend
        for i in range(4):
            u = ((t - T1) * 0.45 + i / 4) % 1
            if (t - T1) * 0.45 + i / 4 >= 1 or i == 0:
                E.heart(cr, E.lerp(J["head"][0] + 70, QX - 60, u), 330 - 46 * math.sin(u * math.pi) + 14 * math.sin(t * 5 + i), 11 + 9 * math.sin(u * math.pi), glad * math.sin(u * math.pi), (0.92, 0.36, 0.40))
    if joy > 0:                            # one shared joy between the two
        mx, my = (J["head"][0] + Jf["head"][0]) / 2, 238 - 8 * math.sin(t * 4)
        E.star(cr, mx, my, 34 * E.pop(t, T2 + 2.2), (1.0, 0.80, 0.22), 1.0, 0.15 * math.sin(t * 3)); E.sparkles(cr, mx, my, tg - 2.1, n=7)
        for i, dx in enumerate((-125, 150)): E.heart(cr, mx + dx, my + 22 + 8 * math.sin(t * 5 + i), 15 * joy, joy, (0.92, 0.36, 0.40))
    E.leaves(cr, t); E.birds(cr, t)

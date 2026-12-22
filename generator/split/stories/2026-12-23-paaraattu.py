"""When praise comes (thinking pattern, 13:00 slot, 23 Dec 2026). The habit shown on top is "discounting the positive".
Same start: a person holds a trophy cup while a praise bubble (three stars) comes in from the right.
Top: shakes the head and waves it off as pure luck (a dice floats up), then lets the cup slip to the wet ground where it turns grey.
Bottom: hand on the heart and a small bow of thanks, then lifts the cup with both hands while a trail of green ticks
(the days of work behind it) rises up to it.
Props of its own: trophy cup and praise bubble (both), dice and fallen grey cup (top), trail of ticks and heart (bottom).
"""
import math

TITLE = "பாராட்டு கிடைக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("அதிர்ஷ்டம்தான் ", RED), ("என்கிறார்", WHITE)], [("தன் உழைப்பை ", WHITE), ("மறந்துவிடுகிறார்", RED)]]
BOT = [[("நன்றியுடன் ", GREEN), ("ஏற்றுக்கொள்கிறார்", WHITE)], [("தன் உழைப்பை ", WHITE), ("மதிக்கிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1073)

INK = (0.05, 0.05, 0.07)
X0 = 480


def rr(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def trophy(cr, E, x, y, s=1.0, grey=0.0, glow=0.0, rot=0.0):
    """Trophy cup; (x, y) is the middle of the bottom of its base."""
    c = tuple(E.lerp(a, b, grey) for a, b in zip((1.0, 0.78, 0.22), (0.44, 0.48, 0.54)))
    d = tuple(v * 0.78 for v in c)
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s); cr.set_line_join(1); cr.set_line_cap(1)
    if glow > 0:
        g = __import__("cairocffi").RadialGradient(0, -70, 10, 0, -70, 190); g.add_color_stop_rgba(0, 1, 0.95, 0.55, 0.75 * glow); g.add_color_stop_rgba(1, 1, 0.95, 0.55, 0)
        cr.set_source(g); cr.arc(0, -70, 190, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(8); cr.set_source_rgb(*d)
    for sg in (-1, 1): cr.arc(sg * 35, -80, 17, 0, 2 * math.pi); cr.stroke()
    rr(cr, -30, -13, 60, 13, 4); cr.set_source_rgb(*d); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3.5); cr.stroke()
    cr.rectangle(-7, -42, 14, 30); cr.set_source_rgb(*d); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
    cr.move_to(-37, -106); cr.line_to(37, -106); cr.curve_to(35, -64, 15, -44, 0, -42); cr.curve_to(-15, -44, -35, -64, -37, -106); cr.close_path()
    cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    E.star(cr, 0, -80, 15, (1, 1, 0.95), 0.9 - 0.5 * grey)
    cr.restore()


def praise(cr, E, t, s, grey, dark):
    """Speech bubble with three stars, spoken by someone just off the right edge."""
    if s <= 0: return
    x, y = 880, 400 + 6 * math.sin(t * 2.4)
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rr(cr, -105, -52, 210, 104, 30); cr.move_to(60, 48); cr.line_to(120, 96); cr.line_to(88, 44); cr.close_path()
    cr.set_source_rgba(1, 1, 1, 0.92 if dark else 0.96); cr.fill()
    for i in range(3):
        col = tuple(E.lerp(a, b, grey) for a, b in zip((1.0, 0.74, 0.16), (0.66, 0.69, 0.74)))
        E.star(cr, -58 + i * 58, 0 - 5 * math.sin(t * 5 + i) * (1 - grey), 25, col, 1.0, 0.08 * math.sin(t * 3 + i) * (1 - grey))
    cr.restore()


def dice(cr, x, y, s, rot):
    if s <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rr(cr, -32, -32, 64, 64, 12); cr.set_source_rgb(0.96, 0.96, 0.98); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgb(0.86, 0.24, 0.22)
    for dx, dy in ((-16, -16), (16, -16), (0, 0), (-16, 16), (16, 16)): cr.arc(dx, dy, 6, 0, 2 * math.pi); cr.fill()
    cr.restore()


def tick(cr, x, y, s):
    if s <= 0: return
    cr.set_source_rgb(0.16, 0.66, 0.36); cr.arc(x, y, 21 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(6 * s); cr.set_line_cap(1); cr.set_line_join(1)
    cr.move_to(x - 10 * s, y); cr.line_to(x - 3 * s, y + 8 * s); cr.line_to(x + 11 * s, y - 9 * s); cr.stroke()


def hold(t): return dict(torso=-2, nod=-4 + 2 * math.sin(t * 2), fua=55, ffa=118, bua=-8, bfa=10)


def top(cr, t, E):   # "only luck", then forgets the work behind it
    E.lamp(cr, on=0.55 - 0.35 * E.ease((t - T2) / 1.0), x=60)
    no = E.clamp((t - T1) / 0.4); down = E.ease((t - T2) / 1.0)
    praise(cr, E, t, E.pop(t, 0.5), E.ease((t - T1 - 0.6) / 1.2), True)
    start = E.pose(x=X0, hipy=120, **hold(t))
    deny = E.pose(x=X0, hipy=120, torso=4, nod=5 * math.sin(t * 9), fua=40, ffa=92, bua=72, bfa=150 + 14 * math.sin(t * 10))
    slump = E.pose(x=X0, hipy=119, torso=-12, nod=-30, fua=10, ffa=20, bua=4, bfa=12, fth=8, fsh=-8, bth=-4, bsh=-14)
    J = E.joints(E.mix(E.mix(start, deny, (t - T1) / 0.4), slump, (t - T2) / 0.8))
    face = dict(brow=-0.15 - 0.35 * no - 0.4 * down, mouth=0.1 - 0.4 * no - 0.6 * down, lx=8 + 5 * math.cos(t * 9) * no * (1 - down), ly=2 + 7 * down,
                eyes="closed" if t > T2 + 1.2 else "open")
    hx, hy = J["fha"]; drop = E.clamp((t - T2 - 0.1) / 0.6); grey = E.ease((t - T1 - 0.6) / 1.5) * 0.45 + 0.55 * E.ease((t - T2) / 0.9)
    tx, ty, rot = E.lerp(hx + 28, 690, drop), E.lerp(hy - 4, E.GYL - 34, drop * drop), 1.5 * drop
    if drop > 0: trophy(cr, E, tx, ty, 0.9, grey, 0, rot)
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    if drop <= 0: trophy(cr, E, tx, ty, 0.9, grey, 0, rot)
    dice(cr, J["head"][0] - 150 - 10 * down, J["head"][1] - 70 + 10 * math.sin(t * 3), E.pop(t, T1 + 0.3) * (1 - 0.25 * down), 0.5 * math.sin(t * 2.2) + t * 0.8 * (1 - down))
    E.rain(cr, t)


def bottom(cr, t, E):   # accepts it with thanks, then values the work behind it
    up = E.ease((t - T2) / 0.7)
    E.rays(cr, t, E.ease((t - T2) / 1.2))
    praise(cr, E, t, E.pop(t, 0.5), 0.0, False)
    start = E.pose(x=X0, **hold(t))
    thank = E.pose(x=X0, torso=-10, nod=-8 + 4 * math.sin(t * 3.2), fua=55, ffa=118, bua=14, bfa=152)
    lift = E.pose(x=X0, torso=2, nod=12, fua=118, ffa=158, bua=106, bfa=150, lift=12 * abs(math.sin((t - T2 - 1.9) * 5)) * (t > T2 + 1.9))
    J = E.joints(E.mix(E.mix(start, thank, (t - T1) / 0.5), lift, (t - T2) / 0.7))
    for i in range(6):   # the days of work behind the cup
        u = i / 5; tick(cr, E.lerp(215, J["fha"][0] - 160, u), 690 - 330 * u ** 0.85 + 5 * math.sin(t * 3 + i), E.pop(t, T2 + 0.5 + i * 0.24) * (0.7 + 0.3 * u))
    m = E.clamp(0.55 * E.ease((t - T1) / 0.5) + 0.5 * up)
    face = dict(brow=-0.15 + 0.25 * m, mouth=0.1 + 0.9 * m, lx=8, ly=2 - 4 * up, eyes="happy" if (T1 + 0.5 < t < T2 - 0.2 or t > T2 + 1.2) else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    hx, hy = J["fha"]; trophy(cr, E, hx + 28 - 22 * up, hy - 4, 0.9 + 0.15 * up, 0, E.ease((t - T2 - 0.4) / 0.8))
    path_arm = [J["sh"], J["fel"], J["fha"]]; cr.set_source_rgb(*INK); cr.set_line_cap(1); cr.set_line_join(1); E.path(cr, path_arm, 10 * E.KF)
    h = E.pop(t, T1 + 0.5) * (1 - up)
    if h > 0: E.heart(cr, J["sh"][0] + 78, J["sh"][1] - 6 - 12 * E.clamp((t - T1 - 0.5) / 2.5), 17 * h, min(1, h))
    if t > T2 + 1.9: E.sparkles(cr, hx + 6, hy - 80, t - T2 - 1.9)
    E.leaves(cr, t); E.birds(cr, t)

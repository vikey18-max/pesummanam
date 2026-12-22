"""When it is time to exercise (self-development, 07:00 slot, 23 Dec 2026).
Same start: a person stands in front of the sofa and looks down at a pair of running shoes waiting on the floor.
Top: waves them away ("let's see tomorrow"), sinks back into the sofa; the energy battery runs low and a cobweb grows on the shoes.
Bottom: walks over, crouches and puts the shoes on, starts with an easy jog on the spot, then runs off while the battery fills up.
Props of its own: sofa and running shoes (both), energy battery (both, opposite endings), cobweb (top), speed lines (bottom).
"""
import math

TITLE = "உடற்பயிற்சி நேரம் வரும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("நாளை பார்க்கலாம் ", RED), ("என்கிறார்", WHITE)], [("சோம்பலுக்கு ", RED), ("இடம் கொடுக்கிறார்", WHITE)]]
BOT = [[("சிறியதாகத் ", GREEN), ("தொடங்குகிறார்", WHITE)], [("உற்சாகமாக ", GREEN), ("உணர்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1072)

INK = (0.05, 0.05, 0.07)
SHX = 650                      # where the shoes wait
GY = 740


def rr(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def sofa(cr, dark):
    body = (0.17, 0.22, 0.31) if dark else (0.74, 0.44, 0.33)
    line = (0.50, 0.60, 0.72) if dark else (0.30, 0.20, 0.12)
    cr.set_source_rgb(*line)
    for x in (262, 540): cr.rectangle(x, 708, 16, 32); cr.fill()
    cr.set_line_width(4)
    rr(cr, 240, 490, 74, 226, 26); cr.set_source_rgb(*body); cr.fill_preserve(); cr.set_source_rgb(*line); cr.stroke()      # back rest
    rr(cr, 240, 644, 340, 70, 20); cr.set_source_rgb(*body); cr.fill_preserve(); cr.set_source_rgb(*line); cr.stroke()      # seat


def shoe(cr, x, y, s=1.0, dark=False):
    """A running shoe, heel on the left; (x, y) is the middle of the bottom of the sole."""
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_join(1)
    cr.move_to(-24, -6); cr.line_to(-24, -31); cr.line_to(-7, -31); cr.curve_to(0, -19, 14, -17, 26, -14); cr.curve_to(34, -12, 33, -6, 30, -6); cr.close_path()
    cr.set_source_rgb(*((0.86, 0.40, 0.26) if dark else (0.96, 0.46, 0.20))); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3.5); cr.stroke()
    rr(cr, -27, -8, 61, 9, 4); cr.set_source_rgb(0.97, 0.97, 0.95); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(3); cr.set_line_cap(1)
    for i in range(2): cr.move_to(1 + i * 8, -23 + i * 3); cr.line_to(8 + i * 8, -14 + i * 2); cr.stroke()
    cr.restore()


def battery(cr, x, y, level, col, s, dark, a=1.0):
    if s <= 0: return
    line = (0.90, 0.93, 0.98) if dark else (0.28, 0.20, 0.13)
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rr(cr, -44, -23, 88, 46, 9); cr.set_source_rgba(0, 0, 0, 0.25 if dark else 0.10); cr.fill_preserve(); cr.set_source_rgba(*line, 1); cr.set_line_width(5); cr.stroke()
    rr(cr, 46, -9, 9, 18, 3); cr.fill()
    cr.set_source_rgba(*col, a); rr(cr, -36, -15, max(8, 72 * level), 30, 5); cr.fill()
    cr.restore()


def cobweb(cr, x, y, a):
    if a <= 0: return
    cr.set_source_rgba(0.80, 0.86, 0.94, 0.8 * a); cr.set_line_width(2.2); cr.set_line_cap(1)
    angs = [math.pi * (1.02 + 0.16 * i) for i in range(7)]
    for g in angs: cr.move_to(x, y); cr.line_to(x + 96 * a * math.cos(g), y + 96 * a * math.sin(g)); cr.stroke()
    for r in (30, 54, 78):
        for i in range(6):
            p, q = angs[i], angs[i + 1]; m = (p + q) / 2
            cr.move_to(x + r * a * math.cos(p), y + r * a * math.sin(p)); cr.curve_to(x + r * a * 0.86 * math.cos(m), y + r * a * 0.86 * math.sin(m), x + r * a * 0.86 * math.cos(m), y + r * a * 0.86 * math.sin(m), x + r * a * math.cos(q), y + r * a * math.sin(q)); cr.stroke()


def look(t):   # the shared opening: looking down at the shoes, weighing it up
    return dict(torso=-3, nod=-14 + 3 * math.sin(t * 2.2), fua=12, ffa=35, bua=-8, bfa=12)


def marks(cr, t, col):   # little "it is time" ticks above the shoes
    a = max(0.0, 1 - max(0.0, t - T1 + 0.3) / 0.3)
    if a <= 0: return
    cr.set_source_rgba(*col, a); cr.set_line_width(5); cr.set_line_cap(1); p = 6 * math.sin(t * 7)
    for dx, dy in ((-34, -30), (0, -40), (34, -30)):
        cr.move_to(SHX + 24 + dx * 1.2, GY - 50 + dy * 1.0 - p * 0.3); cr.line_to(SHX + 24 + dx * 1.75, GY - 50 + dy * 1.75 - p); cr.stroke()


def top(cr, t, E):   # "tomorrow", then gives in to laziness
    sofa(cr, True)
    shoe(cr, SHX + 50, GY - 3, 0.95, True); shoe(cr, SHX, GY + 2, 1.0, True)
    marks(cr, t, (0.95, 0.90, 0.70))
    cobweb(cr, SHX + 86, GY, E.ease((t - T2 - 1.3) / 1.6))
    stand = E.pose(x=450, hipy=120, **look(t))
    wave = E.pose(x=450, hipy=120, torso=5, nod=10, fua=78, ffa=128 + 16 * math.sin(t * 11), bua=-10, bfa=10)
    sit = E.pose(x=390, hipy=84, torso=15, nod=-36 + 2 * math.sin(t * 1.6), fua=22, ffa=60, bua=12, bfa=54, fth=82, fsh=6, bth=74, bsh=0)
    P = E.mix(E.mix(stand, wave, (t - T1) / 0.4), sit, (t - T2 + 0.1) / 0.8)
    low = E.ease((t - T2) / 1.4); w = E.clamp((t - T1) / 0.4)
    face = dict(brow=-0.3 - 0.3 * low, mouth=-0.15 - 0.4 * low, lx=E.lerp(8, -4, w * (1 - low)) , ly=E.lerp(4, 0, w) + 5 * low,
                eyes="closed" if t > T2 + 1.8 else "open")
    J = E.joints(P); E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    level = 0.5 - 0.38 * low; col = (E.lerp(0.98, 0.92, low), E.lerp(0.72, 0.26, low), E.lerp(0.25, 0.22, low))
    blink = 1.0 if low < 1 else 0.55 + 0.45 * (math.sin(t * 9) > 0)
    battery(cr, J["head"][0] + 14, J["head"][1] - 118, level, col, E.pop(t, T1 + 0.5), True, blink)
    E.rain(cr, t)


def jog(E, x, ph, amp):
    P = E.walk(x, ph, amp=amp, torso=-7); s = math.sin(ph)
    P.update(fua=-38 * s, ffa=-38 * s + 85, bua=38 * s, bfa=38 * s + 85, nod=3, lift=12 * abs(math.sin(ph)))
    return P


def bottom(cr, t, E):   # starts small, then feels full of energy
    E.rays(cr, t, E.ease((t - T2) / 1.2))
    sofa(cr, False)
    tw, tc, on, up = T1 + 0.15, T1 + 0.85, T1 + 1.5, T1 + 1.8
    if t < on: shoe(cr, SHX + 50, GY - 3, 0.95); shoe(cr, SHX, GY + 2, 1.0)
    marks(cr, t, (0.80, 0.45, 0.15))
    stand = E.pose(x=450, **look(t))
    crouch = E.pose(x=600, torso=-74, nod=22, fua=-6, ffa=2, bua=-14, bfa=-8, fth=66, fsh=-24, bth=30, bsh=-62)
    go = E.ease((t - T2) / 0.6)
    if t < tw: P = stand
    elif t < tc:
        P = E.mix(stand, E.walk(E.lerp(450, 610, E.ease((t - tw) / 0.7)), (t - tw) * 9, amp=22), (t - tw) / 0.2)
    elif t < up: P = E.mix(E.walk(610, (tc - tw) * 9, amp=22), crouch, (t - tc) / 0.35)
    else:
        x = E.lerp(610, 800, E.ease((t - T2) / 2.2))
        P = E.mix(crouch, jog(E, x, (t - up) * E.lerp(9, 12.5, go), E.lerp(18, 32, go)), (t - up) / 0.4)
    J = E.joints(P)
    if go > 0:   # speed lines behind the runner
        cr.set_line_cap(1); cr.set_line_width(6)
        for i in range(3):
            u = (t * 2.2 + i / 3) % 1; y = J["hip"][1] - 70 + i * 52; x0 = J["hip"][0] - 90 - 90 * u
            cr.set_source_rgba(1, 1, 1, 0.75 * go * (1 - u)); cr.move_to(x0, y); cr.line_to(x0 - 70, y); cr.stroke()
    m = E.clamp(0.45 * E.ease((t - T1) / 0.6) + 0.6 * go)
    face = dict(brow=-0.3 + 0.4 * m, mouth=-0.15 + 1.15 * m, lx=8, ly=4 - 4 * m, eyes="happy" if t > T2 + 1.2 else "open")
    if t >= on: fx, fy = J["bft"]; shoe(cr, fx + 13, fy + 12, 0.84)
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    if t >= on: fx, fy = J["fft"]; shoe(cr, fx + 13, fy + 12, 0.84)
    full = E.ease((t - T2 - 0.2) / 1.6); level = 0.5 + 0.5 * full
    col = (E.lerp(0.95, 0.20, full), E.lerp(0.66, 0.70, full), E.lerp(0.20, 0.38, full))
    bx, by = J["head"][0] + 14, J["head"][1] - 118
    battery(cr, bx, by, level, col, E.pop(t, T1 + 0.5), False)
    if t > T2 + 1.8: E.sparkles(cr, bx, by, t - T2 - 1.8, n=6)
    E.leaves(cr, t); E.birds(cr, t)

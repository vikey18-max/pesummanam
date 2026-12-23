"""When the tears come (emotional, 20:00 slot, 24 Dec 2026).
Same start: a person stands with the head bowed, a handkerchief in the raised hand and the first tear at the eye.
Top: the person puts the handkerchief away and holds up a smiling mask beside the face; behind it the real face stays sad,
the tears keep falling into a dark puddle and the body sinks.
Bottom: the person lets the tears fall into the handkerchief, then wipes the face, breathes and stands tall;
a rainbow rises and small flowers open where the tears fell.
Props of its own: handkerchief and tears (both), smiling mask on a stick and dark puddle (top), rainbow and flowers (bottom).
"""
import math

TITLE = "அழுகை வரும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("கண்ணீரை ", WHITE), ("மறைக்கிறார்", RED)], [("சிரிப்பதுபோல் ", WHITE), ("நடிக்கிறார்", RED)]]
BOT = [[("மனம்விட்டு ", WHITE), ("அழுகிறார்", GREEN)], [("பிறகு ", WHITE), ("அமைதி", GREEN), (" அடைகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1077)

X0 = 500


def hanky(cr, x, y, rot, a=1.0, dark=False):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    cr.move_to(-30, -26); cr.line_to(28, -30); cr.line_to(34, 22); cr.line_to(8, 14); cr.line_to(-6, 34); cr.line_to(-34, 20); cr.close_path()
    cr.set_source_rgba(0.98, 0.98, 1.0, a); cr.fill_preserve(); cr.set_source_rgba(*((0.55, 0.70, 0.95) if dark else (0.30, 0.42, 0.66)), a); cr.set_line_width(4); cr.set_line_join(1); cr.stroke()
    cr.set_source_rgba(0.45, 0.60, 0.88, 0.8 * a); cr.set_line_width(3); cr.move_to(-20, -14); cr.line_to(20, -18); cr.move_to(-22, 0); cr.line_to(22, -4); cr.stroke()
    cr.restore()


def tear(cr, x, y, a=1.0, s=1.0):
    if a <= 0: return
    cr.move_to(x, y - 17 * s); cr.curve_to(x + 12 * s, y - 2 * s, x + 9 * s, y + 9 * s, x, y + 9 * s); cr.curve_to(x - 9 * s, y + 9 * s, x - 12 * s, y - 2 * s, x, y - 17 * s)
    cr.set_source_rgba(0.50, 0.76, 1.0, a); cr.fill()


def tears(cr, E, J, t, t0, t1, every=0.42):
    """Drops that leave the face and fall to the ground."""
    hx, hy = J["head"]
    k = int((t - t0) / every)
    for i in range(max(0, k - 3), k + 1):
        ts = t0 + i * every
        if ts > t1 or i < 0: continue
        u = (t - ts) / 0.75
        if 0 <= u < 1:
            sx = hx + (24 if i % 2 else -2); tear(cr, sx + 3 * math.sin(i), E.lerp(hy + 14, 728, u * u), 1 - 0.25 * u)


def puddle(cr, x, w, col, a=1.0):
    if w <= 2: return
    cr.save(); cr.translate(x, 748); cr.scale(1, 0.16); cr.arc(0, 0, w, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*col, a); cr.fill()


def mask(cr, x, y, s, hand):
    """A smiling mask on a stick, held beside the face."""
    if s <= 0: return
    cr.set_source_rgb(0.70, 0.60, 0.44); cr.set_line_width(7); cr.set_line_cap(1); cr.move_to(*hand); cr.line_to(x, y + 40 * s); cr.stroke()
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.save(); cr.scale(0.86, 1.0); cr.arc(0, 0, 60, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.99, 0.96, 0.86); cr.fill_preserve(); cr.set_source_rgb(0.95, 0.72, 0.30); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgb(0.15, 0.13, 0.12); cr.set_line_width(5.5)
    for dx in (-19, 19): cr.new_path(); cr.arc(dx, -6, 10, 1.15 * math.pi, 1.85 * math.pi); cr.stroke()
    cr.new_path(); cr.arc(0, 4, 30, 0.12 * math.pi, 0.88 * math.pi); cr.stroke()
    for dx in (-33, 33): cr.arc(dx, 16, 8, 0, 2 * math.pi); cr.set_source_rgba(0.96, 0.52, 0.48, 0.75); cr.fill()
    cr.restore()


def rainbow(cr, a):
    if a <= 0: return
    cr.save(); cr.rectangle(0, 0, 1080, 700); cr.clip(); cr.set_line_width(20); cr.set_line_cap(0)
    for i, col in enumerate(((0.93, 0.36, 0.34), (0.98, 0.66, 0.28), (0.99, 0.87, 0.36), (0.44, 0.78, 0.48), (0.38, 0.62, 0.92), (0.62, 0.48, 0.84))):
        cr.new_path(); cr.arc(600, 760, 500 - i * 20, math.pi, math.pi + math.pi * a); cr.set_source_rgba(*col, 0.62); cr.stroke()
    cr.restore()


def flower(cr, x, y, s, col):
    if s <= 0: return
    cr.set_source_rgb(0.22, 0.46, 0.22); cr.set_line_width(5); cr.set_line_cap(1); cr.move_to(x, y); cr.line_to(x, y - 34 * s); cr.stroke()
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2; cr.arc(x + 11 * s * math.cos(a), y - 34 * s + 11 * s * math.sin(a), 9 * s, 0, 2 * math.pi); cr.set_source_rgb(*col); cr.fill()
    cr.arc(x, y - 34 * s, 6.5 * s, 0, 2 * math.pi); cr.set_source_rgb(0.99, 0.84, 0.30); cr.fill()


def start(t, E): return E.pose(x=X0, fua=48, ffa=122 + 3 * math.sin(t * 2), bua=-4, bfa=10, nod=-13 + 1.5 * math.sin(t * 1.6), torso=-5)


def top(cr, t, E):   # hides the tears, then acts as if smiling
    E.lamp(cr, on=0.55 - 0.3 * E.ease((t - T2) / 1.0), x=110)
    sink = E.ease((t - T2) / 0.9)
    puddle(cr, X0 + 30, 150 * E.clamp((t - T1 - 1.6) / 5.5), (0.34, 0.50, 0.72), 0.85)
    away = E.pose(x=X0, fua=-8, ffa=-22, bua=-4, bfa=10, nod=-8, torso=-3)                       # the handkerchief hand drops behind the leg
    show = E.pose(x=X0, fua=64, ffa=128 + 2 * math.sin(t * 3), bua=-2, bfa=12, nod=-10, torso=-4)
    low = E.pose(x=X0, fua=64, ffa=126, bua=4, bfa=16, nod=-22, torso=-13, fth=14, fsh=-12, bth=-6, bsh=-22)
    J = E.joints(E.mix(E.mix(E.mix(start(t, E), away, (t - T1) / 0.45), show, (t - T1 - 0.7) / 0.5), low, (t - T2) / 0.9))
    hx, hy = J["fha"]
    hk = 1 - E.ease((t - T1 - 0.2) / 0.4); hanky(cr, hx + 6, hy - 14, 0.2, hk, dark=True)
    sad = E.clamp((t - T1) / 1.2)
    look = math.sin((t - T1) * 7) * (T1 < t < T1 + 0.9)
    face = dict(brow=-0.7 - 0.25 * sink, mouth=-0.6 - 0.15 * sad - 0.2 * sink, lx=7 + 9 * look, ly=4 + 5 * sink, eyes="closed" if t > T2 + 1.2 else "open")
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    head = J["head"]
    if t < T1 + 0.5: tear(cr, head[0] + 30, head[1] + 12 + 10 * E.clamp(t / 2.5), E.clamp((t - 0.9) / 0.8))
    tears(cr, E, J, t, T1 + 1.5, DUR)
    ms = E.pop(t, T1 + 1.0, 0.35)
    mask(cr, hx + 6 + 34 * sink, hy - 96 + 3 * math.sin(t * 2.2), ms, (hx, hy))
    E.rain(cr, t)


def bottom(cr, t, E):   # cries it out, then finds calm
    calm = E.ease((t - T2) / 1.0)
    E.rays(cr, t, calm)
    rainbow(cr, E.ease((t - T2 - 0.5) / 1.6))
    puddle(cr, X0 + 30, 110 * E.clamp((t - T1 - 0.4) / 3.0), (0.48, 0.72, 0.95), 0.75 * (1 - 0.6 * calm))
    cry = E.pose(x=X0, fua=66, ffa=150, bua=-4, bfa=10, nod=-19, torso=-9 + 1.6 * math.sin(t * 13), fth=8, fsh=-6, bth=-6, bsh=-14)
    tall = E.pose(x=X0, fua=40, ffa=108, bua=-30, bfa=-18, nod=7, torso=1, lift=5 * math.sin((t - T2) * 1.8) ** 2 * calm)
    J = E.joints(E.mix(E.mix(start(t, E), cry, (t - T1) / 0.5), tall, (t - T2) / 1.0))
    c = E.ease((t - T1) / 0.5)
    face = dict(brow=-0.7 + 0.7 * calm, mouth=-0.6 - 0.25 * c + 1.5 * calm, lx=7, ly=4 + 2 * c - 7 * calm,
                eyes="happy" if t > T2 + 1.6 else ("closed" if T1 + 0.4 < t < T2 + 0.5 else "open"))
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    head = J["head"]
    if t < T1 + 0.5: tear(cr, head[0] + 30, head[1] + 12 + 10 * E.clamp(t / 2.5), E.clamp((t - 0.9) / 0.8))
    tears(cr, E, J, t, T1 + 0.5, T2 - 0.4, every=0.34)
    hx, hy = J["fha"]; hanky(cr, hx + 6, hy - 14, 0.2 - 0.3 * calm)
    for i, (fx, col) in enumerate(((440, (0.96, 0.52, 0.60)), (590, (1, 1, 1)), (650, (0.72, 0.56, 0.92)), (380, (0.99, 0.74, 0.36)), (700, (0.96, 0.52, 0.60)))):
        flower(cr, fx, 758 - (i % 2) * 8, 1.4 * E.pop(t, T2 + 0.9 + i * 0.3, 0.4), col)
    if t > T2 + 1.8: E.sparkles(cr, head[0], head[1] - 20, t - T2 - 1.8, n=6)
    E.leaves(cr, t); E.birds(cr, t)

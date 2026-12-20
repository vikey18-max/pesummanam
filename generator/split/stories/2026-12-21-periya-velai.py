"""Starting a big task (self-development, 07:00 slot, 21 Dec 2026).
Same start: a person looks up at a tall pile of boxes (the big job).
Top: feels crushed by the whole pile (more boxes land on it), then turns away and walks off while a clock spins.
Bottom: takes just one box, carries it aside and finishes it (tick), then comes back and lifts the next one high.
Props of its own: the box pile, the spinning clock (top), the ticked box (bottom).
"""
import math

TITLE = "பெரிய வேலையைத் தொடங்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("முழு வேலையையும் பார்த்து ", WHITE), ("மலைக்கிறார்", RED)], [("நாளைக்குத் ", WHITE), ("தள்ளிப்போடுகிறார்", RED)]]
BOT = [[("ஒரு ", WHITE), ("சிறிய பகுதியை ", GREEN), ("எடுக்கிறார்", WHITE)], [("இப்போதே ", GREEN), ("தொடங்குகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1066)

PX, BW, BH = 815, 120, 56
START = dict(x=600, fua=40, ffa=160, nod=6, torso=1)                 # hand at the chin, looking up at the pile
FACE0 = dict(brow=-0.35, mouth=-0.25, lx=9, ly=-3)


def slot(i): return PX + (12 if i % 2 else -8), 740 - BH / 2 - i * BH


def box(cr, cx, cy, dark=False, tick=0.0, glow=0.0):
    import cairocffi as cairo
    if glow > 0:
        g = cairo.RadialGradient(cx, cy, 10, cx, cy, 170); g.add_color_stop_rgba(0, 0.6, 1, 0.7, 0.6 * glow); g.add_color_stop_rgba(1, 0.6, 1, 0.7, 0); cr.set_source(g); cr.arc(cx, cy, 170, 0, 2 * math.pi); cr.fill()
    cr.rectangle(cx - BW / 2, cy - BH / 2, BW, BH)
    cr.set_source_rgb(*((0.22, 0.28, 0.36) if dark else (0.82, 0.64, 0.42))); cr.fill_preserve()
    cr.set_source_rgb(*((0.52, 0.62, 0.74) if dark else (0.30, 0.20, 0.12))); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgba(*((0.52, 0.62, 0.74, 0.5) if dark else (0.95, 0.86, 0.66, 0.9))); cr.rectangle(cx - 9, cy - BH / 2 + 2, 18, BH - 4); cr.fill()
    if tick > 0:
        cr.set_source_rgba(0.12, 0.60, 0.32, min(1, tick)); cr.set_line_width(10); cr.set_line_cap(1); cr.set_line_join(1)
        cr.move_to(cx - 22, cy); cr.line_to(cx - 6, cy + 15); cr.line_to(cx + 24, cy - 17); cr.stroke()


def clock(cr, x, y, s, t):
    if s <= 0: return
    r = 50 * s; cr.set_source_rgb(0.88, 0.90, 0.94); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(0.05, 0.07, 0.10); cr.set_line_width(7 * s); cr.stroke()
    cr.set_line_cap(1)
    for i in range(12):
        a = i * math.pi / 6; cr.set_line_width(3 * s); cr.move_to(x + 0.80 * r * math.sin(a), y - 0.80 * r * math.cos(a)); cr.line_to(x + 0.90 * r * math.sin(a), y - 0.90 * r * math.cos(a)); cr.stroke()
    for a, L, w in ((t * 5.0, 0.70, 5), (t * 5.0 / 12 + 1.0, 0.45, 7)):
        cr.set_line_width(w * s); cr.move_to(x, y); cr.line_to(x + L * r * math.sin(a), y - L * r * math.cos(a)); cr.stroke()


def draw(cr, E, P, face, flip, **kw):
    """Draw the figure; flip=True mirrors it around its own x so it faces left. Returns real joint positions."""
    J = E.joints(P); x = P["x"]
    if flip: cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
    E.draw_fig(cr, J, face, **kw)
    if flip: cr.restore(); J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    return J


def top(cr, t, E):   # crushed by the size of it, then puts it off
    E.lamp(cr, on=E.ease((t - T2 - 1.0) / 0.8), x=70)
    for i in range(6): box(cr, *slot(i), dark=True)
    for i in range(3):   # the job seems to keep growing
        u = E.clamp((t - (T1 + 0.15 + i * 0.6)) / 0.4)
        if u > 0: cx, cy = slot(6 + i); box(cr, cx, E.lerp(-60, cy, u * u), dark=True)
    clock(cr, 470, 250, E.pop(t, T2 + 0.5), t - T2)
    look = E.pose(**START)
    panic = E.pose(x=590, fua=150, ffa=210, bua=-150, bfa=-210, nod=10, torso=6)      # both hands on the head
    tw = t - T2 - 0.3
    if tw <= 0:
        P = E.mix(E.mix(look, panic, (t - T1) / 0.45), E.pose(x=590, torso=-4, nod=-14), (t - T2) / 0.3); flip = False
    else:
        x = E.lerp(590, 330, E.ease(tw / 2.6))
        wk = E.walk(x, t * 5.5, amp=13, torso=-12); wk.update(nod=-22, fua=6, ffa=12, bua=-6, bfa=4)
        P = E.mix(wk, E.pose(x=x, torso=-14, nod=-28, fua=4, ffa=10, bua=-4, bfa=6, fth=6, fsh=2, bth=-6, bsh=-2), (tw - 2.4) / 0.4); flip = True
    sad = E.clamp((t - T1) / 0.5); gone = E.clamp((t - T2) / 0.5)
    face = dict(brow=-0.35 - 0.65 * sad, mouth=-0.25 - 0.65 * sad, lx=9, ly=-3 - 2 * sad + 10 * gone, eyes="closed" if t > T2 + 1.4 else "open")
    J = draw(cr, E, P, face, flip, head_fill=E.HEAD_DARK, rim=E.RIM)
    if T1 + 0.3 < t < T2:   # sweat
        hx, hy = J["head"]
        for i in range(3):
            u = (t * 1.3 + i / 3) % 1; x, y = hx - 70 - 36 * u - i * 12, hy - 46 + 70 * u * u
            cr.set_source_rgba(0.62, 0.80, 0.98, 0.9 * (1 - u)); cr.arc(x, y, 7, 0, math.pi); cr.line_to(x, y - 16); cr.close_path(); cr.fill()
    E.rain(cr, t)


def bottom(cr, t, E):   # takes one small part, finishes it, comes back for the next
    E.rays(cr, t, E.ease((t - T2 - 1.8) / 1.2))
    ta, tb, tc, td, te, tf, tg = T1 + 0.6, T1 + 1.0, T1 + 2.4, T1 + 2.9, T2 + 0.1, T2 + 1.3, T2 + 1.8
    hold = lambda x: E.pose(x=x, fua=45, ffa=100, bua=35, bfa=95, torso=-2)
    reach1 = E.pose(x=640, fua=118, ffa=108, torso=-5, nod=4, bua=-20, bfa=-10)
    reach2 = E.pose(x=640, fua=100, ffa=95, bua=60, bfa=95, torso=-5)
    bend = E.pose(x=400, torso=-38, nod=-6, fua=20, ffa=40, bua=10, bfa=35, fth=30, fsh=-20, bth=10, bsh=-30)
    flip = tb <= t < te
    if t < ta: P = E.mix(E.pose(**START), reach1, (t - T1) / 0.5)
    elif t < tb: P = E.mix(reach1, hold(640), (t - ta) / 0.4)
    elif t < tc:
        x = E.lerp(640, 400, (t - tb) / (tc - tb)); P = E.walk(x, t * 7, amp=18, torso=-3); P.update(fua=45, ffa=100, bua=35, bfa=95)
        P = E.mix(P, hold(400), (t - tc + 0.2) / 0.2)
    elif t < td: P = E.mix(hold(400), bend, (t - tc) / 0.4)
    elif t < te: P = E.mix(bend, E.pose(x=400, nod=2, fua=14, ffa=30, bua=-10, bfa=10), (t - td) / 0.4)
    elif t < tf:
        x = E.lerp(400, 640, (t - te) / (tf - te)); P = E.mix(E.walk(x, t * 7, amp=20), E.pose(x=640), (t - tf + 0.2) / 0.2)
    elif t < tg: P = E.mix(E.pose(x=640), reach2, (t - tf) / 0.4)
    else:
        P = E.mix(reach2, E.pose(x=625, fua=140, ffa=150, bua=150, bfa=160, nod=5, lift=12 * abs(math.sin((t - tg - 0.6) * 5)) * (t > tg + 0.6)), (t - tg) / 0.6)
    J = E.joints(P); x = P["x"]
    if flip: J = {n: (2 * x - px, py) for n, (px, py) in J.items()}
    sgn = -1 if flip else 1
    mx, my = (J["fha"][0] + J["bha"][0]) / 2, (J["fha"][1] + J["bha"][1]) / 2
    for i in range(4): box(cr, *slot(i))
    # box A: the small part taken first
    if t < ta: ax, ay = slot(5)
    elif t < tc:
        u = E.ease((t - ta) / 0.4); ax, ay = E.lerp(slot(5)[0], mx + sgn * 30, u), E.lerp(slot(5)[1], my - 8, u)
    else:
        u = E.ease((t - tc) / 0.45); ax, ay = E.lerp(mx - 30, 250, u), E.lerp(my - 8, 712, u)
    # box B: the next part, lifted high at the end
    up = E.ease((t - tg) / 0.6); u = E.ease((t - tg) / 0.2); bx, by = E.lerp(slot(4)[0], mx + 30 + 6 * up, u), E.lerp(slot(4)[1], my - 10 - 18 * up, u)
    box(cr, ax, ay, tick=E.pop(t, td + 0.15))
    box(cr, bx, by, glow=E.ease((t - tg - 0.5) / 0.5))
    m = E.clamp(0.4 * E.ease((t - T1) / 0.6) + 0.3 * E.ease((t - td) / 0.5) + 0.4 * E.ease((t - tg) / 0.6))
    face = dict(brow=-0.35 + 0.45 * m, mouth=-0.25 + 1.25 * m, lx=9, ly=-3 + 3 * m, eyes="happy" if t > tg + 0.6 else "open")
    draw(cr, E, P, face, flip, head_fill=E.HEAD_WARM)
    if t > tg + 0.6: E.sparkles(cr, bx, by, t - tg - 0.6)
    E.leaves(cr, t); E.birds(cr, t)

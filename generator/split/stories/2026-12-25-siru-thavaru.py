"""When a small mistake happens (thinking pattern, 13:00 slot, 25 Dec 2026).
Idea (well established, stated simply): after one slip the mind tends to say "it is always like this" (overgeneralising);
seeing it as one event, fixing it and moving on keeps a small mistake small.
Same start: a person carries a cup towards a table with a teapot; the cup slips, falls and spills on the ground.
Top: a thought bubble fills with fallen cups and red crosses ("always like this"), the person holds the head,
then sits on the stool while a moon crosses the sky and the spill is still there.
Bottom: a bubble with one single cup and a tick ("just this once"), the person wipes the spill with a cloth,
and stands smiling next to a fresh steaming cup on the table.
Props of its own: table, teapot, cup and spill (both), bubble of many fallen cups and moon trail (top), cloth and steaming cup (bottom).
"""
import math

TITLE = "சிறு தவறு நடக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("எப்போதும் ", WHITE), ("இப்படித்தான்", RED), (" என்கிறார்", WHITE)], [("நாள் முழுவதும் ", WHITE), ("வருந்துகிறார்", RED)]]
BOT = [[("இது ", WHITE), ("ஒரு முறைதான்", GREEN), (" என்கிறார்", WHITE)], [("சரிசெய்து", GREEN), (" முன்னேறுகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1079)

X0, PX = 430, 610            # figure x, where the cup lands
SLIP, LAND = 1.0, 1.7
TEA = (0.62, 0.38, 0.18)


def table(cr, dark):
    top_ = (0.30, 0.36, 0.46) if dark else (0.62, 0.44, 0.27); leg = (0.09, 0.12, 0.17) if dark else (0.42, 0.30, 0.19)
    cr.set_source_rgb(*leg); cr.set_line_width(14); cr.set_line_cap(1)
    for x in (770, 970): cr.move_to(x, 740); cr.line_to(x, 580); cr.stroke()
    cr.set_source_rgb(*top_); cr.rectangle(730, 562, 280, 22); cr.fill()
    # teapot
    body = (0.52, 0.60, 0.72) if dark else (0.86, 0.42, 0.34)
    cr.set_source_rgb(*body); cr.save(); cr.translate(915, 520); cr.scale(1.15, 1.0); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.rectangle(893, 474, 44, 10); cr.fill(); cr.arc(915, 470, 8, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(11); cr.move_to(874, 524); cr.curve_to(850, 520, 846, 500, 836, 488); cr.stroke()
    cr.set_line_width(9); cr.new_path(); cr.arc(962, 518, 22, -0.45 * math.pi, 0.45 * math.pi); cr.stroke()


def stool(cr, dark):
    col = (0.09, 0.12, 0.17) if dark else (0.45, 0.33, 0.22)
    cr.set_source_rgb(*col); cr.set_line_width(12); cr.set_line_cap(1)
    for x in (236, 330): cr.move_to(x, 740); cr.line_to(x, 640); cr.stroke()
    cr.rectangle(216, 628, 134, 18); cr.fill()
    cr.set_source_rgba(*((0.5, 0.6, 0.72, 0.4) if dark else (1, 0.95, 0.8, 0.6))); cr.rectangle(216, 628, 134, 4); cr.fill()


def cup(cr, x, y, rot=0.0, s=1.0, a=1.0, full=1.0, col=(0.97, 0.96, 0.92)):
    if a <= 0 or s <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.set_line_width(7); cr.set_source_rgba(*col, a); cr.new_path(); cr.arc(24, 2, 13, -0.5 * math.pi, 0.5 * math.pi); cr.stroke()
    cr.move_to(-24, -24); cr.line_to(24, -24); cr.line_to(19, 22); cr.curve_to(18, 28, -18, 28, -19, 22); cr.close_path()
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(0.08, 0.08, 0.1, a); cr.set_line_width(3.5); cr.stroke()
    if full > 0: cr.set_source_rgba(*TEA, a * full); cr.rectangle(-21, -22, 42, 6); cr.fill()
    cr.restore()


def spill(cr, size, a=1.0):
    if size <= 0 or a <= 0: return
    cr.set_source_rgba(*TEA, 0.9 * a)
    for dx, w, h in ((0, 96, 13), (-64, 44, 8), (70, 50, 9), (20, 60, 16)):
        cr.save(); cr.translate(PX + 20 + dx * size, 744); cr.scale(w * size, h * size); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()


def falling_cup(cr, E, t, J, a=1.0, col=(0.97, 0.96, 0.92)):
    """The cup in the hand, then slipping, falling and lying on its side."""
    hx, hy = J["fha"]
    if t < SLIP: cup(cr, hx + 8, hy - 26, 0, col=col); return
    u = E.clamp((t - SLIP) / (LAND - SLIP)); x0, y0 = hx + 8, hy - 26
    x = E.lerp(x0, PX, u); y = E.lerp(y0, 716, u * u)
    cup(cr, x, y, 1.75 * u, a=a, full=1 - u, col=col)
    if 0.15 < u < 1:   # drops flying out
        cr.set_source_rgba(*TEA, 0.9)
        for i in range(5): cr.arc(x + 30 + i * 14 * u, y - 10 + (i % 3) * 16 - 30 * u * (1 - u) * i, 5, 0, 2 * math.pi); cr.fill()


def bubble(cr, x, y, sx, sy, a):
    cr.save(); cr.translate(x, y)
    cr.save(); cr.scale(sx, sy); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.98, 0.98, 1.0, 0.95 * a); cr.fill_preserve(); cr.set_source_rgba(0.10, 0.12, 0.16, a); cr.set_line_width(4); cr.stroke()
    for dx, dy, r in ((sx * 0.45, sy + 16, 13), (sx * 0.62, sy + 44, 8)):
        cr.arc(dx, dy, r, 0, 2 * math.pi); cr.set_source_rgba(0.98, 0.98, 1.0, 0.95 * a); cr.fill_preserve(); cr.set_source_rgba(0.10, 0.12, 0.16, a); cr.stroke()
    cr.restore()


def carry(t, E):
    jolt = E.clamp((t - SLIP) / 0.25)
    return E.pose(x=X0, fua=42 + 30 * jolt, ffa=112 + 34 * jolt, bua=-10 - 40 * jolt, bfa=10 - 70 * jolt, nod=-4 - 10 * jolt, torso=-2 - 5 * jolt)


def start_face(t, E):
    j = E.clamp((t - SLIP) / 0.3)
    return dict(brow=-0.75 * j, mouth=0.35 - 0.85 * j, lx=8 + 3 * j, ly=1 + 6 * j, eyes="open")


def top(cr, t, E):   # "it is always like this", then feels bad all day
    table(cr, True); stool(cr, True)
    night = E.clamp((t - T2 - 0.2) / 4.2)
    if night > 0:   # a moon crossing the sky: the whole day goes by
        a = math.pi * (1 - night); mx, my = 560 + 420 * math.cos(a), 330 - 150 * math.sin(a)
        cr.set_source_rgba(0.85, 0.88, 0.95, 0.5);
        for i in range(12):
            ai = math.pi * (1 - night * i / 12); cr.arc(560 + 420 * math.cos(ai), 330 - 150 * math.sin(ai), 3.5, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0.96, 0.94, 0.80, 0.95); cr.arc(mx, my, 34, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0.12, 0.16, 0.23); cr.arc(mx + 15, my - 8, 29, 0, 2 * math.pi); cr.fill()
    spill(cr, E.ease((t - LAND) / 0.5))
    hold = E.pose(x=X0, fua=140, ffa=205, bua=-10, bfa=4, nod=-14 + 4 * math.sin(t * 7), torso=-7)
    sit = E.pose(x=300, torso=-20, nod=-28, fth=86, fsh=2, bth=78, bsh=-4, fua=42, ffa=74, bua=30, bfa=64)
    u = E.ease((t - T2 - 0.1) / 0.9); P = E.mix(E.mix(carry(t, E), hold, (t - T1) / 0.5), sit, u)
    if u > 0: P["hipy"] = E.lerp((E.GYL - E.joints(P)["hip"][1]) / E.KF, 92, u)      # lower the hips smoothly onto the stool
    J = E.joints(P); hx, hy = J["head"]
    sad = E.clamp((t - T1) / 0.6); low = E.ease((t - T2) / 0.9)
    f = start_face(t, E); face = dict(brow=f["brow"] - 0.25 * sad, mouth=f["mouth"] - 0.4 * sad - 0.1 * low, lx=f["lx"], ly=f["ly"] + 3 * low, eyes="closed" if t > T2 + 1.4 else "open")
    falling_cup(cr, E, t, carry(t, E) and E.joints(carry(t, E)), col=(0.80, 0.84, 0.90))
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    b = E.pop(t, T1 + 0.2, 0.35)
    if b > 0:   # the bubble fills with more and more fallen cups
        bx, by = hx + 30 + 40 * low, hy - 215 + 10 * low
        bubble(cr, bx, by, 170 * b, 92 * b, min(1.0, b))
        for i, (dx, dy) in enumerate(((-100, -14), (-34, 22), (32, -26), (98, 16), (-66, -44), (66, 44))):
            k = E.pop(t, T1 + 0.5 + i * 0.42, 0.3)
            if k > 0:
                cup(cr, bx + dx, by + dy, 1.75, s=0.85 * k, full=0, col=(0.80, 0.82, 0.88))
                cr.set_source_rgba(0.88, 0.24, 0.22, min(1.0, k)); cr.set_line_width(6); cr.set_line_cap(1)
                cr.move_to(bx + dx - 13, by + dy - 13); cr.line_to(bx + dx + 13, by + dy + 13); cr.move_to(bx + dx + 13, by + dy - 13); cr.line_to(bx + dx - 13, by + dy + 13); cr.stroke()
    E.rain(cr, t)


def bottom(cr, t, E):   # "it was just this once", then fixes it and moves on
    go = E.ease((t - T2) / 0.6)
    E.rays(cr, t, E.ease((t - T2 - 2.2) / 1.0))
    table(cr, False); stool(cr, False)
    wipe = E.clamp((t - T2 - 0.9) / 1.5); done = E.ease((t - T2 - 2.6) / 0.5)
    spill(cr, E.ease((t - LAND) / 0.5) * (1 - 0.85 * wipe), a=1 - E.ease((t - T2 - 2.2) / 0.3))
    calm = E.ease((t - T1) / 0.6)
    breathe = E.pose(x=X0, fua=28, ffa=148, bua=-12, bfa=6, nod=2, torso=1, lift=4 * math.sin((t - T1) * 2.4) * calm)       # hand on the chest
    x = E.lerp(X0, 520, E.clamp((t - T2) / 0.8))
    crouch = E.pose(x=520, torso=-52, nod=-16, fua=20 + 12 * math.sin(t * 9), ffa=30 + 12 * math.sin(t * 9), bua=-6, bfa=20, fth=72, fsh=-52, bth=40, bsh=-84)
    proud = E.pose(x=600, fua=64, ffa=96, bua=-24, bfa=-34, nod=3, torso=1)
    if t < T2: P = E.mix(carry(t, E), breathe, calm)
    else:
        P = E.mix(E.mix(breathe, crouch, (t - T2 - 0.1) / 0.8), proud, done); P["x"] = E.lerp(x, 600, done)
    J = E.joints(P); hx, hy = J["head"]; fx, fy = J["fha"]
    falling_cup(cr, E, t, E.joints(carry(t, E)), a=1 - E.ease((t - T2 - 0.5) / 0.5))
    if T2 + 0.6 < t and done < 1:   # the cloth in the wiping hand
        cr.save(); cr.translate(fx + 16, min(fy + 14, 736)); cr.rotate(0.15 * math.sin(t * 9))
        cr.set_source_rgba(0.30, 0.62, 0.86, 1 - done); cr.move_to(-30, -12); cr.line_to(28, -16); cr.line_to(34, 10); cr.line_to(-26, 14); cr.close_path(); cr.fill_preserve()
        cr.set_source_rgba(0.08, 0.08, 0.1, 1 - done); cr.set_line_width(3); cr.stroke(); cr.restore()
    f = start_face(t, E); m = E.clamp(0.5 * calm + 0.2 * go + 0.5 * done)
    face = dict(brow=f["brow"] * (1 - m), mouth=f["mouth"] + (0.95 - f["mouth"]) * m, lx=f["lx"], ly=f["ly"] * (1 - calm) + 5 * go * (1 - done), eyes="happy" if t > T2 + 3.0 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    b = E.pop(t, T1 + 0.2, 0.35) * (1 - go)
    if b > 0:   # one single cup: it happened once
        bx, by = hx + 30, hy - 205
        bubble(cr, bx, by, 110 * b, 80 * b, min(1.0, b))
        cup(cr, bx - 34, by + 4, 1.75, s=1.15 * b, full=0)
        k = E.clamp((t - T1 - 0.8) / 0.4)
        if k > 0:
            cr.set_source_rgba(0.16, 0.66, 0.36, min(1.0, b)); cr.set_line_width(10); cr.set_line_cap(1); cr.set_line_join(1)
            cr.move_to(bx + 18, by + 2); cr.line_to(bx + 36, by + 20)
            if k > 0.5: cr.line_to(bx + 36 + 36 * (k - 0.5) * 2, by + 20 - 46 * (k - 0.5) * 2)
            cr.stroke()
    n = E.pop(t, T2 + 2.7, 0.35)
    if n > 0:   # a fresh cup on the table, steaming
        cup(cr, 790, 536, 0, s=n)
        cr.set_source_rgba(0.55, 0.50, 0.45, 0.7); cr.set_line_width(5); cr.set_line_cap(1)
        for i in (-1, 0, 1):
            ph = t * 2.5 + i; cr.move_to(790 + i * 14, 500); cr.curve_to(790 + i * 14 + 10 * math.sin(ph), 482, 790 + i * 14 - 10 * math.sin(ph), 466, 790 + i * 14 + 6 * math.sin(ph), 448); cr.stroke()
        E.sparkles(cr, 790, 500, t - T2 - 2.7, n=6)
    E.leaves(cr, t); E.birds(cr, t)

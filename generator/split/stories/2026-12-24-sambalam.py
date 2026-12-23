"""When the salary arrives (self-development, 07:00 slot, 24 Dec 2026).
Same start: a person stands holding a fan of banknotes; an empty clay savings pot (undiyal) sits on a stool beside them.
Top: the notes fly off, one after another, into shopping bags that pop up all around; at the end the hand is empty,
the bags have lost their shine and the pot is still empty.
Bottom: the person first steps to the pot and drops coins into it, keeps the rest of the notes for planned spending,
and ends upright beside a glowing pot and growing coin stacks.
Props of its own: banknote fan, clay savings pot on a stool (both), shopping bags and flying notes (top), falling coins, coin stacks, green tick (bottom).
"""
import math

TITLE = "சம்பளம் கைக்கு வரும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("எல்லாவற்றையும் ", WHITE), ("செலவழிக்கிறார்", RED)], [("மாத இறுதியில் ", WHITE), ("தவிக்கிறார்", RED)]]
BOT = [[("முதலில் கொஞ்சம் ", WHITE), ("சேமிக்கிறார்", GREEN)], [("மாத இறுதியிலும் ", WHITE), ("நிம்மதியாக", GREEN), (" இருக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("motivation", 1075)

INK = (0.05, 0.05, 0.07)
X0, PX, STOP = 470, 720, 612      # figure x, pot/stool centre x, stool top y
BAGS = [(150, (0.90, 0.36, 0.42)), (900, (0.36, 0.62, 0.90)), (280, (0.96, 0.74, 0.28)), (1000, (0.70, 0.46, 0.86))]


def note(cr, x, y, rot=0.0, a=1.0, s=1.0):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-22, -62, 44, 62); cr.set_source_rgba(0.56, 0.80, 0.52, a); cr.fill_preserve(); cr.set_source_rgba(0.16, 0.36, 0.20, a); cr.set_line_width(3.5); cr.stroke()
    cr.arc(0, -31, 10, 0, 2 * math.pi); cr.set_source_rgba(0.16, 0.36, 0.20, 0.8 * a); cr.set_line_width(3); cr.stroke()
    cr.restore()


def fan(cr, x, y, n, a=1.0):
    """n banknotes fanned out from the hand."""
    for i in range(n):
        note(cr, x, y, (i - (n - 1) / 2) * 0.30 + 0.25, a)


def stool(cr, dark):
    cr.set_source_rgb(*((0.09, 0.12, 0.17) if dark else (0.47, 0.34, 0.22))); cr.set_line_width(12); cr.set_line_cap(1)
    for dx in (-52, 52): cr.move_to(PX + dx * 0.8, STOP + 8); cr.line_to(PX + dx, 740); cr.stroke()
    cr.rectangle(PX - 78, STOP, 156, 16); cr.fill()
    cr.set_source_rgba(*((0.55, 0.66, 0.80, 0.45) if dark else (1, 0.95, 0.8, 0.6))); cr.rectangle(PX - 78, STOP, 156, 4); cr.fill()


def pot(cr, dark, glow=0.0):
    """Clay savings pot with a coin slot."""
    cy = STOP - 50
    if glow > 0:
        g = E_grad(cr, PX, cy, 170, (0.55, 1, 0.65, 0.55 * glow)); cr.set_source(g); cr.arc(PX, cy, 170, 0, 2 * math.pi); cr.fill()
    cr.save(); cr.translate(PX, cy); cr.scale(1.12, 1.0); cr.arc(0, 0, 50, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(0.80, 0.45, 0.27); cr.fill_preserve(); cr.set_source_rgb(*((0.96, 0.74, 0.56) if dark else (0.36, 0.17, 0.09))); cr.set_line_width(4.5); cr.stroke()
    cr.rectangle(PX - 24, cy - 62, 48, 16); cr.set_source_rgb(0.70, 0.37, 0.21); cr.fill_preserve(); cr.set_source_rgb(*((0.96, 0.74, 0.56) if dark else (0.36, 0.17, 0.09))); cr.stroke()
    cr.set_source_rgb(0.20, 0.09, 0.05); cr.set_line_width(6); cr.set_line_cap(1); cr.move_to(PX - 14, cy - 54); cr.line_to(PX + 14, cy - 54); cr.stroke()
    cr.set_source_rgba(1, 0.86, 0.70, 0.55); cr.set_line_width(5); cr.arc(PX, cy, 36, 1.1 * math.pi, 1.4 * math.pi); cr.stroke()
    for i in range(5):   # a simple painted band
        cr.set_source_rgba(0.98, 0.90, 0.72, 0.9); cr.arc(PX - 36 + i * 18, cy + 8, 4, 0, 2 * math.pi); cr.fill()


def E_grad(cr, x, y, r, rgba):
    import cairocffi as cairo
    g = cairo.RadialGradient(x, y, 8, x, y, r); g.add_color_stop_rgba(0, *rgba); g.add_color_stop_rgba(1, rgba[0], rgba[1], rgba[2], 0); return g


def bag(cr, x, s, col, grey=0.0):
    """Shopping bag standing on the ground."""
    if s <= 0: return
    c = [v + (0.42 - v) * grey for v in col]
    cr.save(); cr.translate(x, 740); cr.scale(s, s)
    cr.set_source_rgb(0.92, 0.92, 0.95); cr.set_line_width(5); cr.set_line_cap(1); cr.move_to(-22, -104); cr.curve_to(-22, -150, 22, -150, 22, -104); cr.stroke()
    cr.move_to(-46, 0); cr.line_to(-52, -106); cr.line_to(52, -106); cr.line_to(46, 0); cr.close_path(); cr.set_source_rgb(*c); cr.fill_preserve()
    cr.set_source_rgba(0.95, 0.97, 1, 0.55); cr.set_line_width(3.5); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.30 * (1 - grey)); cr.rectangle(-30, -92, 18, 70); cr.fill()
    cr.restore()


def coin(cr, x, y, r=17, a=1.0):
    if a <= 0: return
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(1.0, 0.80, 0.22, a); cr.fill_preserve(); cr.set_source_rgba(0.62, 0.42, 0.06, a); cr.set_line_width(3.5); cr.stroke()
    cr.arc(x, y, r * 0.5, 0, 2 * math.pi); cr.set_source_rgba(0.62, 0.42, 0.06, 0.7 * a); cr.set_line_width(2.5); cr.stroke()


def stack(cr, x, n):
    """Coins seen from the side, piled on the ground."""
    for i in range(n):
        y = 736 - i * 13
        cr.save(); cr.translate(x, y); cr.scale(1, 0.36); cr.arc(0, 0, 30, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(1.0, 0.80, 0.22); cr.fill_preserve(); cr.set_source_rgb(0.62, 0.42, 0.06); cr.set_line_width(3); cr.stroke()


def hold(t, E): return E.pose(x=X0, fua=58, ffa=124 + 3 * math.sin(t * 3), nod=-5, torso=-2)


def top(cr, t, E):   # spends all of it, then struggles at the end of the month
    broke = E.ease((t - T2) / 0.8)
    stool(cr, True); pot(cr, True)
    for i, (bx, col) in enumerate(BAGS): bag(cr, bx, E.pop(t, T1 + 0.65 + i * 0.6, 0.35), col, 0.85 * broke)
    toss = E.pose(x=X0, fua=112, ffa=150 + 14 * math.sin(t * 9), bua=-100, bfa=-150 - 12 * math.sin(t * 9), nod=6, torso=2, lift=8 * abs(math.sin(t * 6)))
    empty = E.pose(x=X0, fua=40, ffa=98, bua=-28, bfa=-66, nod=-20, torso=-9, fth=10, fsh=-8, bth=-8, bsh=-18)
    J = E.joints(E.mix(E.mix(hold(t, E), toss, (t - T1) / 0.45), empty, (t - T2) / 0.8))
    hx, hy = J["fha"]
    sent = sum(1 for i in range(4) if t > T1 + 0.25 + i * 0.6) + (1 if t > T2 - 0.5 else 0)
    fan(cr, hx + 4, hy - 4, 5 - sent)
    for i, (bx, col) in enumerate(BAGS):   # each note flies in an arc to its bag
        u = (t - (T1 + 0.25 + i * 0.6)) / 0.5
        if 0 < u < 1: note(cr, E.lerp(hx, bx, u), E.lerp(hy - 30, 640, u) - 150 * math.sin(math.pi * u), u * 5 * (1 if bx > X0 else -1), 1 - 0.3 * u, 0.9)
    u = (t - (T2 - 0.5)) / 0.6
    if 0 < u < 1: note(cr, hx + 60 * u, hy - 30 - 260 * u, u * 4, 1 - u, 0.9)   # the last one simply slips away
    joy = E.ease((t - T1) / 0.4) * (1 - E.ease((t - T2 + 0.3) / 0.5))
    face = dict(brow=-0.05 - 0.85 * broke, mouth=0.3 + 0.55 * joy - 1.15 * broke, lx=8, ly=2 + 7 * broke,
                eyes="happy" if joy > 0.6 else ("closed" if t > T2 + 2.2 else "open"))
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    E.alert(cr, PX, STOP - 150 - 6 * math.sin(t * 4), 1.5 * E.pop(t, T2 + 0.7), 0.95)
    E.rain(cr, t)


def bottom(cr, t, E):   # saves a little first, then is at ease even at the end of the month
    done = E.ease((t - T2) / 0.8)
    E.rays(cr, t, done)
    saved = sum(1 for i in range(3) if t > T1 + 1.25 + i * 0.75)
    stool(cr, False); pot(cr, False, glow=0.3 * saved + 0.3 * done)
    for k, (sx, n) in enumerate(((850, 4), (915, 7), (980, 5))):
        m = int(n * E.clamp((t - T2 - 0.7 - k * 0.3) / 1.2) + 0.5)
        if m > 0: stack(cr, sx, m)
    x = E.lerp(X0, 548, E.ease((t - T1) / 0.7)) - 68 * done
    give = E.pose(x=x, fua=104, ffa=96 + 4 * math.sin(t * 8), bua=-14, bfa=4, nod=-12, torso=-6)
    if t < T1 + 0.7: step = E.walk(x, (t - T1) * 9, amp=16); step.update(fua=58, ffa=124)
    else: step = give
    proud = E.pose(x=x, fua=58, ffa=124, bua=-46, bfa=34, nod=6, torso=1, lift=9 * abs(math.sin((t - T2 - 1.6) * 5)) * (t > T2 + 1.6))
    P = hold(t, E) if t < T1 else E.mix(E.mix(hold(t, E), step, (t - T1) / 0.3) if t < T1 + 0.7 else give, proud, (t - T2) / 0.8)
    P["x"] = x; J = E.joints(P); hx, hy = J["fha"]
    if t < T1 + 0.9 or t > T2: fan(cr, hx + 4, hy - 4, 5 if t < T2 else 3)
    else:   # the notes are tucked under the back arm while the coins go in
        bx, by = J["bha"]; fan(cr, bx - 4, by - 6, 3)
    for i in range(3):
        u = (t - (T1 + 0.9 + i * 0.75)) / 0.4
        if 0 < u < 1: coin(cr, E.lerp(hx + 6, PX, u), E.lerp(hy + 4, STOP - 106, u * u) - 26 * math.sin(math.pi * u))
        elif u <= 0 and t > T1 + 0.75 and i == saved: coin(cr, hx + 6, hy + 2)
    m = E.clamp(0.25 + 0.3 * E.ease((t - T1 - 1.0) / 1.5) + 0.55 * done)
    face = dict(brow=-0.05 + 0.1 * m, mouth=0.3 + 0.6 * m, lx=8, ly=2 - 2 * m + 5 * (1 - done) * E.ease((t - T1) / 0.5), eyes="happy" if t > T2 + 1.4 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    tk = E.pop(t, T2 + 0.5)
    if tk > 0:
        cx, cy = PX, STOP - 170
        cr.arc(cx, cy, 34 * tk, 0, 2 * math.pi); cr.set_source_rgb(0.20, 0.66, 0.38); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(8 * tk); cr.set_line_cap(1); cr.set_line_join(1)
        cr.move_to(cx - 15 * tk, cy + 1 * tk); cr.line_to(cx - 4 * tk, cy + 12 * tk); cr.line_to(cx + 16 * tk, cy - 12 * tk); cr.stroke()
    if t > T2 + 1.2: E.sparkles(cr, PX, STOP - 60, t - T2 - 1.2, n=7)
    E.leaves(cr, t); E.birds(cr, t)

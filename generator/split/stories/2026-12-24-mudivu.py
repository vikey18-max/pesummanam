"""When a decision has to be made (thinking pattern, 13:00 slot, 24 Dec 2026).
Idea (well established, stated simply): going round and round in thought without ending keeps a person stuck;
writing the options down and taking one small step breaks the loop.
Same start: a person stands at a signpost with two arrows, hand on chin, one question mark above the head.
Top: the question marks multiply and a thought tangle grows; an hourglass runs out and the person is still on the same spot, holding the head.
Bottom: the person writes the two options on a notepad, one side gets circled, the matching arrow lights up green
and the person walks that way and arrives with an arm raised.
Props of its own: two-arrow signpost and question mark (both), thought tangle and hourglass (top), two-column notepad and glowing green arrow (bottom).
"""
import math

TITLE = "முடிவெடுக்க வேண்டியபோது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("முடிவில்லாமல் ", WHITE), ("யோசிக்கிறார்", RED)], [("அதே இடத்தில் ", WHITE), ("நிற்கிறார்", RED)]]
BOT = [[("நன்மை தீமைகளை ", WHITE), ("எழுதிப்", GREEN), (" பார்க்கிறார்", WHITE)], [("ஒரு வழியில் ", WHITE), ("துணிந்து", GREEN), (" நடக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1076)

X0, SX = 390, 650     # figure x, signpost x


def board(cr, x, y, d, fill, edge, lw=4):
    """An arrow board pointing right (d=1) or left (d=-1), starting at the post."""
    cr.move_to(x - 14 * d, y - 30); cr.line_to(x + 120 * d, y - 30); cr.line_to(x + 160 * d, y); cr.line_to(x + 120 * d, y + 30); cr.line_to(x - 14 * d, y + 30); cr.close_path()
    cr.set_source_rgba(*fill); cr.fill_preserve(); cr.set_source_rgba(*edge); cr.set_line_width(lw); cr.set_line_join(1); cr.stroke()


def signpost(cr, dark, glow=0.0):
    post = (0.09, 0.12, 0.17) if dark else (0.42, 0.30, 0.19)
    cr.set_source_rgb(*post); cr.set_line_width(16); cr.set_line_cap(1); cr.move_to(SX, 740); cr.line_to(SX, 318); cr.stroke()
    wood = (0.36, 0.42, 0.52, 1) if dark else (0.80, 0.62, 0.40, 1); edge = (0.72, 0.80, 0.92, 0.9) if dark else (0.30, 0.20, 0.12, 1)
    board(cr, SX, 470, -1, wood, edge)
    if glow > 0:
        import cairocffi as cairo
        g = cairo.RadialGradient(SX + 80, 372, 10, SX + 80, 372, 200); g.add_color_stop_rgba(0, 0.55, 1, 0.65, 0.6 * glow); g.add_color_stop_rgba(1, 0.55, 1, 0.65, 0); cr.set_source(g); cr.arc(SX + 80, 372, 200, 0, 2 * math.pi); cr.fill()
    w = tuple(wood[i] + ((0.30, 0.76, 0.46, 1)[i] - wood[i]) * glow for i in range(4))
    board(cr, SX, 372, 1, w, edge)


def qmark(cr, x, y, s, col, a=1.0):
    if s <= 0 or a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_source_rgba(*col, a); cr.set_line_width(9); cr.set_line_cap(1); cr.set_line_join(1)
    cr.new_path(); cr.arc(0, -22, 17, math.pi, 0.5 * math.pi); cr.line_to(0, 14); cr.stroke(); cr.arc(0, 34, 6.5, 0, 2 * math.pi); cr.fill()
    cr.restore()


def tangle(cr, cx, cy, prog, a=1.0):
    """A knotted line of thought that keeps growing."""
    if prog <= 0: return
    n = int(260 * prog); cr.set_source_rgba(0.80, 0.84, 0.92, 0.85 * a); cr.set_line_width(5); cr.set_line_cap(1); cr.set_line_join(1); cr.new_path()
    for i in range(n + 1):
        u = i * 0.085
        cr.line_to(cx + 112 * (0.62 * math.sin(3 * u) + 0.38 * math.sin(7 * u + 1)), cy + 62 * (0.6 * math.cos(2 * u) + 0.4 * math.cos(5 * u + 0.5)))
    cr.stroke()


def hourglass(cr, x, s, frac):
    """Hourglass on the ground; frac 0..1 is how much sand has run down."""
    if s <= 0: return
    cr.save(); cr.translate(x, 740); cr.scale(s, s)
    def glass():
        cr.move_to(-40, -128); cr.line_to(40, -128); cr.line_to(5, -68); cr.line_to(40, -8); cr.line_to(-40, -8); cr.line_to(-5, -68); cr.close_path()
    glass(); cr.set_source_rgba(0.80, 0.88, 1.0, 0.22); cr.fill()
    cr.save(); glass(); cr.clip(); cr.set_source_rgb(0.95, 0.78, 0.36)
    cr.rectangle(-45, -128 + 60 * frac, 90, 60 * (1 - frac)); cr.fill()          # sand left on top
    cr.rectangle(-45, -8 - 46 * frac, 90, 46 * frac); cr.fill()                  # sand at the bottom
    if 0.02 < frac < 0.98: cr.rectangle(-2, -70, 4, 62); cr.fill()
    cr.restore()
    glass(); cr.set_source_rgba(0.80, 0.88, 1.0, 0.9); cr.set_line_width(4); cr.set_line_join(1); cr.stroke()
    cr.set_source_rgb(0.62, 0.70, 0.82); cr.set_line_width(11); cr.set_line_cap(1)
    for y in (-134, -2): cr.move_to(-48, y); cr.line_to(48, y); cr.stroke()
    cr.restore()


def notepad(cr, x, y, rot, prog, pick):
    """Notepad with a plus column and a minus column; `pick` circles the plus side."""
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    cr.rectangle(-62, -76, 124, 152); cr.set_source_rgb(0.99, 0.98, 0.94); cr.fill_preserve(); cr.set_source_rgb(0.08, 0.08, 0.1); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgb(0.35, 0.38, 0.45); cr.set_line_width(3); cr.move_to(0, -62); cr.line_to(0, 64); cr.stroke(); cr.set_line_cap(1)
    cr.set_source_rgb(0.16, 0.62, 0.36); cr.set_line_width(7); cr.move_to(-42, -50); cr.line_to(-20, -50); cr.move_to(-31, -61); cr.line_to(-31, -39); cr.stroke()
    cr.set_source_rgb(0.86, 0.26, 0.24); cr.move_to(20, -50); cr.line_to(42, -50); cr.stroke()
    cr.set_line_width(5)
    for i in range(4):
        a = max(0.0, min(1.0, prog * 4 - i))
        cr.set_source_rgba(0.16, 0.62, 0.36, 0.9); cr.move_to(-50, -22 + i * 22); cr.line_to(-50 + 38 * a, -22 + i * 22); cr.stroke()
        b = max(0.0, min(1.0, prog * 4 - i - 0.5)) * (1 if i < 2 else 0)
        cr.set_source_rgba(0.86, 0.26, 0.24, 0.9); cr.move_to(12, -22 + i * 22); cr.line_to(12 + 38 * b, -22 + i * 22); cr.stroke()
    if pick > 0:
        cr.set_source_rgb(0.16, 0.66, 0.36); cr.set_line_width(6); cr.save(); cr.translate(-31, 4); cr.scale(0.62, 1.0); cr.new_path(); cr.arc(0, 0, 70, -0.5 * math.pi, -0.5 * math.pi + 2 * math.pi * pick); cr.restore(); cr.stroke()
    cr.restore()


def think(t, E): return E.pose(x=X0, fua=34, ffa=176 + 3 * math.sin(t * 2.2), nod=-4 + 3 * math.sin(t * 1.4), torso=-2)


def top(cr, t, E):   # thinks without end, then is still standing on the same spot
    signpost(cr, True)
    stuck = E.ease((t - T2) / 0.8)
    hourglass(cr, 180, E.pop(t, T1 + 0.3, 0.35), E.clamp((t - T1 - 0.6) / 6.2))
    hold = E.pose(x=X0, fua=138, ffa=203, bua=-140, bfa=-203, nod=-16 + 3 * math.sin(t * 7), torso=-9, fth=12, fsh=-12, bth=-8, bsh=-20)
    J = E.joints(E.mix(think(t, E), hold, (t - T2) / 0.8))
    swing = E.clamp((t - T1) / 0.5) * (1 - stuck)
    sad = E.clamp((t - T1) / 2.0)
    face = dict(brow=-0.3 - 0.4 * sad - 0.3 * stuck, mouth=-0.15 - 0.35 * sad - 0.45 * stuck, lx=7 + 11 * math.sin(t * 2.6) * swing, ly=1 + 6 * stuck, eyes="closed" if t > T2 + 1.3 else "open")
    hx, hy = J["head"]
    tangle(cr, hx + 10, 262, E.clamp((t - T1 - 0.2) / 5.5))
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    qmark(cr, hx + 112, hy - 62 + 5 * math.sin(t * 3), 1.0, (1, 0.92, 0.62))
    for i, (dx, dy) in enumerate(((-118, -30), (-190, -95), (-165, 70), (-105, 170))):
        qmark(cr, hx + dx + 6 * math.sin(t * 2.4 + i), hy + dy + 7 * math.sin(t * 3.1 + i * 2), 0.9 * E.pop(t, T1 + 0.4 + i * 0.6), (1.0, 0.50, 0.45))
    E.rain(cr, t)


def bottom(cr, t, E):   # writes the good and the bad down, then walks one way with courage
    go = E.ease((t - T2) / 0.6)
    E.rays(cr, t, go)
    signpost(cr, False, glow=E.ease((t - T2 + 0.2) / 0.6))
    wr = E.ease((t - T1) / 0.6)
    write = E.pose(x=X0, fua=62, ffa=128, bua=-40, bfa=-118 + 6 * math.sin(t * 11) * (t < T2 - 0.9), nod=-9, torso=-3)
    x = E.lerp(X0, 905, E.clamp((t - T2 - 0.2) / 2.3)); arrived = E.ease((t - T2 - 2.5) / 0.4)
    stride = E.walk(x, (t - T2) * 7.5, amp=22); stride.update(fua=84, ffa=88, bua=-20, bfa=-6)
    win = E.pose(x=x, fua=158, ffa=150, bua=-26, bfa=-38, nod=4, torso=1, lift=12 * abs(math.sin((t - T2 - 2.9) * 6)) * (t > T2 + 2.9))
    if t < T2: P = E.mix(think(t, E), write, wr)
    else: P = E.mix(E.mix(write, stride, (t - T2) / 0.3), win, arrived); P["x"] = x
    J = E.joints(P); hx, hy = J["fha"]
    if t > T1 and go < 1:
        cr.push_group(); notepad(cr, hx + 44, hy - 62, -0.10, E.clamp((t - T1 - 0.5) / 2.2), E.clamp((t - T2 + 0.9) / 0.6)); cr.pop_group_to_source(); cr.paint_with_alpha(wr * (1 - go))
    m = E.clamp(0.35 * wr + 0.3 * E.clamp((t - T2 + 0.9) / 0.6) + 0.5 * go)
    face = dict(brow=-0.3 + 0.4 * m, mouth=-0.15 + 1.05 * m, lx=8, ly=1 + 3 * wr * (1 - go), eyes="happy" if t > T2 + 2.8 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    if t < T1 + 0.5: qmark(cr, J["head"][0] + 112, J["head"][1] - 62 + 5 * math.sin(t * 3), 1.0, (0.36, 0.30, 0.24), 1 - E.ease((t - T1) / 0.4))
    if t > T2 + 2.9: E.sparkles(cr, hx, hy - 50, t - T2 - 2.9, n=7)
    E.leaves(cr, t); E.birds(cr, t)

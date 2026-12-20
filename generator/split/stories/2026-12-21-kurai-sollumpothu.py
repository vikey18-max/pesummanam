"""When someone criticises you (thinking pattern, 13:00 slot, 21 Dec 2026).
Idea, stated simply: taking a remark about one thing as a verdict on your whole self hurts; picking out the useful part helps.
Same start: another person points and a speech bubble full of scribbles hangs in the air.
Top: the bubble turns red and spiky, he hugs himself, then sits on the ground while small copies circle his head.
Bottom: he takes the bubble in his hand, finds the one green line in it (a star), lets the rest float away and climbs steps with the star.
Props of its own: the scribble speech bubble, the second person, the star and the steps (bottom), the circling mini bubbles (top).
"""
import math

TITLE = "யாராவது குறை சொல்லும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("தன்னையே ", WHITE), ("தாக்கியதாக ", RED), ("நினைக்கிறார்", WHITE)], [("அதையே நினைத்து ", WHITE), ("வருந்துகிறார்", RED)]]
BOT = [[("பயனுள்ளதை ", GREEN), ("மட்டும் எடுக்கிறார்", WHITE)], [("தன்னை ", WHITE), ("மேம்படுத்துகிறார்", GREEN)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1067)

STAND = dict(x=400, nod=2, torso=0, fua=10, ffa=20)
FACE0 = dict(brow=-0.2, mouth=-0.1, lx=9, ly=0)
B0 = (740, 330)          # where the bubble hangs at the start
GSTAR = (0.20, 0.74, 0.42)


def lerp(a, b, u): return a + (b - a) * u


def bubble(cr, x, y, s, a=1.0, red=0.0, tail=1.0, green=0.0, spikes=0.0, t=0.0, lines=True):
    """Speech bubble with scribbled lines. red 0..1 turns it into a hurtful one, green 0..1 lights up the useful middle line."""
    if s <= 0.02 or a <= 0.02: return
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_join(1); cr.set_line_cap(1)
    fill = tuple(lerp(p, q, red) for p, q in zip((0.95, 0.96, 0.98), (0.84, 0.22, 0.20)))
    if spikes > 0:
        cr.set_source_rgba(*fill, a)
        for i in range(14):
            ang = i * math.pi / 7 + 0.15 * math.sin(t * 7); c, sn = math.cos(ang), math.sin(ang) * 0.72; L = 1 + (0.30 + 0.06 * math.sin(t * 9 + i)) * spikes
            cr.move_to(92 * math.cos(ang - 0.16), 66 * math.sin(ang - 0.16)); cr.line_to(92 * c * L, 92 * sn * L); cr.line_to(92 * math.cos(ang + 0.16), 66 * math.sin(ang + 0.16)); cr.close_path(); cr.fill()

    def shape():
        cr.new_path(); cr.save(); cr.scale(1, 0.72); cr.arc(0, 0, 92, 0, 2 * math.pi); cr.restore(); cr.close_path()
        if abs(tail) > 0.15: cr.move_to(tail * 28, 52); cr.line_to(tail * 88, 104); cr.line_to(tail * 64, 36); cr.close_path()
    shape(); cr.set_source_rgba(0.06, 0.07, 0.10, a); cr.set_line_width(9); cr.stroke()
    shape(); cr.set_source_rgba(*fill, a); cr.fill()
    if lines:
        for j, yy in enumerate((-26, 0, 26)):
            g = green if j == 1 else 0.0
            col = tuple(lerp(lerp(p, 1.0, red), q, g) for p, q in zip((0.32, 0.35, 0.42), GSTAR))
            cr.set_source_rgba(*col, a * (1 if j == 1 else 1 - 0.55 * green)); cr.set_line_width(6 + 3 * g)
            w = 52 - 10 * abs(j - 1); n = 7
            for k in range(n + 1): (cr.move_to if k == 0 else cr.line_to)(-w + 2 * w * k / n, yy + (7 if k % 2 else -7))
            cr.stroke()
    cr.restore()


def other(cr, t, E, dark):
    """The person who criticises: points, then walks away."""
    kw = dict(head_fill=E.HEAD_DARK, rim=E.RIM) if dark else dict(head_fill=(0.93, 0.90, 0.84))
    tw = t - T1 - 0.3; face = dict(brow=0.1, mouth=-0.25, lx=8, ly=0)
    if tw <= 0:
        P = E.pose(x=960, fua=78, ffa=88 + 7 * math.sin(t * 8), torso=-3, nod=-3); J = E.joints(P)
        cr.save(); cr.translate(2 * 960, 0); cr.scale(-1, 1); E.draw_fig(cr, J, face, **kw); cr.restore()
    elif tw < 1.4:
        E.draw_fig(cr, E.joints(E.walk(960 + 330 * tw / 1.4, t * 7, amp=20)), face, **kw)


def top(cr, t, E):   # takes it as an attack on himself, then keeps going over it
    E.lamp(cr, on=E.ease((t - T2 - 0.8) / 0.8), x=110)
    other(cr, t, E, True)
    hit = E.ease((t - T1) / 0.45); down = E.ease((t - T2 - 0.2) / 0.8)
    hug = E.pose(x=385, torso=7, nod=-14, fua=22, ffa=-105, bua=-18, bfa=100)                                    # arms wrapped around himself
    crouch = E.pose(x=370, torso=-12, nod=-22, fth=150, fsh=12, bth=140, bsh=8, fua=60, ffa=-20, bua=50, bfa=-10)   # sitting on the ground, hugging his knees
    P = E.mix(E.mix(E.pose(**STAND), hug, (t - T1) / 0.45), crouch, (t - T2 - 0.2) / 0.8)
    J = E.joints(P)
    face = dict(brow=-0.2 - 0.8 * hit, mouth=-0.1 - 0.8 * hit, lx=9, ly=6 * down, eyes="closed" if t > T2 + 1.2 else "open")
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    bx, by = lerp(B0[0], 590, hit), lerp(B0[1] + 6 * math.sin(t * 3), 370, hit)
    bubble(cr, bx, by, 1 + 0.12 * hit + 0.03 * hit * math.sin(t * 8), a=1 - down, red=hit, tail=lerp(1, -1, hit), spikes=hit, t=t)
    hx, hy = J["head"]
    for i in range(3):   # the same words going round and round
        a = t * 1.7 + i * 2.094
        bubble(cr, hx + 150 * math.cos(a), hy - 70 - 62 * abs(math.sin(a)), 0.40 * E.pop(t, T2 + 1.0 + i * 0.3), red=1, tail=0, spikes=0.6, t=t + i)
    E.rain(cr, t)


def bottom(cr, t, E):   # keeps only the useful part, then grows with it
    E.rays(cr, t, E.ease((t - T2 - 1.5) / 1.2))
    g = E.ease((t - T2) / 0.5)                                    # steps rise out of the ground
    for x0, h in ((560, 54), (740, 108)):
        if g > 0:
            cr.set_source_rgb(0.47, 0.35, 0.23); cr.rectangle(x0, 740 - h * g, 1080 - x0, h * g); cr.fill()
            cr.set_source_rgba(1, 0.95, 0.8, 0.55); cr.rectangle(x0, 740 - h * g, 1080 - x0, 5); cr.fill()
    other(cr, t, E, False)
    tg, tl, tc, te = T1 + 1.7, T1 + 2.3, T2 + 0.3, T2 + 2.5      # star comes out, bubble let go, climb starts, on the top step
    hold = E.pose(x=400, fua=72, ffa=100, nod=-2, torso=-1, bua=-14, bfa=-6)                     # holds the bubble and looks at it
    keep = E.pose(x=400, fua=14, ffa=24, nod=0, torso=0, bua=60, bfa=140)                        # star held at the chest
    proud = E.pose(x=830, fua=50, ffa=-50, bua=-50, bfa=50, torso=1, nod=3, fth=14, bth=-14)     # hands on the hips
    gy = 740
    if t < tl: P = E.mix(E.mix(E.pose(**STAND), hold, (t - T1) / 0.5), E.mix(hold, E.pose(x=400, fua=72, ffa=100, bua=60, bfa=140), 1), (t - tg) / 0.4)
    elif t < tc: P = E.mix(E.pose(x=400, fua=72, ffa=100, bua=60, bfa=140), keep, (t - tl) / 0.4)
    else:
        u = E.clamp((t - tc) / (te - tc)); x = lerp(400, 830, u); gy = 740 - 54 * E.ease((x - 520) / 70) - 54 * E.ease((x - 700) / 70)
        wk = E.walk(x, t * 7, amp=20, torso=-3); wk.update(bua=60, bfa=140)
        P = E.mix(wk, proud, (t - te + 0.15) / 0.4)
    J = E.joints(P, gy=gy)
    take = E.ease((t - T1) / 0.5); fin = E.ease((t - te - 0.1) / 0.5)
    m = E.clamp(0.25 * take + 0.3 * E.ease((t - tg) / 0.5) + 0.5 * fin)
    face = dict(brow=-0.2 + 0.3 * m, mouth=-0.1 + 1.1 * m, lx=9, ly=0, eyes="happy" if t > te + 0.4 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    # the bubble: comes to the hand, the useful line lights up, the rest floats away
    hx, hy = J["fha"]; away = E.ease((t - tl) / 1.3)
    bx, by = lerp(B0[0], 400 + 185, take) + 150 * away, lerp(B0[1] + 6 * math.sin(t * 3), 372, take) - 190 * away
    out = E.ease((t - tg) / 0.5)
    bubble(cr, bx, by, 1 - 0.18 * take, a=1 - away, tail=1 - take, green=E.ease((t - T1 - 0.8) / 0.5) * (1 - out))
    # the star: out of the bubble -> held at the chest -> floats beside the head on the climb -> settles on the chest
    if t > tg:
        cx, cy = J["bha"][0] + 6, J["bha"][1] - 34
        sx, sy = lerp(bx, cx, out), lerp(by, cy, out) - 40 * math.sin(math.pi * out)
        rise = E.ease((t - tc) / 0.5) * (1 - fin)
        sx, sy = lerp(sx, J["head"][0] + 84, rise), lerp(sy, J["head"][1] - 92 + 8 * math.sin(t * 4), rise)
        sx, sy = lerp(sx, J["sh"][0] + 2, fin), lerp(sy, J["sh"][1] + 30, fin)
        r = lerp(lerp(12, 34, out), 22, fin)
        import cairocffi as cairo
        gl = cairo.RadialGradient(sx, sy, 4, sx, sy, 120); gl.add_color_stop_rgba(0, 0.55, 1, 0.65, 0.55); gl.add_color_stop_rgba(1, 0.55, 1, 0.65, 0); cr.set_source(gl); cr.arc(sx, sy, 120, 0, 2 * math.pi); cr.fill()
        E.star(cr, sx, sy, r * (1 + 0.06 * math.sin(t * 6)), GSTAR, 1.0, 0.12 * math.sin(t * 2))
        if fin > 0.8: E.sparkles(cr, J["head"][0], J["head"][1] + 20, t - te)
    E.leaves(cr, t); E.birds(cr, t)

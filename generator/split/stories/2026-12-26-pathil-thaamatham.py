"""When a reply is late (thinking pattern, 13:00 slot, 26 Dec 2026). The habit shown is jumping to conclusions
(mind reading) against thinking of other possible explanations; no treatment claims.
Same start: a person holds a phone; a big chat window shows the message they sent and a clock ticking where the answer should be.
Top: imagines the worst (thought cloud with an angry face), then sits hunched while waves of worry rise around the legs.
Bottom: thinks of ordinary reasons (bubbles with a briefcase, a cooking pot and a bus), then sits down and calmly reads a book;
at the end the reply arrives with a heart.
Props of its own: the chat window with the waiting clock (both), the angry-face cloud and the worry waves (top),
the three reason bubbles, the book and the reply bubble (bottom).
"""
import math

TITLE = "பதில் வரத் தாமதமாகும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("தவறாகவே ", RED), ("கற்பனை செய்கிறார்", WHITE)], [("கவலையில் ", RED), ("மூழ்குகிறார்", WHITE)]]
BOT = [[("வேறு ", WHITE), ("காரணங்களை ", GREEN), ("யோசிக்கிறார்", WHITE)], [("பொறுமையாகக் ", GREEN), ("காத்திருக்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("curious", 1082)

PX0, PY0, PW, PH = 660, 292, 350, 290      # chat window
BX0, BX1 = 280, 470                        # the block to sit on
XS, XSIT = 505, 420                        # standing and sitting hip x


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def chat(cr, t, dark, spin=1.0, dim=0.0, reply=0.0):
    """Chat window: the sent message (top right) and, below it, a clock ticking where the answer should be, or the reply."""
    a = 1 - 0.45 * dim
    rrect(cr, PX0, PY0, PW, PH, 26); cr.set_source_rgba(*((0.16, 0.21, 0.29) if dark else (1.0, 0.99, 0.95)), 0.96 * a); cr.fill_preserve()
    cr.set_source_rgba(*((0.50, 0.60, 0.74) if dark else (0.45, 0.33, 0.22)), a); cr.set_line_width(5); cr.stroke()
    # header: a small round contact picture and a name line
    cr.set_source_rgba(*((0.45, 0.54, 0.66) if dark else (0.93, 0.72, 0.40)), a); cr.arc(PX0 + 44, PY0 + 40, 19, 0, 2 * math.pi); cr.fill()
    cr.set_line_cap(1); cr.set_line_width(9); cr.move_to(PX0 + 78, PY0 + 40); cr.line_to(PX0 + 190, PY0 + 40); cr.stroke()
    cr.set_line_width(2); cr.move_to(PX0 + 14, PY0 + 72); cr.line_to(PX0 + PW - 14, PY0 + 72); cr.stroke()
    # the sent message
    rrect(cr, PX0 + 124, PY0 + 90, 204, 74, 20); cr.set_source_rgba(*((0.30, 0.42, 0.58) if dark else (0.55, 0.78, 0.95)), a); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.set_line_width(7)
    cr.move_to(PX0 + 146, PY0 + 116); cr.line_to(PX0 + 300, PY0 + 116); cr.move_to(PX0 + 146, PY0 + 140); cr.line_to(PX0 + 240, PY0 + 140); cr.stroke()
    cr.set_line_width(4); cr.set_line_join(1)
    for dx in (0, 11): cr.move_to(PX0 + 276 + dx, PY0 + 140); cr.line_to(PX0 + 282 + dx, PY0 + 147); cr.line_to(PX0 + 294 + dx, PY0 + 132); cr.stroke()
    cx, cy = PX0 + 70, PY0 + 222
    if reply < 1:                                   # the waiting clock
        w = (1 - reply) * a
        cr.set_source_rgba(*((0.82, 0.86, 0.92) if dark else (1, 1, 1)), w); cr.arc(cx, cy, 36, 0, 2 * math.pi); cr.fill_preserve()
        cr.set_source_rgba(*((0.10, 0.12, 0.16) if dark else (0.35, 0.25, 0.16)), w); cr.set_line_width(5); cr.stroke()
        ang = t * 2.2 * spin; cr.set_line_width(5)
        cr.move_to(cx, cy); cr.line_to(cx + 25 * math.sin(ang), cy - 25 * math.cos(ang)); cr.stroke()
        cr.move_to(cx, cy); cr.line_to(cx + 15 * math.sin(ang / 12), cy - 15 * math.cos(ang / 12)); cr.stroke()
        for i in range(3):                          # three waiting dots
            k = 0.5 + 0.5 * math.sin(t * 5 * spin - i * 0.9); cr.set_source_rgba(*((0.62, 0.70, 0.82) if dark else (0.62, 0.50, 0.38)), w * (0.35 + 0.65 * k))
            cr.arc(cx + 78 + i * 34, cy - 6 * k, 9, 0, 2 * math.pi); cr.fill()
    if reply > 0:                                   # the answer arrives
        cr.save(); cr.translate(PX0 + 24, PY0 + 222); cr.scale(reply, reply)
        rrect(cr, 0, -40, 214, 80, 20); cr.set_source_rgb(0.30, 0.74, 0.46); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.95); cr.set_line_width(7); cr.move_to(22, -12); cr.line_to(128, -12); cr.move_to(22, 12); cr.line_to(92, 12); cr.stroke()
        cr.restore()


def phone(cr, x, y, rot, dark, glow=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    if glow > 0:
        import cairocffi as cairo
        g = cairo.RadialGradient(0, 0, 6, 0, 0, 90); g.add_color_stop_rgba(0, 0.5, 1, 0.65, 0.7 * glow); g.add_color_stop_rgba(1, 0.5, 1, 0.65, 0); cr.set_source(g); cr.arc(0, 0, 90, 0, 2 * math.pi); cr.fill()
    rrect(cr, -19, -34, 38, 68, 8); cr.set_source_rgb(0.06, 0.07, 0.10); cr.fill_preserve(); cr.set_source_rgb(*((0.62, 0.70, 0.82) if dark else (0.20, 0.16, 0.14))); cr.set_line_width(3); cr.stroke()
    rrect(cr, -14, -27, 28, 50, 4); cr.set_source_rgb(*((0.50, 0.64, 0.84) if dark else (0.70, 0.86, 0.98))); cr.fill()
    cr.restore()


def cloud(cr, x, y, s, fill, tail=1):
    """Thought cloud with two small trailing puffs towards the lower right (tail=1) ."""
    if s <= 0: return
    cr.set_source_rgba(*fill)
    for dx, dy, r in ((-52, 8, 46), (-8, -26, 56), (46, -4, 48), (10, 28, 50), (-30, 30, 40)): cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); cr.fill()
    cr.arc(x + 84 * s * tail, y + 70 * s, 15 * s, 0, 2 * math.pi); cr.fill(); cr.arc(x + 112 * s * tail, y + 98 * s, 9 * s, 0, 2 * math.pi); cr.fill()


def angry_face(cr, x, y, s, a):
    cr.set_source_rgba(0.90, 0.30, 0.26, a); cr.arc(x, y, 40 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(6 * s); cr.set_line_cap(1)
    for sg in (-1, 1):
        cr.move_to(x + sg * 24 * s, y - 20 * s); cr.line_to(x + sg * 7 * s, y - 10 * s); cr.stroke()
        cr.arc(x + sg * 15 * s, y - 2 * s, 4.5 * s, 0, 2 * math.pi); cr.fill()
    cr.arc(x, y + 30 * s, 15 * s, 1.2 * math.pi, 1.8 * math.pi); cr.stroke()


def waves(cr, t, level):
    """Dark water of worry rising from the ground; level 0..1."""
    if level <= 0: return
    for k, (col, ph) in enumerate((((0.20, 0.30, 0.46, 0.80), 0.0), ((0.12, 0.19, 0.31, 0.88), 1.8))):
        top_y = 742 - level * (84 - 30 * k)
        cr.move_to(0, 760); cr.line_to(0, top_y)
        for x in range(0, 1100, 20): cr.line_to(x, top_y + 10 * math.sin(x / 62 + t * (2.4 - k * 0.7) + ph) + 5 * math.sin(x / 23 - t * 3 + ph))
        cr.line_to(1080, 760); cr.close_path(); cr.set_source_rgba(*col); cr.fill()
        cr.set_source_rgba(0.62, 0.74, 0.90, 0.5 * level); cr.set_line_width(3); cr.set_line_cap(1)
        for i in range(6):
            x = (i * 190 + 60 + 90 * k + 30 * math.sin(t + i)) % 1080; y = top_y + 10 * math.sin(x / 62 + t * (2.4 - k * 0.7) + ph) - 2
            cr.move_to(x - 16, y); cr.curve_to(x - 6, y - 7, x + 6, y - 7, x + 16, y); cr.stroke()


def icon(cr, kind, x, y, s):
    """Round white bubble with a small everyday icon: 0 briefcase (at work), 1 cooking pot (busy at home), 2 bus (travelling)."""
    if s <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgb(1, 1, 1); cr.arc(0, 0, 56, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(0.20, 0.62, 0.38); cr.set_line_width(5); cr.stroke()
    cr.set_line_cap(1); cr.set_line_join(1)
    if kind == 0:
        rrect(cr, -30, -14, 60, 42, 7); cr.set_source_rgb(0.55, 0.36, 0.20); cr.fill()
        cr.set_source_rgb(0.55, 0.36, 0.20); cr.set_line_width(6); cr.move_to(-12, -14); cr.line_to(-12, -26); cr.line_to(12, -26); cr.line_to(12, -14); cr.stroke()
        cr.set_source_rgb(0.98, 0.84, 0.40); cr.rectangle(-6, 0, 12, 10); cr.fill()
    elif kind == 1:
        cr.set_source_rgb(0.40, 0.44, 0.52); cr.move_to(-28, -4); cr.line_to(28, -4); cr.line_to(24, 22); cr.curve_to(22, 30, -22, 30, -24, 22); cr.close_path(); cr.fill()
        cr.set_line_width(7); cr.move_to(-34, -6); cr.line_to(34, -6); cr.stroke(); cr.move_to(-38, 4); cr.line_to(-28, 4); cr.move_to(28, 4); cr.line_to(38, 4); cr.stroke()
        cr.set_source_rgb(0.70, 0.74, 0.80); cr.set_line_width(4)
        for dx in (-12, 2, 16): cr.move_to(dx, -16); cr.curve_to(dx - 7, -24, dx + 7, -30, dx, -38); cr.stroke()
    else:
        rrect(cr, -36, -24, 72, 44, 9); cr.set_source_rgb(0.95, 0.62, 0.22); cr.fill()
        cr.set_source_rgb(0.80, 0.92, 1.0)
        for dx in (-28, -8, 12): cr.rectangle(dx, -16, 15, 14); cr.fill()
        cr.set_source_rgb(0.15, 0.15, 0.18)
        for dx in (-20, 20): cr.arc(dx, 22, 9, 0, 2 * math.pi); cr.fill()
    cr.restore()


def book(cr, x, y, s=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for sg, col in ((-1, (0.98, 0.97, 0.92)), (1, (1, 1, 0.97))):
        cr.move_to(0, -26); cr.curve_to(sg * 16, -38, sg * 36, -38, sg * 50, -30); cr.line_to(sg * 50, 22); cr.curve_to(sg * 36, 14, sg * 16, 14, 0, 26); cr.close_path()
        cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(0.20, 0.45, 0.62); cr.set_line_width(5); cr.set_line_join(1); cr.stroke()
        cr.set_source_rgba(0.35, 0.40, 0.48, 0.8); cr.set_line_width(3); cr.set_line_cap(1)
        for i in range(3): cr.move_to(sg * 10, -18 + i * 12); cr.line_to(sg * 40, -24 + i * 12); cr.stroke()
    cr.restore()


START = dict(x=XS, torso=-3, nod=-8, fua=48, ffa=118, bua=-10, bfa=8)


def top(cr, t, E):   # imagines the worst, then sinks into worry
    E.lamp(cr, on=0.7 - 0.5 * E.ease((t - T2 - 0.8) / 1.5), x=20)
    sink = E.ease((t - T2 - 0.9) / 2.2)
    chat(cr, t, True, spin=1 + 2.5 * E.ease((t - T1) / 1.0), dim=sink)
    E.block(cr, BX0, BX1)
    fret = E.pose(x=XS, torso=-7, nod=-12 + 3 * math.sin(t * 8), fua=50, ffa=122, bua=-150, bfa=-228)         # free hand goes to the head
    sit = E.pose(x=XSIT, hipy=84, torso=-19, nod=-26, fth=84, fsh=2, bth=76, bsh=-4, fua=44, ffa=84, bua=34, bfa=70)
    P = E.mix(E.mix(E.pose(**START), fret, (t - T1) / 0.5), sit, (t - T2 - 0.2) / 0.9)
    J = E.joints(P); bad = E.clamp((t - T1) / 0.6)
    face = dict(brow=-0.4 - 0.6 * bad, mouth=-0.2 - 0.7 * bad, lx=9, ly=4 + 6 * sink, eyes="closed" if t > T2 + 2.4 else "open")
    hx, hy = J["fha"]; phone(cr, hx + 10, hy - 24, 0.25 + 0.5 * E.ease((t - T2 - 0.2) / 0.9), True)
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    c = E.pop(t, T1 + 0.2, 0.4); grow = E.ease((t - T2) / 1.5)                  # the imagined angry answer
    if c > 0:
        cx, cy = J["head"][0] - 215, max(352, J["head"][1] - 92); s = c * (1 + 0.14 * grow)
        cloud(cr, cx, cy, s, (0.74, 0.79, 0.88, 0.96)); angry_face(cr, cx - 4, cy + 2, s * (1 + 0.06 * math.sin(t * 7)), 1)
        cr.set_source_rgba(0.95, 0.36, 0.32, E.clamp((t - T1 - 0.6) / 0.3)); cr.set_line_width(7); cr.set_line_cap(1)         # red anger marks
        for i in range(3):
            a = -2.4 + i * 0.5; r0, r1 = 54 * s, (70 + 8 * math.sin(t * 9 + i)) * s
            cr.move_to(cx - 4 + r0 * math.cos(a), cy + r0 * math.sin(a)); cr.line_to(cx - 4 + r1 * math.cos(a), cy + r1 * math.sin(a)); cr.stroke()
    waves(cr, t, sink)
    E.rain(cr, t)


def bottom(cr, t, E):   # thinks of ordinary reasons, then waits calmly
    tr = T2 + 2.6                                                               # the reply arrives
    rep = E.pop(t, tr, 0.4)
    E.rays(cr, t, E.ease((t - T2) / 1.5))
    chat(cr, t, False, reply=rep)
    if rep > 0: E.heart(cr, PX0 + 196, PY0 + 222, 20 * rep, 1, col=(1, 1, 1))
    E.block(cr, BX0, BX1, dark=False)
    think = E.pose(x=XS, torso=-1, nod=4, fua=40, ffa=96, bua=36, bfa=152)                                   # phone lowered, free hand to the chin
    readp = E.pose(x=XSIT, hipy=84, torso=-5, nod=-9, fth=84, fsh=2, bth=76, bsh=-4, fua=42, ffa=108, bua=30, bfa=100)
    lookup = E.pose(x=XSIT, hipy=84, torso=-1, nod=2, fth=84, fsh=2, bth=76, bsh=-4, fua=42, ffa=108, bua=30, bfa=100)
    sitd = E.ease((t - T2 - 0.2) / 0.9)
    P = E.mix(E.mix(E.mix(E.pose(**START), think, (t - T1) / 0.5), readp, (t - T2 - 0.2) / 0.9), lookup, (t - tr - 0.1) / 0.4)
    J = E.joints(P); calm = E.ease((t - T1) / 1.0); glad = E.ease((t - tr) / 0.4)
    face = dict(brow=-0.4 + 0.4 * calm, mouth=-0.2 + 0.55 * calm + 0.25 * sitd + 0.4 * glad, lx=9, ly=4 - 4 * calm + 5 * sitd * (1 - glad),
                eyes="happy" if glad > 0.5 else "open")
    hx, hy = J["fha"]
    # the phone is put down on the block while the book comes out
    px, py, pr = E.lerp(hx + 10, 322, sitd), E.lerp(hy - 24, 634, sitd), E.lerp(0.25, math.pi / 2, sitd)
    phone(cr, px, py, pr, False, glow=glad * (0.6 + 0.4 * math.sin(t * 10)))
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    bk = E.ease((t - T2 - 0.7) / 0.5)
    if bk > 0: book(cr, (J["fha"][0] + J["bha"][0]) / 2 + 14, (J["fha"][1] + J["bha"][1]) / 2 - 16, bk)
    fade = 1 - E.ease((t - T2 - 0.1) / 0.6); hd = J["head"]                     # ordinary reasons for the delay
    for i, (dx, dy) in enumerate(((-228, -18), (-150, -138), (-12, -172))):
        icon(cr, i, hd[0] + dx, hd[1] + dy + 6 * math.sin(t * 2.4 + i), E.pop(t, T1 + 0.25 + i * 0.6) * fade)
    if rep > 0: E.sparkles(cr, PX0 + 130, PY0 + 222, t - tr, n=7)
    E.leaves(cr, t); E.birds(cr, t)

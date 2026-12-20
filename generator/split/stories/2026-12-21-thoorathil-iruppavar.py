"""Missing someone who is far away (emotional, 20:00 slot, 21 Dec 2026).
Same start: a person looks at a photo on the phone, a small heart above it.
Top: sinks into a memory (thought cloud with two people), then the phone goes dark, the cloud shows one person alone and he covers his eyes.
Bottom: calls at once (ring waves, an answer bubble with a heart), then talks freely with an open arm while hearts travel between the two bubbles.
Props of its own: the phone, the memory cloud and tears (top), ring waves and heart speech bubbles (bottom).
"""
import math

TITLE = "தூரத்தில் இருப்பவரை நினைக்கும்போது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("நினைவிலேயே ", WHITE), ("மூழ்குகிறார்", RED)], [("தனிமையில் ", RED), ("வாடுகிறார்", WHITE)]]
BOT = [[("உடனே ", WHITE), ("அழைக்கிறார்", GREEN)], [("மனம்விட்டுப் ", GREEN), ("பேசுகிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1068)

START = dict(x=470, fua=40, ffa=112, nod=-12, torso=-2)      # phone held up in front, looking at it
FACE0 = dict(brow=-0.5, mouth=-0.3, lx=9, ly=5)
HEART = (0.90, 0.26, 0.30)


def lerp(a, b, u): return a + (b - a) * u


def phone(cr, x, y, rot, lit, dark):
    import cairocffi as cairo
    if lit > 0.05:
        g = cairo.RadialGradient(x, y, 5, x, y, 110); g.add_color_stop_rgba(0, 0.75, 0.9, 1, 0.35 * lit); g.add_color_stop_rgba(1, 0.75, 0.9, 1, 0); cr.set_source(g); cr.arc(x, y, 110, 0, 2 * math.pi); cr.fill()
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.set_line_join(1)
    cr.rectangle(-23, -40, 46, 80); cr.set_source_rgb(0.07, 0.08, 0.11); cr.fill_preserve(); cr.set_source_rgb(*((0.58, 0.68, 0.80) if dark else (0.05, 0.05, 0.07))); cr.set_line_width(4); cr.stroke()
    cr.rectangle(-17, -32, 34, 58); cr.set_source_rgb(lerp(0.17, 0.80, lit), lerp(0.19, 0.92, lit), lerp(0.24, 1.0, lit)); cr.fill()
    if lit > 0.3:   # the photo of the person he misses
        cr.set_source_rgba(0.22, 0.32, 0.48, lit); cr.arc(0, -12, 8, 0, 2 * math.pi); cr.fill(); cr.arc(0, 18, 14, math.pi, 2 * math.pi); cr.fill()
    cr.restore()


def mini(cr, x, y, a):
    """A tiny person inside the memory cloud."""
    if a <= 0: return
    cr.set_source_rgba(0.13, 0.17, 0.24, a); cr.set_line_width(7); cr.set_line_cap(1)
    cr.arc(x, y - 44, 15, 0, 2 * math.pi); cr.fill()
    for pts in (((x, y - 28), (x, y + 14)), ((x, y + 14), (x - 12, y + 46)), ((x, y + 14), (x + 12, y + 46)), ((x - 20, y), (x, y - 16)), ((x, y - 16), (x + 20, y))):
        cr.move_to(*pts[0]); cr.line_to(*pts[1]); cr.stroke()


def cloud(cr, E, t, s, alone, hx, hy):
    """Thought cloud with a memory of two people together; `alone` 0..1 fades the second person and the heart."""
    if s <= 0.02: return
    cx, cy = 215, 330
    for i, (u, r) in enumerate(((0.15, 11), (0.42, 16), (0.68, 22))):
        cr.set_source_rgba(0.80, 0.86, 0.94, 0.85 * min(1, s)); cr.arc(lerp(hx - 70, cx + 120, u), lerp(hy - 60, cy + 60, u), r * min(1, s), 0, 2 * math.pi); cr.fill()
    cr.save(); cr.translate(cx, cy); cr.scale(s, s); cr.set_source_rgba(lerp(0.80, 0.62, alone), lerp(0.86, 0.68, alone), lerp(0.94, 0.78, alone), 0.92)
    for dx, dy, r in ((-85, 10, 62), (-30, -42, 70), (45, -38, 66), (95, 12, 58), (30, 48, 64), (-40, 46, 60), (0, 0, 80)):
        cr.arc(dx, dy, r, 0, 2 * math.pi); cr.fill()
    mini(cr, -34 + 12 * alone, 8, 1); mini(cr, 34, 8, 1 - alone)
    E.heart(cr, 0, -62 - 4 * math.sin(t * 4), 15, 1 - alone, col=HEART)
    cr.restore()


def talk(cr, E, x, y, s, tail, t):
    """White speech bubble with a heart in it."""
    if s <= 0.02: return
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_join(1)

    def shape():
        cr.new_path(); cr.save(); cr.scale(1, 0.74); cr.arc(0, 0, 84, 0, 2 * math.pi); cr.restore(); cr.close_path()
        cr.move_to(tail * 26, 48); cr.line_to(tail * 84, 98); cr.line_to(tail * 60, 34); cr.close_path()
    shape(); cr.set_source_rgb(0.06, 0.07, 0.10); cr.set_line_width(9); cr.stroke(); shape(); cr.set_source_rgb(1, 0.99, 0.97); cr.fill()
    E.heart(cr, 0, 0, 30 + 3 * math.sin(t * 6), 1, col=HEART)
    cr.restore()


def top(cr, t, E):   # stays inside the memory, then wilts alone
    E.lamp(cr, on=0.6 * E.ease((t - T2 - 0.6) / 0.8), x=800)      # the light falls away from him
    sink = E.pose(x=470, fua=36, ffa=100, nod=-20, torso=-6)
    alone = E.pose(x=470, fua=8, ffa=4, bua=100, bfa=200, nod=-28, torso=-13, fth=14, fsh=-4, bth=-4, bsh=-16)      # phone arm drops, other hand covers the eyes
    s1 = E.ease((t - T1) / 0.6); s2 = E.ease((t - T2) / 0.8)
    J = E.joints(E.mix(E.mix(E.pose(**START), sink, (t - T1) / 0.6), alone, (t - T2) / 0.8))
    hx, hy = J["head"]
    cloud(cr, E, t, E.pop(t, T1 + 0.2, 0.4), E.ease((t - T2 - 0.4) / 1.0), hx, hy)
    face = dict(brow=-0.5 - 0.5 * s1, mouth=-0.3 - 0.6 * s1, lx=9, ly=5 + 3 * s1, eyes="closed" if t > T2 + 0.5 else "open")
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    px, py = J["fha"][0] + lerp(8, 4, s2), J["fha"][1] + lerp(-34, 30, s2)
    phone(cr, px, py, lerp(0.10, 0.35, s2), 1 - s2, True)
    if s1 < 1: E.heart(cr, px + 4, py - 78 - 5 * math.sin(t * 4), 17 + 2 * math.sin(t * 4), 0.95 * (1 - s1), col=HEART)
    if t > T2 + 1.0:   # tears
        for i in range(2):
            u = ((t - T2) * 0.9 + i * 0.5) % 1; x, y = hx + 30 + i * 8, hy + 30 + 110 * u * u
            cr.set_source_rgba(0.66, 0.82, 1.0, 0.9 * (1 - u)); cr.arc(x, y, 7, 0, math.pi); cr.line_to(x, y - 16); cr.close_path(); cr.fill()
    E.rain(cr, t)


def bottom(cr, t, E):   # calls straight away, then talks with an open heart
    E.rays(cr, t, E.ease((t - T2) / 1.2))
    c1 = E.ease((t - T1) / 0.6); c2 = E.ease((t - T2) / 0.7); ans = T1 + 1.7
    call = E.pose(x=470, fua=100, ffa=190, nod=3, torso=0, bua=-12, bfa=-5)                                                                # phone at the ear
    chat = E.pose(x=470, fua=100, ffa=190, nod=5, torso=2 + 2 * math.sin(t * 2), bua=-72, bfa=-120 + 16 * math.sin(t * 5), fth=16, bth=-14)   # free arm open, gesturing
    J = E.joints(E.mix(E.mix(E.pose(**START), call, (t - T1) / 0.6), chat, (t - T2) / 0.7))
    m = E.clamp(0.4 * c1 + 0.25 * E.ease((t - ans) / 0.4) + 0.4 * c2)
    face = dict(brow=-0.5 + 0.6 * m, mouth=-0.3 + 1.3 * m, lx=9, ly=5 - 5 * m, eyes="happy" if t > T2 + 0.8 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    px, py = J["fha"][0] + lerp(8, 24, c1), J["fha"][1] + lerp(-34, -10, c1)
    phone(cr, px, py, lerp(0.10, -0.22, c1), 1, False)
    if c1 < 1: E.heart(cr, px + 4, py - 78 - 5 * math.sin(t * 4), 17 + 2 * math.sin(t * 4), 0.95 * (1 - c1), col=HEART)
    if T1 + 0.4 < t < ans + 0.3:   # ringing
        cr.set_line_cap(1); cr.set_line_width(7)
        for i in range(3):
            u = ((t - T1) * 1.6 + i / 3) % 1; cr.set_source_rgba(0.12, 0.60, 0.32, 0.9 * (1 - u)); cr.arc(px + 20, py - 10, 40 + 90 * u, -0.6, 0.6); cr.stroke()
    talk(cr, E, 800, 330 + 6 * math.sin(t * 2.4), 0.95 * E.pop(t, ans), 1, t)                 # the answer from far away
    talk(cr, E, 300, 310 + 6 * math.sin(t * 2.4 + 1), 0.85 * E.pop(t, T2 + 0.5), 1, t + 0.5)  # his own words
    if t > T2 + 1.0:   # warmth travelling both ways
        for i in range(5):
            u = ((t - T2) * 0.35 + i / 5) % 1; a = math.sin(math.pi * u)
            E.heart(cr, lerp(585, 730, u), 470 - 70 * a + 10 * math.sin(t * 3 + i), 9 + 9 * a, 0.9 * a, col=HEART)
    E.leaves(cr, t); E.birds(cr, t)

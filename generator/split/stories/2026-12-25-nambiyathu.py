"""When what you hoped for does not happen (emotional, 20:00 slot, 25 Dec 2026).
Same start: a person looks at a potted plant that has wilted; the thought bubble shows the flower that was hoped for.
Top: the hope bubble cracks and falls apart, the person sinks to the ground hugging the knees, a cracked heart above, petals fall.
Bottom: the person lets the picture go gently, hand on the chest, then waters the plant with a watering can;
the stem straightens and a flower opens.
Props of its own: flower pot with a wilting plant and hope bubble (both), cracked heart and falling petals (top), watering can and blooming flower (bottom).
"""
import math

TITLE = "நம்பியது நடக்காதபோது"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("நம்பிக்கையை ", WHITE), ("இழக்கிறார்", RED)], [("மனம் ", WHITE), ("உடைந்து", RED), (" அமர்கிறார்", WHITE)]]
BOT = [[("ஏமாற்றத்தை ", WHITE), ("ஏற்கிறார்", GREEN)], [("மீண்டும் ", WHITE), ("நம்பிக்கை", GREEN), (" வளர்க்கிறார்", WHITE)]]
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 1080)

X0, PX = 400, 730            # figure x, pot x
PINK = (0.96, 0.45, 0.60)


def flower(cr, x, y, r, a=1.0, col=PINK, open_=1.0, rot=0.0):
    if r <= 0 or a <= 0: return
    for i in range(6):
        an = rot + i * math.pi / 3; d = r * 0.95 * open_
        cr.save(); cr.translate(x + d * math.cos(an), y + d * math.sin(an)); cr.rotate(an); cr.scale(1.0, 0.72); cr.arc(0, 0, r * 0.72, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*col, a); cr.fill()
    cr.set_source_rgba(0.99, 0.84, 0.30, a); cr.arc(x, y, r * 0.55, 0, 2 * math.pi); cr.fill()


def pot(cr, dark):
    col = (0.42, 0.36, 0.38) if dark else (0.80, 0.45, 0.28); rim = (0.52, 0.46, 0.48) if dark else (0.88, 0.54, 0.34)
    cr.move_to(PX - 52, 660); cr.line_to(PX + 52, 660); cr.line_to(PX + 38, 740); cr.line_to(PX - 38, 740); cr.close_path(); cr.set_source_rgb(*col); cr.fill()
    cr.set_source_rgb(*rim); cr.rectangle(PX - 60, 644, 120, 22); cr.fill()


def plant(cr, droop, bloom=0.0, dark=False, petals=1.0):
    """Stem from the pot; droop 1 = bent over and wilted, 0 = upright. bloom opens a flower at the tip."""
    g = (0.34, 0.44, 0.34) if dark else (0.36 - 0.10 * (1 - droop), 0.52 + 0.10 * (1 - droop), 0.24)
    h = 170 + 60 * bloom * (1 - droop)
    bx, by = PX, 648; tipx = bx + 92 * droop; tipy = by - h + 96 * droop
    c1 = (bx - 6, by - h * 0.55); c2 = (bx + 10 * droop, by - h - 26 * droop)
    cr.set_source_rgb(*g); cr.set_line_width(10); cr.set_line_cap(1); cr.move_to(bx, by); cr.curve_to(*c1, *c2, tipx, tipy); cr.stroke()
    for sgn, yy, lean in ((-1, by - 62, 0.5), (1, by - 100, 0.4)):   # two leaves, hanging when wilted
        cr.save(); cr.translate(bx - 4, yy); cr.rotate(sgn * (0.5 + 0.75 * droop) + (math.pi if sgn < 0 else 0)); cr.scale(1.0, 0.36)
        cr.arc(34, 0, 34, 0, 2 * math.pi); cr.restore(); cr.fill()
    wil = (0.58, 0.50, 0.52) if dark else (0.74, 0.60, 0.52)
    if bloom < 1 and petals > 0:   # the closed, hanging bud
        cr.save(); cr.translate(tipx, tipy); cr.rotate(1.0 * droop); cr.scale(0.62, 1.0); cr.set_source_rgba(*wil, 1 - bloom); cr.arc(0, 14, 22, 0, 2 * math.pi); cr.restore(); cr.fill()
    if bloom > 0: flower(cr, tipx, tipy - 4, 30 * bloom, 1.0, PINK, open_=bloom)
    return tipx, tipy


def bubble(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.save(); cr.scale(1.2, 1.0); cr.arc(0, 0, 80, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.98, 0.98, 1.0, 0.95 * a); cr.fill_preserve(); cr.set_source_rgba(0.10, 0.12, 0.16, a); cr.set_line_width(4); cr.stroke()
    for dx, dy, r in ((-52, 96, 13), (-70, 124, 8)):
        cr.arc(dx, dy, r, 0, 2 * math.pi); cr.set_source_rgba(0.98, 0.98, 1.0, 0.95 * a); cr.fill_preserve(); cr.set_source_rgba(0.10, 0.12, 0.16, a); cr.stroke()
    cr.restore()


def hope(cr, x, y, s, a, grey=0.0):
    """The flower that was hoped for, inside the bubble."""
    col = tuple(PINK[i] + (0.62 - PINK[i]) * grey for i in range(3))
    cr.set_source_rgba(0.30, 0.56, 0.30, a); cr.set_line_width(8 * s); cr.set_line_cap(1); cr.move_to(x, y + 58 * s); cr.line_to(x, y); cr.stroke()
    flower(cr, x, y - 10 * s, 24 * s, a, col)


def watering_can(cr, x, y, tilt):
    cr.save(); cr.translate(x, y); cr.rotate(tilt)
    cr.set_source_rgb(0.26, 0.60, 0.80)
    cr.rectangle(-44, -34, 78, 68); cr.fill()
    cr.set_line_width(12); cr.set_line_cap(1); cr.move_to(34, 14); cr.line_to(96, -30); cr.stroke()
    cr.save(); cr.translate(100, -33); cr.rotate(-0.62); cr.rectangle(-5, -18, 14, 36); cr.fill(); cr.restore()
    cr.set_line_width(10); cr.new_path(); cr.arc(-44, 0, 26, 0.5 * math.pi, 1.5 * math.pi); cr.stroke()
    cr.set_source_rgb(0.08, 0.08, 0.1); cr.set_line_width(3); cr.rectangle(-44, -34, 78, 68); cr.stroke()
    cr.restore()


def gaze(t, E):
    return E.pose(x=X0, fua=8, ffa=22, bua=-8, bfa=6, nod=-12 + 2 * math.sin(t * 1.6), torso=-4)


def top(cr, t, E):   # loses hope, then sits down heartbroken
    pot(cr, True)
    low = E.ease((t - T2) / 0.9); lost = E.ease((t - T1) / 0.6)
    plant(cr, 0.8 + 0.2 * low, dark=True)
    for i in range(4):   # dry petals falling from the bud
        u = E.clamp((t - T2 - 0.4 - i * 0.7) / 1.6)
        if 0 < u:
            cr.save(); cr.translate(PX + 92 + 26 * math.sin(u * 5 + i) + i * 6, E.lerp(600, 736, u)); cr.rotate(u * 4 + i); cr.scale(1, 0.5)
            cr.set_source_rgba(0.62, 0.52, 0.56, 0.95); cr.arc(0, 0, 11, 0, 2 * math.pi); cr.fill(); cr.restore()
    droop = E.pose(x=X0, fua=4, ffa=10, bua=-2, bfa=4, nod=-24, torso=-9)
    sit = E.pose(x=X0 - 10, torso=-24, nod=-30, fth=131, fsh=16, bth=122, bsh=10, fua=58, ffa=98, bua=48, bfa=92)
    u = E.ease((t - T2 - 0.1) / 0.9); P = E.mix(E.mix(gaze(t, E), droop, lost), sit, u)
    if u > 0: P["hipy"] = E.lerp((E.GYL - E.joints(P)["hip"][1]) / E.KF, 13, u)      # lower the hips smoothly to the ground
    J = E.joints(P); hx, hy = J["head"]
    face = dict(brow=-0.45 - 0.4 * lost - 0.15 * low, mouth=-0.3 - 0.45 * lost - 0.25 * low, lx=9, ly=5 + 3 * lost, eyes="closed" if t > T2 + 1.2 else "open")
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    # the hope bubble cracks and its pieces fall
    bx, by = X0 + 96, 250; brk = E.clamp((t - T1 - 0.5) / 1.6)
    if brk <= 0:
        bubble(cr, bx, by, 1.0, 1.0); hope(cr, bx, by - 6, 1.0, 1.0, grey=lost)
        if lost > 0:
            cr.set_source_rgba(0.88, 0.24, 0.22, lost); cr.set_line_width(6); cr.set_line_join(1); cr.set_line_cap(1)
            cr.move_to(bx - 10, by - 78); cr.line_to(bx + 14, by - 30); cr.line_to(bx - 16, by + 6); cr.line_to(bx + 10, by + 40); cr.line_to(bx - 6, by + 78); cr.stroke()
    elif brk < 1:
        for i in range(9):
            a = i * 0.7 + 0.3; d = 30 + 70 * (i % 3) / 2
            px_ = bx + d * math.cos(a) * 1.2 + 90 * brk * math.cos(a); py_ = by + d * math.sin(a) + 420 * brk * brk - 60 * brk
            cr.save(); cr.translate(px_, py_); cr.rotate(a + brk * 5); cr.move_to(-22, -14); cr.line_to(24, -6); cr.line_to(-4, 22); cr.close_path()
            cr.set_source_rgba(0.90, 0.92, 0.97, 0.9 * (1 - brk)); cr.fill(); cr.restore()
    hb = E.pop(t, T2 + 0.9, 0.4)
    if hb > 0:   # a small cracked heart above the head
        yy = hy - 128 + 5 * math.sin(t * 2)
        E.heart(cr, hx + 6, yy, 34 * hb, 0.95, (0.70, 0.36, 0.42))
        cr.set_source_rgb(0.13, 0.17, 0.24); cr.set_line_width(6); cr.set_line_join(1); cr.set_line_cap(1)
        cr.move_to(hx + 4, yy - 20 * hb); cr.line_to(hx + 16, yy - 2); cr.line_to(hx - 4, yy + 10 * hb); cr.line_to(hx + 8, yy + 34 * hb); cr.stroke()
    E.rain(cr, t)


def bottom(cr, t, E):   # accepts the disappointment, then grows hope again
    go = E.ease((t - T2) / 0.6)
    pour = E.ease((t - T2 - 1.0) / 0.5) * (1 - E.ease((t - T2 - 3.2) / 0.4)); grow = E.ease((t - T2 - 1.6) / 1.5); bloom = E.ease((t - T2 - 2.9) / 0.9)
    E.rays(cr, t, bloom)
    pot(cr, False)
    tipx, tipy = plant(cr, 0.8 * (1 - grow), bloom=bloom)
    ok = E.ease((t - T1) / 0.6)
    accept = E.pose(x=X0, fua=28, ffa=148, bua=-8, bfa=6, nod=-4, torso=-1, lift=4 * math.sin((t - T1) * 2.4) * ok)      # hand on the chest, breathing out
    x = E.lerp(X0, 500, E.clamp((t - T2) / 0.9))
    stride = E.walk(x, (t - T2) * 8, amp=18); stride.update(fua=58, ffa=92, bua=20, bfa=50)
    water = E.pose(x=500, fua=64 + 8 * pour, ffa=92 + 6 * pour, bua=-14, bfa=8, nod=-8, torso=-5)
    glad = E.pose(x=500, fua=62, ffa=96, bua=-150, bfa=-170, nod=2, torso=0, lift=10 * abs(math.sin((t - T2 - 3.9) * 6)) * (t > T2 + 3.9))
    if t < T2: P = E.mix(gaze(t, E), accept, ok)
    else: P = E.mix(E.mix(E.mix(accept, stride, (t - T2) / 0.3), water, (t - T2 - 0.8) / 0.3), glad, (t - T2 - 3.5) / 0.4); P["x"] = x
    J = E.joints(P); hx, hy = J["head"]; fx, fy = J["fha"]
    cw = E.pop(t, T2 + 0.15, 0.3)
    if cw > 0:
        cx_, cy_ = fx + 26, fy - 6; tilt = 0.12 + 0.55 * pour
        cr.save(); cr.translate(cx_, cy_); cr.scale(cw, cw); cr.translate(-cx_, -cy_); watering_can(cr, cx_, cy_, tilt); cr.restore()
        if pour > 0.6:   # water drops falling on the plant
            sx_ = cx_ + 100 * math.cos(tilt) + 33 * math.sin(tilt); sy_ = cy_ + 100 * math.sin(tilt) - 33 * math.cos(tilt)
            cr.set_source_rgba(0.30, 0.66, 0.92, 0.9)
            for i in range(7):
                u = (t * 2.2 + i / 7) % 1; cr.arc(sx_ + 60 * u + 6 * math.sin(i * 3), sy_ + 150 * u * u + 10 * u, 5.5, 0, 2 * math.pi); cr.fill()
    m = E.clamp(0.4 * ok + 0.25 * go + 0.5 * bloom)
    face = dict(brow=-0.45 * (1 - m), mouth=-0.3 + 1.25 * m, lx=9, ly=5 - 4 * ok, eyes="closed" if T1 + 0.7 < t < T1 + 1.9 else "happy" if t > T2 + 3.6 else "open")
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    fade = 1 - E.ease((t - T1 - 0.5) / 1.6)
    if fade > 0:   # the picture of how it should have been is let go: it floats up and fades
        bx, by = X0 + 96, 250 - 46 * (1 - fade)
        cr.push_group(); bubble(cr, bx, by, 1.0, 1.0); hope(cr, bx, by - 6, 1.0, 1.0); cr.pop_group_to_source(); cr.paint_with_alpha(fade)
    if bloom > 0.6: E.sparkles(cr, tipx, tipy - 4, t - T2 - 3.4, n=8)
    E.leaves(cr, t); E.birds(cr, t)

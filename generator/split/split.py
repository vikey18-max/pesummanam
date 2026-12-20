"""Split-screen "one situation, two responses" reels for Pesum Manam, drawn fully in code.
Top half: the response that hurts (dark, rainy street). Bottom half: the response that helps (warm meadow).
Each reel is a small story file in stories/ (see stories/tholvi.py and README.md).

Usage:  python3 split.py stories/tholvi.py out.mp4
        STILLS=0,4,8,11 python3 split.py stories/tholvi.py x.mp4     -> PNG previews in /tmp/split
Needs: pip install cairocffi pillow numpy ; ffmpeg. Fonts are in fonts/.
"""
import importlib.util, math, os, subprocess, sys
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_story as MS
import styles as ST
from music import make_music

W, H, HH, FPS = 1080, 1920, 960, 30
GYL, KF = 740, 1.28            # ground line inside each half (each half is 1080 x 960), figure scale
clamp, ease, lerp, pop, pose, mix, walk, path, star, heart = ST.clamp, ST.ease, ST.lerp, ST.pop, ST.pose, ST.mix, ST.walk, ST.path, ST.star, ST.heart
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
HEAD_DARK, HEAD_WARM, RIM = (0.30, 0.37, 0.46), (1.0, 0.97, 0.88), (0.55, 0.66, 0.80, 0.35)


def joints(P, k=KF, gy=GYL): return ST.joints(P, k=k, gy=gy)


# ---------------- backgrounds (each 1080 x 960, drawn once) ----------------
def grad(cr, y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); cr.set_source(g); cr.rectangle(0, y0, W, y1 - y0); cr.fill()


def bg_dark():
    """Rainy night street with a skyline."""
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, HH); cr = cairo.Context(s); rng = np.random.default_rng(4)
    grad(cr, 0, GYL, (0.10, 0.14, 0.20), (0.22, 0.29, 0.37))
    for layer, col, hmin, hmax in ((0, (0.19, 0.25, 0.33), 170, 380), (1, (0.14, 0.19, 0.26), 90, 250)):
        x = -20
        while x < W:
            w = rng.integers(70, 150); h = rng.integers(hmin, hmax); cr.set_source_rgb(*col); cr.rectangle(x, GYL - h, w, h); cr.fill()
            if layer == 1:
                for _ in range(rng.integers(0, 4)):
                    cr.set_source_rgba(0.95, 0.85, 0.55, 0.22); cr.rectangle(x + rng.integers(8, max(9, w - 20)), GYL - h + rng.integers(12, max(13, h - 30)), 10, 14); cr.fill()
            x += w + rng.integers(0, 14)
    for i in range(16):
        cr.set_source_rgba(0.07, 0.10, 0.14, 0.9); cr.arc(i * 76 + rng.integers(-20, 20), rng.integers(-10, 50), rng.integers(70, 120), 0, 2 * math.pi); cr.fill()
    grad(cr, GYL, HH, (0.12, 0.16, 0.22), (0.07, 0.10, 0.14))
    cr.set_source_rgba(0.55, 0.65, 0.78, 0.25); cr.rectangle(0, GYL, W, 3); cr.fill()
    return s


def bg_warm():
    """Sunny meadow with a tree, hills and a path. The sun glow is at (850, 560)."""
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, HH); cr = cairo.Context(s); rng = np.random.default_rng(9)
    grad(cr, 0, GYL, (0.97, 0.86, 0.62), (1.0, 0.95, 0.82))
    g = cairo.RadialGradient(850, 560, 20, 850, 560, 520); g.add_color_stop_rgba(0, 1, 0.99, 0.90, 1); g.add_color_stop_rgba(0.25, 1, 0.97, 0.80, 0.7); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
    cr.set_source(g); cr.rectangle(0, 0, W, GYL); cr.fill()
    for base, amp, col, ph in ((600, 46, (0.78, 0.84, 0.58), 0.3), (660, 34, (0.62, 0.76, 0.45), 1.7)):
        cr.move_to(0, HH); cr.line_to(0, base)
        for x in range(0, W + 20, 20): cr.line_to(x, base - amp * math.sin(x / 190 + ph) - amp * 0.4 * math.sin(x / 71 + ph))
        cr.line_to(W, HH); cr.close_path(); cr.set_source_rgb(*col); cr.fill()
    grad(cr, GYL - 20, HH, (0.50, 0.69, 0.37), (0.36, 0.56, 0.28))
    cr.move_to(380, HH); cr.curve_to(520, 860, 700, 800, 1080, 770); cr.line_to(1080, 800); cr.curve_to(760, 830, 640, 880, 560, HH); cr.close_path(); cr.set_source_rgba(0.93, 0.86, 0.62, 0.75); cr.fill()
    cr.set_source_rgb(0.40, 0.28, 0.18); cr.set_line_width(46); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(120, GYL + 30); cr.curve_to(110, 600, 150, 500, 140, 400); cr.stroke()
    cr.set_line_width(20); cr.move_to(140, 520); cr.curve_to(190, 470, 230, 450, 260, 400); cr.stroke()
    for col, n, r in (((0.25, 0.47, 0.27), 16, 90), ((0.36, 0.60, 0.33), 14, 74), ((0.50, 0.72, 0.40), 10, 54)):
        for _ in range(n):
            a = rng.random() * 2 * math.pi; d = 150 * math.sqrt(rng.random()); cr.set_source_rgb(*col); cr.arc(170 + d * math.cos(a) * 1.25, 330 + d * math.sin(a) * 0.75, r * (0.7 + 0.5 * rng.random()), 0, 2 * math.pi); cr.fill()
    for _ in range(90):
        x, y = rng.random() * W, GYL + rng.random() ** 1.3 * 210
        if rng.random() < 0.7:
            cr.set_source_rgba(0.24, 0.42, 0.20, 0.8); cr.set_line_width(3)
            for k in (-1, 0, 1): cr.move_to(x + k * 4, y); cr.line_to(x + k * 9, y - 16 - rng.random() * 8); cr.stroke()
        else:
            cr.set_source_rgb(*[(0.92, 0.36, 0.30), (1, 1, 0.95), (0.98, 0.82, 0.30)][rng.integers(0, 3)]); cr.arc(x, y, 5, 0, 2 * math.pi); cr.fill()
    return s


# ---------------- figure with a face ----------------
def draw_fig(cr, J, face, head_fill=HEAD_WARM, rim=None, k=KF, ink=(0.05, 0.05, 0.07)):
    """Stick figure. face = dict(brow, mouth, eyes, lx, ly): brow -1 worried .. 0 flat (keep it <= 0.15, higher looks angry);
    mouth -1 frown .. +1 smile; eyes 'open' | 'closed' | 'happy'; lx, ly shift the features (look sideways / down).
    Top half: head_fill=HEAD_DARK, rim=RIM so the black lines read on the dark street."""
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    limbs = [[J["sh"], J["bel"], J["bha"]], [J["hip"], J["bkn"], J["bft"]], [J["hip"], J["neck"]], [J["hip"], J["fkn"], J["fft"]], [J["sh"], J["fel"], J["fha"]]]
    for col, extra in (((rim, 6),) if rim else ()) + ((ink, 0),):
        cr.set_source_rgba(*col) if len(col) == 4 else cr.set_source_rgb(*col)
        for pts in limbs: path(cr, pts, 10 * k + extra)
        for s in ("f", "b"): fx, fy = J[s + "ft"]; path(cr, [(fx - 2, fy + 2), (fx + 20 * k, fy + 3)], 9 * k + extra)
    hx, hy = J["head"]; r = 40 * k
    cr.set_source_rgb(*head_fill); cr.arc(hx, hy, r, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgb(*ink); cr.set_line_width(6 * k); cr.stroke()
    cr.set_line_width(4 * k)
    for i, dx in enumerate((-10, 2, 14)):
        cr.move_to(hx + dx * k, hy - r + 2); cr.curve_to(hx + (dx + 4) * k, hy - r - 14 * k, hx + (dx + 12) * k, hy - r - 16 * k, hx + (dx + 16 - 4 * i) * k, hy - r - 8 * k); cr.stroke()
    lx, ly = face.get("lx", 6) * k, face.get("ly", 0) * k; brow, mouth = face.get("brow", 0), face.get("mouth", 0)
    for sgn in (-1, 1):
        ex, ey = hx + lx + sgn * 13 * k, hy + ly - 4 * k
        if face.get("eyes") == "closed":
            cr.set_line_width(3.4 * k); cr.arc(ex, ey - 2 * k, 6 * k, 0.15 * math.pi, 0.85 * math.pi); cr.stroke()
        elif face.get("eyes") == "happy":
            cr.set_line_width(3.4 * k); cr.arc(ex, ey + 4 * k, 6 * k, 1.15 * math.pi, 1.85 * math.pi); cr.stroke()
        else:
            cr.arc(ex, ey, 3.6 * k, 0, 2 * math.pi); cr.fill()
        cr.set_line_width(3.2 * k); inner, outer = ey - 13 * k + brow * 5 * k, ey - 13 * k - brow * 4 * k
        cr.move_to(ex - sgn * 7 * k, inner); cr.line_to(ex + sgn * 7 * k, outer); cr.stroke()
    mx, my = hx + lx, hy + ly + 16 * k; cr.set_line_width(3.6 * k)
    if mouth > 0.08: cr.arc(mx, my - 8 * k * mouth, 11 * k, (0.5 - 0.32 * mouth) * math.pi, (0.5 + 0.32 * mouth) * math.pi)
    elif mouth < -0.08: cr.arc(mx, my + 12 * k * -mouth + 2 * k, 11 * k, (1.5 - 0.3 * -mouth) * math.pi, (1.5 + 0.3 * -mouth) * math.pi)
    else: cr.move_to(mx - 8 * k, my); cr.line_to(mx + 8 * k, my)
    cr.stroke()


# ---------------- reusable props and effects ----------------
def paper(cr, x, y, rot=0.0, bad=0.0, good=0.0, notes=0.0, glow=0.0, s=1.0):
    """A sheet of paper: red cross (bad), green tick (good), written lines (notes), green glow."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 10, 0, 0, 170); g.add_color_stop_rgba(0, 0.6, 1, 0.7, 0.6 * glow); g.add_color_stop_rgba(1, 0.6, 1, 0.7, 0); cr.set_source(g); cr.arc(0, 0, 170, 0, 2 * math.pi); cr.fill()
    cr.rectangle(-42, -54, 84, 108); cr.set_source_rgb(0.98, 0.97, 0.94); cr.fill_preserve(); cr.set_source_rgb(0.08, 0.08, 0.1); cr.set_line_width(4); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if notes > 0:
        cr.set_source_rgba(0.25, 0.3, 0.4, notes); cr.set_line_width(4)
        for i in range(3): cr.move_to(-28, 22 + i * 11); cr.line_to(-28 + 56 * clamp(notes * 3 - i), 22 + i * 11); cr.stroke()
    if bad > 0:
        cr.set_source_rgba(0.90, 0.22, 0.20, bad); cr.set_line_width(10); cr.move_to(-22, -34); cr.line_to(22, 6); cr.move_to(22, -34); cr.line_to(-22, 6); cr.stroke()
    if good > 0:
        cr.set_source_rgba(0.16, 0.66, 0.36, good); cr.set_line_width(11); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.move_to(-24, -12); cr.line_to(-6, 8); cr.line_to(26, -34); cr.stroke()
    cr.restore()


def rain(cr, t, alpha=0.34):
    cr.set_source_rgba(0.70, 0.78, 0.90, alpha); cr.set_line_width(2.4)
    for i in range(90):
        x = (i * 137.5 - t * 150) % (W + 60) - 30; y = (i * 71.3 + t * 980 * (0.8 + (i % 5) * 0.08)) % GYL; cr.move_to(x, y); cr.line_to(x - 7, y + 30); cr.stroke()


def lamp(cr, on=1.0, x=300):
    """Street lamp post; `on` (0..1) lights the cone."""
    cr.set_source_rgb(0.06, 0.08, 0.11); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x, GYL); cr.line_to(x, 250); cr.curve_to(x, 200, x + 40, 190, x + 100, 200); cr.stroke()
    if on > 0:
        cr.move_to(x + 80, 205); cr.line_to(x + 140, 205); cr.line_to(x + 460, GYL); cr.line_to(x - 20, GYL); cr.close_path(); cr.set_source_rgba(1, 0.95, 0.75, 0.16 * on); cr.fill()
        cr.set_source_rgba(1, 0.96, 0.8, on); cr.save(); cr.translate(x + 110, 206); cr.scale(1, 0.4); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.restore(); cr.fill()


def block(cr, x0, x1, h=96, dark=True):
    """A bench / block to sit on, standing on the ground line."""
    cr.set_source_rgb(*((0.06, 0.08, 0.11) if dark else (0.45, 0.33, 0.22))); cr.rectangle(x0, GYL - h, x1 - x0, h); cr.fill()
    cr.set_source_rgba(*((0.5, 0.6, 0.72, 0.3) if dark else (1, 0.95, 0.8, 0.5))); cr.rectangle(x0, GYL - h, x1 - x0, 4); cr.fill()


def alert(cr, x, y, s, a=1.0):
    """A small red notification square with a white cross (worries, blame, bad news)."""
    if s <= 0 or a <= 0: return
    q = 24 * s; cr.set_source_rgba(0.86, 0.24, 0.22, a)
    cr.move_to(x - q, y - q + 8); cr.arc(x - q + 8, y - q + 8, 8, math.pi, 1.5 * math.pi); cr.arc(x + q - 8, y - q + 8, 8, 1.5 * math.pi, 0); cr.arc(x + q - 8, y + q - 8, 8, 0, 0.5 * math.pi); cr.arc(x - q + 8, y + q - 8, 8, 0.5 * math.pi, math.pi); cr.close_path(); cr.fill()
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(5 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x - 9 * s, y - 9 * s); cr.line_to(x + 9 * s, y + 9 * s); cr.move_to(x + 9 * s, y - 9 * s); cr.line_to(x - 9 * s, y + 9 * s); cr.stroke()


def bulb(cr, x, y, b):
    """A glowing idea bulb; b 0..1."""
    if b < 0.02: return
    g = cairo.RadialGradient(x, y, 5, x, y, 110); g.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.7 * b); g.add_color_stop_rgba(1, 1, 0.95, 0.5, 0); cr.set_source(g); cr.arc(x, y, 110, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1.0, 0.84, 0.25, b); cr.arc(x, y, 30 * b, 0, 2 * math.pi); cr.fill(); cr.set_source_rgba(0.35, 0.30, 0.25, b); cr.rectangle(x - 13 * b, y + 26 * b, 26 * b, 16 * b); cr.fill()
    cr.set_source_rgba(1.0, 0.80, 0.2, b); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(7):
        a = -math.pi + i * math.pi / 6; cr.move_to(x + 44 * math.cos(a), y + 44 * math.sin(a)); cr.line_to(x + 62 * math.cos(a), y + 62 * math.sin(a)); cr.stroke()


def rays(cr, t, amount=0.0):
    """Sun rays from the glow in bg_warm; amount 0..1 makes them stronger. Draw before the figure."""
    for i in range(5):
        a0 = math.pi * (0.62 + i * 0.09) + 0.02 * math.sin(t + i); cr.move_to(850, 560); cr.line_to(850 + 1300 * math.cos(a0), 560 + 1300 * math.sin(a0)); cr.line_to(850 + 1300 * math.cos(a0 + 0.035), 560 + 1300 * math.sin(a0 + 0.035)); cr.close_path()
        cr.set_source_rgba(1, 0.98, 0.85, 0.10 + 0.14 * amount); cr.fill()


def leaves(cr, t):
    for i in range(12):
        u = (t * (0.10 + 0.02 * (i % 3)) + i / 12) % 1; x = 150 + u * 1000 + 30 * math.sin(i * 2 + t); y = 250 + (i * 97 % 420) + 60 * math.sin(u * 5 + i)
        cr.save(); cr.translate(x, y); cr.rotate(t * 2 + i); cr.scale(1, 0.45); cr.set_source_rgba(*[(0.33, 0.50, 0.22), (0.55, 0.62, 0.25), (0.42, 0.36, 0.16)][i % 3], 0.85); cr.arc(0, 0, 10, 0, 2 * math.pi); cr.fill(); cr.restore()


def birds(cr, t):
    cr.set_source_rgba(0.25, 0.22, 0.2, 0.8); cr.set_line_width(4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (bx, by) in enumerate(((760, 300), (840, 260), (900, 320), (700, 250))):
        x = bx + 28 * t - 120; f = 9 + 7 * math.sin(t * 9 + i * 2); cr.move_to(x - 16, by - f); cr.line_to(x, by); cr.line_to(x + 16, by - f); cr.stroke()


def sparkles(cr, x, y, t, n=8):
    for i in range(n):
        u = (t * 0.7 + i / n) % 1; a = i * 2 * math.pi / n; star(cr, x + (70 + 120 * u) * math.cos(a), y + (70 + 120 * u) * math.sin(a), 13 * (1 - u), (1.0, 0.86, 0.3), 1 - u, t + i)


# ---------------- text ----------------
def text_surface(parts, size, shadow=200, maxw=None):
    f = MS.load_font(size); d = ImageDraw.Draw(Image.new("RGBA", (8, 8))); total = sum(d.textlength(s, font=f) for s, _ in parts)
    while maxw and total > maxw and size > 30:   # shrink to fit the frame
        size -= 2; f = MS.load_font(size); total = sum(d.textlength(s, font=f) for s, _ in parts)
    im = Image.new("RGBA", (W, int(size * 2.0)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - total) / 2
    for s, col in parts: d.text((x, size * 0.28), s, font=f, fill=tuple(col) + (255,)); x += d.textlength(s, font=f)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, shadow), mask=im.getchannel("A"))
    out = Image.alpha_composite(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), sh.filter(ImageFilter.GaussianBlur(3))), im)
    return MS.to_surface(out)


def main():
    spec = importlib.util.spec_from_file_location("story", sys.argv[1]); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
    out = sys.argv[2]; E = sys.modules[__name__]; DUR, T1, T2 = S.DUR, S.T1, S.T2
    bd, bw = getattr(S, "BG_TOP", bg_dark)(), getattr(S, "BG_BOTTOM", bg_warm)()
    title = text_surface([(S.TITLE, WHITE)], 72, maxw=1000); caps_t = [text_surface(p, 54, maxw=1020) for p in S.TOP]; caps_b = [text_surface(p, 54, maxw=1020) for p in S.BOT]
    brand = text_surface([("Pesum Manam", WHITE)], 40, shadow=150)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)

    def render(t):
        cr.save(); cr.rectangle(0, 0, W, HH); cr.clip(); cr.set_source_surface(bd, 0, 0); cr.paint(); S.top(cr, t, E); cr.restore(); cr.new_path()
        cr.save(); cr.translate(0, HH); cr.rectangle(0, 0, W, HH); cr.clip(); cr.set_source_surface(bw, 0, 0); cr.paint(); S.bottom(cr, t, E); cr.new_path()
        g = cairo.LinearGradient(0, 0, 0, 230); g.add_color_stop_rgba(0, 0.25, 0.16, 0.05, 0.45); g.add_color_stop_rgba(1, 0.25, 0.16, 0.05, 0); cr.set_source(g); cr.rectangle(0, 0, W, 230); cr.fill()
        cr.restore()
        cr.set_source_rgba(1, 0.97, 0.9, 0.9); cr.rectangle(0, HH - 2, W, 4); cr.fill()
        ta = 1 - ease((t - (T1 - 0.7)) / 0.5)   # the title sits across the divider and is complete on frame 0: it is the cover
        if ta > 0:
            cr.set_source_rgba(0.05, 0.07, 0.10, 0.62 * ta); cr.rectangle(0, HH - 110, W, 220); cr.fill()
            cr.set_source_surface(title[0], 0, HH - title[0].get_height() / 2 - 6); cr.paint_with_alpha(ta)
        for i, t0 in enumerate((T1, T2)):
            a = ease((t - t0) / 0.45)
            if a > 0:
                sl = 14 * (1 - a)
                cr.set_source_surface(caps_t[i][0], 0, HH - 205 + i * 84 + sl); cr.paint_with_alpha(a)
                cr.set_source_surface(caps_b[i][0], 0, HH + 2 + i * 84 - sl); cr.paint_with_alpha(a)
        cr.set_source_surface(brand[0], 330, H - 150); cr.paint_with_alpha(0.75)

    os.makedirs("/tmp/split", exist_ok=True)
    if os.environ.get("STILLS"):
        for v in os.environ["STILLS"].split(","):
            render(float(v)); surf.flush(); surf.write_to_png(f"/tmp/split/still_{v}.png")
        print("stills ok"); return
    style, seed = getattr(S, "MUSIC", ("emotional", 1)); make_music("/tmp/split/music.wav", DUR, style, seed)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "/tmp/split/music.wav",
                          "-af", "highpass=f=30:poles=2,volume=0.8", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        render(f / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); print("done", out, DUR)


if __name__ == "__main__":
    main()

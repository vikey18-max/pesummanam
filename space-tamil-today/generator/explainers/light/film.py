#!/usr/bin/env python3
"""Film light.html. `film.py stills t1 t2 ...` saves stills; `film.py render` makes the video."""
import os, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
DUR = [4.5, 8.5, 8, 9.5, 9, 6.5]
FPS = 30

with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
    pg = br.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto("file://" + os.path.join(HERE, "light.html")); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    # force the fonts to be used once before filming
    for t in (0, 5, 14, 22, 31, 41): pg.evaluate(f"window.render({t})")
    pg.wait_for_timeout(300)
    if sys.argv[1] == "stills":
        for t in sys.argv[2:]:
            pg.evaluate(f"window.render({float(t)})")
            pg.screenshot(path=os.path.join(OUT, f"still-{t}.jpg"), type="jpeg", quality=88)
    else:
        only = [int(x) for x in sys.argv[2:]] or range(len(DUR))
        start = 0.0
        for i, d in enumerate(DUR):
            if i in only:
                tmp = os.path.join(OUT, f"scene{i}.tmp.mp4"); fin = os.path.join(OUT, f"scene{i}.mp4")
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
                for f in range(int(round(d * FPS))):
                    pg.evaluate(f"window.render({start + f / FPS})")
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
                ff.stdin.close()
                if ff.wait() == 0: os.replace(tmp, fin)
                print("scene", i, "done", flush=True)
            start += d
    br.close()

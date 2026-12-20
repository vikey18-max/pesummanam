#!/usr/bin/env python3
"""Space Tamil Today: news cards (1080x1350) and a daily reel (1080x1920).

Usage:  python3 make_stt.py spec.json outdir
spec.json: {"date_ta": "17 டிசம்பர் 2026",
            "cards": [{"id","kicker","headline","bullets":[..],"source","art","photo"(optional path),"credit"(optional)}],
            "reel": {"art": "...", "photo": optional, "scenes": ["text", ...]}}
art is one of: earth, telescope, jupiter, rocket, moon, stars  (used when no photo is given)
Needs: playwright + Chrome, ffmpeg, numpy, and `npm i @fontsource/noto-sans-tamil @fontsource/space-grotesk` next to this file.
"""
import json, math, os, random, subprocess, sys, wave, html
import numpy as np
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
F = "file://" + HERE + "/node_modules/@fontsource/"
FV = "file://" + HERE + "/node_modules/@fontsource-variable/"
BG, AMBER, CYAN, PALE = "#060A1C", "#FFB238", "#5EC8E5", "#D7E6F5"

FONTS = f"""
@font-face{{font-family:'SG';font-weight:500;src:url('{F}space-grotesk/files/space-grotesk-latin-500-normal.woff2')}}
@font-face{{font-family:'SG';font-weight:700;src:url('{F}space-grotesk/files/space-grotesk-latin-700-normal.woff2')}}
@font-face{{font-family:'NT';font-weight:500;src:url('{F}noto-sans-tamil/files/noto-sans-tamil-tamil-500-normal.woff2')}}
@font-face{{font-family:'NT';font-weight:700;src:url('{F}noto-sans-tamil/files/noto-sans-tamil-tamil-700-normal.woff2')}}
@font-face{{font-family:'AK';font-weight:100 800;font-stretch:75% 125%;src:url('{FV}anek-tamil/files/anek-tamil-tamil-standard-normal.woff2')}}
@font-face{{font-family:'AK';font-weight:100 800;font-stretch:75% 125%;src:url('{FV}anek-tamil/files/anek-tamil-latin-standard-normal.woff2');unicode-range:U+0000-00FF,U+2013-2014,U+2018-201D}}
*{{box-sizing:border-box}} body{{margin:0;background:{BG};color:#fff;font-family:'SG','NT',sans-serif}}
"""


def stars(w, h, n, seed):
    r = random.Random(seed)
    out = []
    for i in range(n):
        col = CYAN if i % 9 == 0 else "#FFFFFF"
        out.append(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.uniform(1.2, 3.6):.1f}" fill="{col}" opacity="{r.uniform(.5, 1):.2f}"/>')
    return "".join(out)


def ringed(cx, cy, r):
    return f"""<g transform="translate({cx} {cy})">
<g transform="rotate(-18)" fill="none"><ellipse rx="{r*1.85:.0f}" ry="{r*.5:.0f}" stroke="{CYAN}" stroke-width="{r*.11:.0f}"/></g>
<circle r="{r}" fill="url(#gAmber)"/>
<g transform="rotate(-18)" fill="none"><path d="M {-r*1.85:.0f} 0 A {r*1.85:.0f} {r*.5:.0f} 0 0 0 {r*1.85:.0f} 0" stroke="{CYAN}" stroke-width="{r*.11:.0f}"/></g></g>"""


def art_svg(kind, w, h, seed=1):
    """Drawn illustration used when no photo is available."""
    cx, cy = w / 2, h / 2
    defs = f"""<defs>
<radialGradient id="gAmber" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#FFD27A"/><stop offset=".55" stop-color="#FFA726"/><stop offset="1" stop-color="#C2571A"/></radialGradient>
<radialGradient id="gBlue" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#8FDFFF"/><stop offset=".6" stop-color="#2E8FD0"/><stop offset="1" stop-color="#123A6B"/></radialGradient>
<radialGradient id="gGrey" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#F4F4F0"/><stop offset=".7" stop-color="#B9BCC4"/><stop offset="1" stop-color="#6C7180"/></radialGradient>
<radialGradient id="gNebA" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#C05BD8" stop-opacity=".55"/><stop offset="1" stop-color="#C05BD8" stop-opacity="0"/></radialGradient>
<radialGradient id="gNebB" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#2FB6D6" stop-opacity=".5"/><stop offset="1" stop-color="#2FB6D6" stop-opacity="0"/></radialGradient>
<clipPath id="cp"><circle cx="{cx}" cy="{cy}" r="{h*.34:.0f}"/></clipPath>
</defs>"""
    body = stars(w, h, 70, seed)
    R = h * .34
    if kind == "earth":
        body += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#gBlue)"/>'
        body += f'<g clip-path="url(#cp)" fill="#3FAE6A" opacity=".9"><ellipse cx="{cx-R*.35}" cy="{cy-R*.25}" rx="{R*.42}" ry="{R*.3}"/><ellipse cx="{cx+R*.4}" cy="{cy+R*.3}" rx="{R*.36}" ry="{R*.26}"/><ellipse cx="{cx-R*.1}" cy="{cy+R*.6}" rx="{R*.3}" ry="{R*.16}"/></g>'
        body += f'<g clip-path="url(#cp)" fill="#FFFFFF" opacity=".55"><ellipse cx="{cx+R*.1}" cy="{cy-R*.55}" rx="{R*.5}" ry="{R*.08}"/><ellipse cx="{cx-R*.3}" cy="{cy+R*.2}" rx="{R*.45}" ry="{R*.07}"/></g>'
        sx, sy = cx + R * 1.25, cy - R * .75
        body += f'<ellipse cx="{cx}" cy="{cy}" rx="{R*1.75}" ry="{R*.62}" fill="none" stroke="#2A3B7A" stroke-width="3" stroke-dasharray="10 12" transform="rotate(-25 {cx} {cy})"/>'
        body += f'<g transform="translate({sx} {sy}) rotate(-25)"><rect x="-26" y="-20" width="52" height="40" rx="6" fill="#E9ECF2"/><rect x="-112" y="-14" width="78" height="28" fill="{CYAN}"/><rect x="34" y="-14" width="78" height="28" fill="{CYAN}"/><circle cy="30" r="9" fill="{AMBER}"/></g>'
    elif kind == "telescope":
        body += f'<ellipse cx="{w*.3}" cy="{h*.45}" rx="{w*.34}" ry="{h*.42}" fill="url(#gNebA)"/><ellipse cx="{w*.68}" cy="{h*.55}" rx="{w*.36}" ry="{h*.44}" fill="url(#gNebB)"/>'
        body += stars(w, h, 260, seed + 7)
        tx, ty = cx, cy
        body += f'<g transform="translate({tx} {ty}) rotate(-20)"><rect x="-150" y="-62" width="250" height="124" rx="16" fill="#E9ECF2"/><rect x="100" y="-74" width="46" height="148" rx="10" fill="#B9BCC4"/><ellipse cx="146" cy="0" rx="14" ry="62" fill="#1A2450"/><rect x="-120" y="-150" width="200" height="72" rx="6" fill="{CYAN}"/><rect x="-120" y="78" width="200" height="72" rx="6" fill="{CYAN}"/><rect x="-176" y="-30" width="30" height="60" rx="6" fill="{AMBER}"/></g>'
    elif kind == "jupiter":
        jx, jy, JR = w * .68, cy, h * .4
        body += f'<clipPath id="cj"><circle cx="{jx}" cy="{jy}" r="{JR}"/></clipPath><circle cx="{jx}" cy="{jy}" r="{JR}" fill="#E8C9A0"/>'
        bands = [(-.7, .14, "#C98F5E"), (-.38, .1, "#F3E2C7"), (-.12, .16, "#B9733F"), (.2, .1, "#F3E2C7"), (.45, .16, "#C98F5E"), (.75, .1, "#A9683B")]
        body += f'<g clip-path="url(#cj)">' + "".join(f'<rect x="{jx-JR}" y="{jy+a*JR-b*JR/2}" width="{2*JR}" height="{b*JR}" fill="{c}"/>' for a, b, c in bands) + f'<ellipse cx="{jx+JR*.3}" cy="{jy+JR*.3}" rx="{JR*.2}" ry="{JR*.11}" fill="#C4472B"/></g>'
        body += f'<circle cx="{w*.26}" cy="{h*.66}" r="{h*.1}" fill="url(#gGrey)"/>'
        body += f'<g transform="translate({w*.24} {h*.3}) rotate(15)"><rect x="-22" y="-18" width="44" height="36" rx="5" fill="#E9ECF2"/><rect x="-118" y="-12" width="88" height="24" fill="{CYAN}"/><rect x="30" y="-12" width="88" height="24" fill="{CYAN}"/><circle cy="-30" r="14" fill="{AMBER}"/></g>'
    elif kind == "rocket":
        body += f'<g transform="translate({cx} {cy}) rotate(30)"><path d="M0 -{R*1.1} C {R*.38} -{R*.6} {R*.38} {R*.3} {R*.3} {R*.7} L -{R*.3} {R*.7} C -{R*.38} {R*.3} -{R*.38} -{R*.6} 0 -{R*1.1} Z" fill="#E9ECF2"/><circle cy="-{R*.25}" r="{R*.14}" fill="{CYAN}"/><path d="M-{R*.3} {R*.3} L -{R*.62} {R*.8} L -{R*.3} {R*.7} Z M{R*.3} {R*.3} L {R*.62} {R*.8} L {R*.3} {R*.7} Z" fill="{AMBER}"/><path d="M-{R*.2} {R*.72} L 0 {R*1.35} L {R*.2} {R*.72} Z" fill="#FF7A3C"/></g>'
    elif kind == "moon":
        body += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#gGrey)"/><g clip-path="url(#cp)" fill="#8D919E" opacity=".6"><circle cx="{cx-R*.3}" cy="{cy-R*.2}" r="{R*.18}"/><circle cx="{cx+R*.35}" cy="{cy+R*.25}" r="{R*.24}"/><circle cx="{cx-R*.1}" cy="{cy+R*.55}" r="{R*.12}"/><circle cx="{cx+R*.2}" cy="{cy-R*.55}" r="{R*.1}"/></g>'
    else:
        body += stars(w, h, 160, seed + 3) + ringed(cx, cy, R * .8)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block">{defs}<rect width="{w}" height="{h}" fill="#0A1030"/>{body}</svg>'


def brand(size=34):
    return f"""<div style="display:flex;align-items:center;gap:14px;font-weight:700;font-size:{size}px;letter-spacing:2px">
<svg width="{size*1.8:.0f}" height="{size*1.3:.0f}" viewBox="-60 -40 120 80"><defs><radialGradient id="gAmber" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#FFD27A"/><stop offset=".55" stop-color="#FFA726"/><stop offset="1" stop-color="#C2571A"/></radialGradient></defs>{ringed(0, 0, 26)}</svg>
<span>SPACE TAMIL <span style="color:{AMBER}">TODAY</span></span></div>"""


def picture(item, w, h, seed):
    if item.get("photo"):
        return f'<img src="file://{os.path.abspath(item["photo"])}" style="width:{w}px;height:{h}px;object-fit:cover;display:block">'
    return art_svg(item.get("art", "stars"), w, h, seed)


def card_html(c, date_ta, seed):
    e = html.escape
    bullets = "".join(f'<li style="display:flex;gap:20px;align-items:flex-start"><span style="flex:none;width:14px;height:14px;border-radius:50%;background:{AMBER};margin-top:18px"></span><span>{e(b)}</span></li>' for b in c["bullets"])
    credit = f'<div style="position:absolute;right:24px;top:446px;font-size:22px;color:#fff;text-shadow:0 1px 5px #000, 0 0 10px #000">{e(c["credit"])}</div>' if c.get("credit") else ""
    return f"""<!doctype html><html lang="ta"><head><meta charset="utf-8"><style>{FONTS}</style></head><body>
<div style="width:1080px;height:1350px;position:relative;overflow:hidden;background:{BG}">
<div style="position:absolute;left:0;top:0">{picture(c, 1080, 490, seed)}</div>
<div style="position:absolute;left:0;top:330px;width:1080px;height:160px;background:linear-gradient(to bottom, rgba(6,10,28,0), {BG})"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:170px;background:linear-gradient(to bottom, rgba(6,10,28,.95), rgba(6,10,28,0))"></div>
<div style="position:absolute;left:48px;top:36px">{brand(34)}</div>{credit}
<div style="position:absolute;left:56px;right:56px;top:478px;bottom:110px;display:flex;flex-direction:column;gap:22px">
<div style="align-self:flex-start;background:{AMBER};color:#1A1203;font-family:'NT';font-weight:700;font-size:30px;line-height:1.5;padding:4px 22px;border-radius:999px">{e(c["kicker"])}</div>
<div style="font-family:'SG','NT';font-weight:700;font-size:{c.get("headline_size", 52)}px;line-height:1.38">{e(c["headline"])}</div>
<ul style="list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px;font-weight:500;font-size:32px;line-height:1.55;color:{PALE}">{bullets}</ul>
</div>
<div style="position:absolute;left:56px;right:56px;bottom:40px;border-top:2px solid #26346B;padding-top:16px;display:flex;justify-content:space-between;font-weight:500;font-size:28px;color:#A9C4E6">
<span>மூலம்: {e(c["source"])}</span><span>{e(date_ta)}</span></div>
</div></body></html>"""


def poster_html(c, date_ta, seed):
    """Full-photo card: big hook headline over the lower part of the picture."""
    e = html.escape
    hl = e(c["headline"])
    if c.get("highlight"):
        hl = hl.replace(e(c["highlight"]), f'<span style="color:{AMBER};white-space:nowrap">{e(c["highlight"])}</span>')
    credit = f'<span>{e(c["credit"])}</span>' if c.get("credit") else "<span></span>"
    return f"""<!doctype html><html lang="ta"><head><meta charset="utf-8"><style>{FONTS}</style></head><body>
<div style="width:1080px;height:1350px;position:relative;overflow:hidden;background:#000">
<div style="position:absolute;left:0;top:{c.get("photo_top", 0)}px">{picture(c, 1080, c.get("photo_height", 1080), seed)}</div>
<div style="position:absolute;left:0;top:640px;width:1080px;height:710px;background:linear-gradient(to bottom, rgba(0,0,0,0), rgba(0,0,0,.88) 42%, #000 70%)"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:170px;background:linear-gradient(to bottom, rgba(0,0,0,.8), rgba(0,0,0,0))"></div>
<div style="position:absolute;left:48px;top:36px">{brand(34)}</div>
<div style="position:absolute;left:64px;right:64px;bottom:108px;text-align:center;font-family:'AK','NT';font-weight:800;font-stretch:75%;font-size:{c.get("headline_size", 84)}px;line-height:1.3;color:#FFF3E6;text-shadow:0 2px 14px #000">{hl}</div>
<div style="position:absolute;left:56px;right:56px;bottom:38px;display:flex;justify-content:space-between;font-weight:500;font-size:24px;color:#B9C7DD">{credit}<span>{e(date_ta)}</span></div>
</div></body></html>"""


def scene_html(text, item, i, n, seed):
    e = html.escape
    last = i == n - 1
    dots = "".join(f'<span style="width:{44 if j == i else 16}px;height:10px;border-radius:5px;background:{AMBER if j == i else "#34457F"}"></span>' for j in range(n))
    size = 84 if len(text) < 42 else 70
    return f"""<!doctype html><html lang="ta"><head><meta charset="utf-8"><style>{FONTS}</style></head><body>
<div style="width:1080px;height:1920px;position:relative;overflow:hidden;background:{BG}">
<div style="position:absolute;left:0;top:0">{picture(item, 1080, 1100, seed)}</div>
<div style="position:absolute;left:0;top:760px;width:1080px;height:340px;background:linear-gradient(to bottom, rgba(6,10,28,0), {BG})"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:380px;background:linear-gradient(to bottom, rgba(6,10,28,1), rgba(6,10,28,.75) 55%, rgba(6,10,28,0))"></div>
<div style="position:absolute;left:0;right:0;top:170px;display:flex;justify-content:center">{brand(40)}</div>{('<div style="position:absolute;right:90px;top:960px;font-size:24px;color:#fff;opacity:.85;text-shadow:0 1px 4px #000">'+e(item["credit"])+'</div>') if item.get("credit") else ""}
<div style="position:absolute;left:80px;right:80px;top:1040px;height:440px;display:flex;align-items:center;justify-content:center;text-align:center;font-family:'SG','NT';font-weight:700;font-size:{size}px;line-height:1.42;color:{AMBER if last else '#fff'}">{e(text)}</div>
<div style="position:absolute;left:0;right:0;top:1510px;display:flex;justify-content:center;gap:12px">{dots}</div>
</div></body></html>"""


def music(path, seconds):
    sr = 44100
    t = np.arange(int(sr * seconds)) / sr
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
    bar = 4.0
    out = np.zeros_like(t)
    for k in range(int(seconds / bar) + 1):
        seg = (t >= k * bar) & (t < (k + 1) * bar + .6)
        tt = t[seg] - k * bar
        env = np.clip(tt / 1.2, 0, 1) * np.clip((bar + .6 - tt) / 1.2, 0, 1)
        for f in chords[k % 4]:
            out[seg] += env * (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 1.004 * tt) + .25 * np.sin(2 * np.pi * 2 * f * tt))
        b = np.clip(tt / .05, 0, 1) * np.exp(-tt * 1.2)
        out[seg] += 1.6 * b * np.sin(2 * np.pi * chords[k % 4][0] / 2 * tt)
    rng = np.random.default_rng(5)
    for k in range(int(seconds * 2)):
        f = rng.choice([659.25, 783.99, 880.0, 987.77, 1318.5])
        seg = (t >= k * .5) & (t < k * .5 + 1.5)
        tt = t[seg] - k * .5
        out[seg] += .35 * np.exp(-tt * 3.5) * np.sin(2 * np.pi * f * tt)
    out *= np.clip(t / 1.5, 0, 1) * np.clip((seconds - t) / 2.5, 0, 1)
    out = (out / np.max(np.abs(out)) * .6 * 32767).astype(np.int16)
    with wave.open(path, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(out.tobytes())


def main(spec_path, outdir):
    spec = json.load(open(spec_path, encoding="utf-8"))
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "_tmp"); os.makedirs(tmp, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        def shot(doc, w, h, png, scale=1):
            f = os.path.join(tmp, "page.html"); open(f, "w", encoding="utf-8").write(doc)
            pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            pg.goto("file://" + os.path.abspath(f)); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
            pg.screenshot(path=png, type="png" if png.endswith("png") else "jpeg"); pg.close()
        for i, c in enumerate(spec.get("cards", [])):
            shot((poster_html if c.get("style") == "poster" else card_html)(c, spec["date_ta"], 11 + i), 1080, 1350, os.path.join(outdir, f'card-{c["id"]}.png'))
        reel = spec.get("reel")
        scenes = []
        if reel:
            n = len(reel["scenes"])
            for i, s in enumerate(reel["scenes"]):
                png = os.path.join(tmp, f"scene{i}.png"); shot(scene_html(s, reel, i, n, 31), 1080, 1920, png, 1.25); scenes.append(png)
        br.close()
    if reel:
        D, X = reel.get("seconds_per_scene", 5), .5
        total = len(scenes) * D - (len(scenes) - 1) * X
        wav = os.path.join(tmp, "music.wav"); music(wav, total)
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for s in scenes: cmd += ["-i", s]
        cmd += ["-i", wav]
        fc = "".join(f"[{i}:v]zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={D*30}:s=1080x1920:fps=30,format=yuv420p[v{i}];" for i in range(len(scenes)))
        prev = "v0"
        for i in range(1, len(scenes)):
            fc += f"[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={i*(D-X):.2f}[x{i}];"; prev = f"x{i}"
        cmd += ["-filter_complex", fc.rstrip(";"), "-map", f"[{prev}]", "-map", f"{len(scenes)}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-t", f"{total}", "-movflags", "+faststart", os.path.join(outdir, "reel.mp4")]
        subprocess.run(cmd, check=True)
    print("done:", sorted(f for f in os.listdir(outdir) if not f.startswith("_")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

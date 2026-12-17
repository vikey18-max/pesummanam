#!/usr/bin/env python3
"""Tamil Newsline Express headline card (1080x1350), style D (black / yellow / red).
Usage: python3 make_tne.py spec.json out.png
spec: {"date_ta": "18 டிசம்பர் 2026", "title": "முக்கிய செய்திகள்",
       "items": [{"place": "யாழ்ப்பாணம்", "headline": "...", "source": "..."}]}   (3 items fit best)
Needs playwright + Chrome and `npm i @fontsource/oswald @fontsource/archivo @fontsource/noto-sans-tamil` next to this file.
All Tamil is set in Noto Sans Tamil (modern letter forms).
"""
import json, os, sys, html
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); F = "file://" + H + "/node_modules/@fontsource/"
CSS = f"""
@font-face{{font-family:'Oswald';font-weight:700;src:url('{F}oswald/files/oswald-latin-700-normal.woff2')}}
@font-face{{font-family:'Archivo';font-weight:800;src:url('{F}archivo/files/archivo-latin-800-normal.woff2')}}
@font-face{{font-family:'NT';font-weight:600;src:url('{F}noto-sans-tamil/files/noto-sans-tamil-tamil-600-normal.woff2')}}
@font-face{{font-family:'NT';font-weight:800;src:url('{F}noto-sans-tamil/files/noto-sans-tamil-tamil-800-normal.woff2')}}
*{{box-sizing:border-box}} body{{margin:0;background:#0A0A0A;color:#fff;font-family:'Archivo','NT',sans-serif}}
.card{{width:1080px;height:1350px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:center;gap:22px;padding:44px 56px 0}}
.tne{{font-family:'Oswald';font-weight:700;font-size:64px;line-height:1;color:#0A0A0A;background:#FFC400;padding:8px 18px 12px;letter-spacing:2px}}
.name{{font-weight:800;font-size:30px;letter-spacing:3px}}
.date{{margin-left:auto;font-family:'Archivo','NT';font-weight:600;font-size:28px;color:#E6E6E6}}
.title{{display:flex;margin:48px 56px 0}}
.title div{{background:#C8102E;font-family:'Archivo','NT';font-weight:800;font-size:54px;line-height:1.35;padding:8px 30px}}
.items{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:44px;padding:0 56px}}
.item{{display:flex;gap:28px;align-items:flex-start}}
.n{{font-family:'Oswald';font-weight:700;font-size:96px;line-height:1;color:#FFC400;width:70px;flex:none}}
.place{{font-family:'Archivo','NT';font-weight:800;font-size:28px;color:#FFC400;line-height:1.4}}
.hl{{font-family:'Archivo','NT';font-weight:800;font-size:44px;line-height:1.38;margin-top:4px}}
.src{{font-family:'Archivo','NT';font-weight:600;font-size:24px;color:#C8C8C8;line-height:1.5;margin-top:8px}}
.foot{{background:#FFC400;color:#0A0A0A;font-family:'Archivo','NT';font-weight:800;font-size:30px;line-height:1.4;padding:18px 56px;text-align:center}}
"""
def build(spec):
    e = html.escape
    items = "".join(f'<div class="item"><div class="n">{i+1}</div><div><div class="place">{e(it["place"])}</div>'
                    f'<div class="hl">{e(it["headline"])}</div><div class="src">{e(it["source"])}</div></div></div>'
                    for i, it in enumerate(spec["items"]))
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="card">'
            f'<div class="top"><div class="tne">TNE</div><div class="name">TAMIL NEWSLINE EXPRESS</div><div class="date">{e(spec["date_ta"])}</div></div>'
            f'<div class="title"><div>{e(spec["title"])}</div></div><div class="items">{items}</div>'
            f'<div class="foot">{e(spec.get("footer","இலங்கை மற்றும் தமிழர் செய்திகள், உடனுக்குடன்"))}</div></div>')
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    tmp = os.path.join(H, "_card.html"); open(tmp, "w").write(build(spec))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350}); pg.goto("file://" + tmp)
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400); pg.screenshot(path=out); b.close()

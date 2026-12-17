#!/usr/bin/env python3
"""Tamil Newsline Express headline card (1080x1350), style D (black / yellow / red).
Usage: python3 make_tne.py spec.json out.png
Headlines card spec: {"date_ta": "18 டிசம்பர் 2026", "title": "முக்கிய செய்திகள்",
       "items": [{"place": "யாழ்ப்பாணம்", "headline": "...", "source": "..."}]}   (3 items fit best)
Single-story card spec: {"type": "story", "kind": "finance" | "breaking", "date_ta": "...",
       "tag": "நிதிச் செய்தி", "place": "கொழும்பு", "headline": "...", "points": ["...", "...", "..."], "source": "..."}
       finance = yellow tag, breaking = red tag. Keep the headline under about 70 characters and 2 to 3 short points.
Photo (either card type, optional): "photo": "lib:<id>" takes a photo and its credit line from the library in photos/
       (find one with `python3 photos/tne_photos.py find <words>`), or "photo": "<local image path>", "credit": "படம்: <name / licence>".
       With a photo the picture fills the top of the card; on a story card use at most 2 points. Without one the card is text only.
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
.story{{flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 56px;gap:30px}}
.tag{{align-self:flex-start;font-family:'Archivo','NT';font-weight:800;font-size:44px;line-height:1.35;padding:8px 28px}}
.tag.finance{{background:#FFC400;color:#0A0A0A}} .tag.breaking{{background:#C8102E;color:#fff}}
.big{{font-family:'Archivo','NT';font-weight:800;font-size:68px;line-height:1.32}}
.rule{{height:8px;width:160px;background:#FFC400}}
.pts{{display:flex;flex-direction:column;gap:20px}}
.pt{{display:flex;gap:20px;font-family:'Archivo','NT';font-weight:600;font-size:36px;line-height:1.45;color:#F2F2F2}}
.pt i{{flex:none;width:16px;height:16px;background:#FFC400;margin-top:18px}}
.ph{{position:relative;height:500px;margin-top:28px;background-size:cover;background-position:center}}
.ph.small{{height:300px}}
.ph:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0) 55%,#0A0A0A 100%)}}
.cr{{position:absolute;right:20px;top:14px;z-index:2;font-family:'Archivo','NT';font-weight:600;font-size:20px;color:#fff;background:rgba(10,10,10,.65);padding:4px 12px}}
.hasph .story{{justify-content:flex-start;gap:20px;padding-top:6px}} .hasph .big{{font-size:56px}} .hasph .pt{{font-size:32px}} .hasph .tag{{font-size:36px;margin-top:-34px;position:relative;z-index:2}}
.hasph .title{{margin-top:-40px;position:relative;z-index:2}} .hasph .items{{gap:26px}} .hasph .hl{{font-size:38px}} .hasph .n{{font-size:80px}}
.foot{{background:#FFC400;color:#0A0A0A;font-family:'Archivo','NT';font-weight:800;font-size:30px;line-height:1.4;padding:18px 56px;text-align:center}}
"""
def build(spec):
    e = html.escape
    ph = ""
    if str(spec.get("photo", "")).startswith("lib:"):   # photo from the library: photos/library.json
        sys.path.insert(0, os.path.join(H, "photos")); import tne_photos
        p = tne_photos.get(spec["photo"][4:]); spec = dict(spec, photo=p["path"], credit=spec.get("credit") or p["credit"])
    if spec.get("photo"):
        url = "file://" + os.path.abspath(spec["photo"])
        small = "" if spec.get("type") == "story" else " small"
        cr = f'<div class="cr">{e(spec["credit"])}</div>' if spec.get("credit") else ""
        ph = f'<div class="ph{small}" style="background-image:url(&quot;{e(url)}&quot;)">{cr}</div>'
    cls = "card hasph" if ph else "card"
    if spec.get("type") == "story":
        pts = "".join(f'<div class="pt"><i></i><div>{e(x)}</div></div>' for x in spec.get("points", []))
        return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="{cls}">'
                f'<div class="top"><div class="tne">TNE</div><div class="name">TAMIL NEWSLINE EXPRESS</div><div class="date">{e(spec["date_ta"])}</div></div>{ph}'
                f'<div class="story"><div class="tag {e(spec.get("kind","breaking"))}">{e(spec["tag"])}</div>'
                f'<div class="place">{e(spec.get("place",""))}</div><div class="big">{e(spec["headline"])}</div><div class="rule"></div>'
                f'<div class="pts">{pts}</div><div class="src">{e(spec["source"])}</div></div>'
                f'<div class="foot">{e(spec.get("footer","இலங்கை மற்றும் தமிழர் செய்திகள், உடனுக்குடன்"))}</div></div>')
    items = "".join(f'<div class="item"><div class="n">{i+1}</div><div><div class="place">{e(it["place"])}</div>'
                    f'<div class="hl">{e(it["headline"])}</div><div class="src">{e(it["source"])}</div></div></div>'
                    for i, it in enumerate(spec["items"]))
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="{cls}">'
            f'<div class="top"><div class="tne">TNE</div><div class="name">TAMIL NEWSLINE EXPRESS</div><div class="date">{e(spec["date_ta"])}</div></div>{ph}'
            f'<div class="title"><div>{e(spec["title"])}</div></div><div class="items">{items}</div>'
            f'<div class="foot">{e(spec.get("footer","இலங்கை மற்றும் தமிழர் செய்திகள், உடனுக்குடன்"))}</div></div>')
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    tmp = os.path.join(H, "_card.html"); open(tmp, "w").write(build(spec))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350}); pg.goto("file://" + tmp)
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400); pg.screenshot(path=out); b.close()

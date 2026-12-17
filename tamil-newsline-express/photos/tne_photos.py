#!/usr/bin/env python3
"""Tamil Newsline Express photo library.

  python3 photos/tne_photos.py find fuel price        best matches for some words (English or Tamil)
  python3 photos/tne_photos.py list                   every photo in the library
  python3 photos/tne_photos.py add <id> "File:Name on Commons.jpg" "<Tamil label>" "<tags>" "<what it shows>"
                                                      fetch a new photo from Wikimedia Commons into the library
  python3 photos/tne_photos.py credits                rewrite CREDITS.md from library.json

In a card spec, write "photo": "lib:<id>" (for example "lib:fuel"); make_tne.py then fills in the file and
the credit line from library.json. Rules for what may be added are in ../RULES.md (Public domain, CC0 or CC BY only).
"""
import json, os, re, sys, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(H, "library.json")
UA = "TNEPhotoLibrary/1.0 (https://www.facebook.com/TamilNewsLine; https://github.com/vikey18-max/pesummanam)"
ALLOWED = re.compile(r"^(public domain|cc0|cc by \d|pd\b|no restrictions)", re.I)

def load():
    return json.load(open(LIB, encoding="utf-8")) if os.path.exists(LIB) else []

def save(lib):
    lib.sort(key=lambda x: (x["group"], x["id"]))
    json.dump(lib, open(LIB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    credits(lib)

def get(pid):
    for x in load():
        if x["id"] == pid:
            return dict(x, path=os.path.join(H, x["file"]))
    raise SystemExit(f"photo library: no photo with id '{pid}' (run: python3 photos/tne_photos.py list)")

def find(words):
    ws = [w.lower() for w in words]; hits = []
    for x in load():
        hay = (x["id"].replace("-", " ") + " " + x["tags"] + " " + x["ta"] + " " + x["shows"]).lower()
        toks = set(hay.split())
        s = sum(3 if w in toks else 1 if w in hay else 0 for w in ws) + (4 if " ".join(ws) == x["id"].replace("-", " ") else 0)
        if s: hits.append((s, x))
    return [x for s, x in sorted(hits, key=lambda t: -t[0])]

def credit_line(artist, licence):
    if re.match(r"^(public domain|cc0|pd\b|no restrictions)", licence, re.I) and (not artist or len(artist) > 40):
        return "படம்: Wikimedia Commons"
    lic = "பொது உரிமை" if re.match(r"^(public domain|pd\b|no restrictions)", licence, re.I) else licence
    return f"படம்: {artist} / Wikimedia Commons ({lic})"

def credits(lib):
    rows = ["# Photo library for Tamil Newsline Express cards",
            "", "Made from `library.json` by `tne_photos.py`; do not edit by hand. Every file is Public domain, CC0 or CC BY.",
            "In a card spec use `\"photo\": \"lib:<id>\"`. A topic photo illustrates the subject; it must not be presented as the actual event.",
            "", "| id | file | what it shows | licence | credit line on the card | source |", "|---|---|---|---|---|---|"]
    for x in lib:
        rows.append(f'| {x["id"]} | {x["file"]} | {x["shows"]} | {x["licence"]} | {x["credit"]} | {x["source"]} |')
    open(os.path.join(H, "CREDITS.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")

def add(pid, title, ta, tags, shows, group="topics"):
    """Fetch one Commons file (checked licence), save it 1600 px wide and record it."""
    from PIL import Image
    q = urllib.parse.urlencode({"action": "query", "titles": title, "prop": "imageinfo", "iiprop": "url|size|extmetadata",
                                "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl", "iiurlwidth": "1920", "format": "json"})
    r = json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers={"User-Agent": UA}), timeout=40))
    ii = next(iter(r["query"]["pages"].values()))["imageinfo"][0]; em = ii["extmetadata"]
    lic = em.get("LicenseShortName", {}).get("value", "")
    if not ALLOWED.match(lic) or re.search(r"SA|NC|ND", lic.upper()):
        raise SystemExit(f"not allowed: licence is '{lic}' (only Public domain, CC0 or CC BY)")
    artist = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", em.get("Artist", {}).get("value", ""))).strip()
    tmp = os.path.join(H, "_dl.jpg")
    open(tmp, "wb").write(urllib.request.urlopen(urllib.request.Request(ii.get("thumburl", ii["url"]).replace("thumb.wikimedia.org", "upload.wikimedia.org").split("?")[0], headers={"User-Agent": UA}), timeout=60).read())
    im = Image.open(tmp).convert("RGB"); im.thumbnail((1600, 1600)); fn = pid + ".jpg"; im.save(os.path.join(H, fn), quality=86); os.remove(tmp)
    lib = [x for x in load() if x["id"] != pid]
    lib.append({"id": pid, "group": group, "file": fn, "ta": ta, "tags": tags, "shows": shows, "licence": lic, "licence_url": em.get("LicenseUrl", {}).get("value", ""),
                "artist": artist, "credit": credit_line(artist, lic), "source": ii["descriptionurl"], "width": im.width, "height": im.height})
    save(lib); print("added", fn, "|", lic, "|", credit_line(artist, lic))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == "find":
        for x in find(a[1:])[:5]: print(f'lib:{x["id"]:<24} {x["ta"]:<18} {x["shows"]}  [{x["credit"]}]')
    elif a[0] == "list":
        for x in load(): print(f'{x["group"]:<8} lib:{x["id"]:<24} {x["ta"]:<18} {x["shows"]}')
    elif a[0] == "add": add(*a[1:7])
    elif a[0] == "credits": credits(load())

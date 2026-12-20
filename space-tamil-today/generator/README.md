# Space Tamil Today generator

News cards (1080x1350) and a daily reel (1080x1920) for the Facebook page "Space Tamil Today".

- Setup (in this folder): `npm i @fontsource/noto-sans-tamil @fontsource/space-grotesk @fontsource-variable/anek-tamil`; needs Python with playwright + numpy, Google Chrome at /usr/bin/google-chrome, ffmpeg.
- Run: `python3 make_stt.py spec.json outdir` -> `card-<id>.png` files and `reel.mp4`. See `example-day-spec.json`.
- Each card and the reel take `"photo": "<local path>"` and `"credit": "படம்: NASA"`. Without a photo, `"art"` (earth, telescope, jupiter, rocket, moon, stars) draws an illustration.
- Keep headlines to about 3-4 lines at the default size (roughly 90 characters) and 3 bullets of at most 2 lines each, or the text runs into the footer. Always look at the output before posting.

## Cover rule
Facebook shows a video's first frame as its cover. The reel's first frame must be complete: photo, brand and the first line of text, with no fade from black. `make_stt.py` already does this (scene 0 is drawn in full at frame 0); keep it that way and check the first frame after rendering.

## Poster style (the owner's chosen card style since 20 Dec 2026)
All daily cards use `"style": "poster"`: one full NASA/ESA photo with a single big headline over its lower part, set in Anek Tamil narrow (the font the owner picked). See `example-poster-spec.json`.
- Fields: `id`, `style`, `headline`, `highlight` (one name inside the headline, shown in amber, optional), `photo`, `credit`. Optional: `headline_size` (default 84), `photo_height` (default 1080), `photo_top`.
- Headline: one short phrase of about 5 to 8 words, in the owner's own style, for example "நட்சத்திர பிறப்பை படம் பிடித்த ஜேம்ஸ் வெப் தொலைநோக்கி". No bullet points, no quote marks around names, at most 3 lines on the card.
- A poster card needs a real photo; the photo's subject should sit in the upper two thirds, because the headline covers the bottom third.
- The details go in the caption, not on the card.

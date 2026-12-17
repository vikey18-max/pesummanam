# Space Tamil Today generator

News cards (1080x1350) and a daily reel (1080x1920) for the Facebook page "Space Tamil Today".

- Setup (in this folder): `npm i @fontsource/noto-sans-tamil @fontsource/space-grotesk`; needs Python with playwright + numpy, Google Chrome at /usr/bin/google-chrome, ffmpeg.
- Run: `python3 make_stt.py spec.json outdir` -> `card-<id>.png` files and `reel.mp4`. See `example-day-spec.json`.
- Each card and the reel take `"photo": "<local path>"` and `"credit": "படம்: NASA"`. Without a photo, `"art"` (earth, telescope, jupiter, rocket, moon, stars) draws an illustration.
- Keep headlines to about 3-4 lines at the default size (roughly 90 characters) and 3 bullets of at most 2 lines each, or the text runs into the footer. Always look at the output before posting.

## Cover rule
Facebook shows a video's first frame as its cover. The reel's first frame must be complete: photo, brand and the first line of text, with no fade from black. `make_stt.py` already does this (scene 0 is drawn in full at frame 0); keep it that way and check the first frame after rendering.

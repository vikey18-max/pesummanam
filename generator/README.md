# Pesum Manam reel generator

Tamil motivational reels for the Facebook page "Pesum Manam" (பேசும் மனம்). Everything is drawn in code.

- Render: `python3 make_signs.py specs/<spec>.json out.mp4` (about 60-90 s for a 25 s reel; needs Pillow with raqm, numpy, ffmpeg).
- Preview stills: `STILLS=5.5,10.1,14.7,19.3 python3 make_signs.py specs/<spec>.json x.mp4` writes PNGs to /tmp/signs.
- Do not render two reels at the same time (they share /tmp/signs/music.wav).
- A spec is a list of scenes: `hook`, then content scenes, then `outro`. Optional `tip` scene (advice line, no progress dot). `"face": -1` makes the mascot look left.
- Each scene kind is a function `sc_<kind>(t, T)` registered in `SCENES`. A new idea needs a new scene function.
- Layout: text sits at y 430-800 (up to 4 lines), so props must stay below y 830. Floor is y 1330. Keep sentences short (3 lines or fewer is best).
- Cover: Facebook shows the first frame as the reel's cover. The hook scene therefore draws its full title and the mascot at t=0 with no fade-in. Never start a reel on an empty frame; check with `STILLS=0`.
- Pacing (set 17 Dec 2026 after the first reels averaged about 6 s watched out of 25-28 s): hook 1.6 s, content scenes 3.2 s each, outro 2.6 s, about 17 s in total. The hook text is a curiosity line or question, not the plain title. Put the strongest point first and the most relatable one last. In a content scene the mascot's main action must land within the first 1.5 s. Keep each line to about 8 words so it can be read in 3 s.
- Outro: ask something that takes one word or a number to answer.
- Voice-over scripts: `voice-scripts/scripts-2-weeks.json` holds 42 scripts (14 days x 3) that the owner is recording. Their topics are reserved in `topics-log.md`; do not reuse them for text-only reels.
- Look: dark green theme, cream sprout mascot, logo top right, soft piano. Never the old gold stick figure or brown theme.
- Tamil: modern script only (Noto Sans Tamil). No old-style letter forms.
- Videos go in `reels/` and are posted from their raw.githubusercontent.com links.
- `topics-log.md` lists every topic and scene already used. Do not repeat them.

## Split-screen format (current, since 20 Dec 2026)
New text-only reels use `split/` ("one situation, two responses"), not the sprout mascot in `make_signs.py`. Read `split/README.md`. The owner's voice-over reels use three other styles (geometric, matchstick, ink figures) and are built separately.

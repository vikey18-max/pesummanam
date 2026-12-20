# Split-screen reels ("one situation, two responses")

The format for Pesum Manam's daily text-only reels since 20 Dec 2026. It replaced the green sprout mascot (`../make_signs.py`), which is no longer used for new reels.

One situation, shown twice at the same time:
- **Top half**: the response that hurts. Dark, rainy street. Captions with one keyword in red.
- **Bottom half**: the response that helps. Warm, sunny meadow. Captions with one keyword in green.

About 11 to 12 seconds, 1080x1920, original piano or beat music, no voice. Everything is drawn in code.

## Run
```
pip install cairocffi pillow numpy          # --break-system-packages if pip asks for it
python3 split.py stories/tholvi.py out.mp4
STILLS=0,2,4.6,6.3,8.4,11 python3 split.py stories/tholvi.py x.mp4    # previews in /tmp/split
```

## Files
- `split.py`: the engine. Backgrounds, the stick figure with a face, props and effects, captions, title, watermark, music, encoding.
- `stories/<name>.py`: one reel. `stories/tholvi.py` ("after a failure") is the worked example: copy it.
- `styles.py`, `make_story.py`, `music.py`: helper libraries (poses, fonts, music). `fonts/`: Baloo Thambi 2 (modern Tamil letter forms).

## Writing a new story
A story file sets `TITLE`, `TOP`, `BOT`, `DUR`, `T1`, `T2`, `MUSIC` and defines `top(cr, t, E)` and `bottom(cr, t, E)`.

Timeline: from 0 to `T1` both halves show the same situation and the same starting pose. At `T1` the first caption pair appears and the two figures start to differ. At `T2` the second caption pair appears and each half reaches its ending. Usual values: `DUR = 11.5, T1 = 3.0, T2 = 6.6`.

Text rules:
- `TITLE`: the situation, 2 to 4 Tamil words ("ஒரு தோல்விக்குப் பிறகு"). It is on screen from frame 0, so it is the cover.
- `TOP` and `BOT`: two captions each, 2 to 4 words, describing what the person does ("தன்னையே குறை சொல்கிறார்"). Exactly one keyword per caption is coloured: `RED` in `TOP`, `GREEN` in `BOT`. Put a space at the end of a part that is followed by another part.
- Modern Tamil script only. Natural, kind wording. The top half shows a common unhelpful habit, never something shameful.

Drawing rules (coordinates are local to one half: 1080 x 960, ground line `E.GYL` = 740):
- Keep the figure and props between y 260 and y 760. Captions cover the bottom 210 px of the top half and the top 190 px of the bottom half.
- Top half: `E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)` and finish with `E.rain(cr, t)`.
- Bottom half: start with `E.rays(cr, t, amount)`, draw the figure with `E.HEAD_WARM`, finish with `E.leaves(cr, t); E.birds(cr, t)`.
- Poses: `E.pose(x=..., fua, ffa, bua, bfa, fth, fsh, bth, bsh, torso, nod, lift, hipy)`. Angles are degrees from straight down, positive towards the right; 180 is straight up. `f` = front limb, `b` = back limb; `ua/fa` upper arm / forearm, `th/sh` thigh / shin. `torso` negative leans forward (right). `hipy` sets the hip height for sitting (84 sits on `E.block`). Blend with `E.mix(A, B, u)`, walk with `E.walk(x, phase, amp)`, then `J = E.joints(P)`.
- Face: `dict(brow, mouth, eyes, lx, ly)`. `brow` -1 worried to 0 flat (never above 0.15, it looks angry). `mouth` -1 frown to +1 smile. `eyes`: "open", "closed", "happy".
- Ready-made props: `E.paper`, `E.lamp`, `E.block`, `E.alert` (red notification), `E.bulb`, `E.sparkles`, `E.star`, `E.heart`, `E.rain`, `E.rays`, `E.leaves`, `E.birds`. Draw anything else with cairo directly (phone, bed, door, plate, book, clock ...). Each story should have at least one prop of its own in each half so reels do not all look the same.
- The two halves must tell the same situation with the same starting prop, then clearly different endings (slumped / closed in vs upright / open, with the face matching).

## Check before posting
- Stills at 0, just after `T1`, just before `T2`, just after `T2`, and the end. Look at them: nothing overlaps the captions, no limb bends the wrong way, faces match the mood, Tamil text is complete and not clipped.
- Frame 0 shows the title and both figures (Facebook uses the first frame as the cover).
- `ffprobe`: 1080x1920, has audio, 9 to 14 s.

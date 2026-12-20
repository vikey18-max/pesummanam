"""After a failure. Example story for split.py: copy this file, change the text and write new top() and bottom().
Timeline: 0..T1 the situation (same in both halves), T1 first caption pair, T2 second caption pair, ends at DUR.
All drawing coordinates are local to one half: 1080 wide, 960 high, ground line at E.GYL (740).
Keep the figure and props between y 260 and 760; captions cover the bottom 210 px of the top half and the top 190 px of the bottom half.
"""
import math

TITLE = "ஒரு தோல்விக்குப் பிறகு"
WHITE, RED, GREEN = (255, 255, 255), (255, 104, 92), (86, 214, 132)
TOP = [[("தன்னையே ", WHITE), ("குறை சொல்கிறார்", RED)], [("முயற்சியை ", WHITE), ("நிறுத்துகிறார்", RED)]]      # one keyword in red per line
BOT = [[("தவறிலிருந்து ", WHITE), ("கற்கிறார்", GREEN)], [("மீண்டும் ", GREEN), ("முயல்கிறார்", WHITE)]]          # one keyword in green per line
DUR, T1, T2 = 11.5, 3.0, 6.6
MUSIC = ("emotional", 11)      # (style, seed): style is motivation | curious | emotional; use a new seed for every reel


def top(cr, t, E):   # blames himself, then gives up
    E.lamp(cr, on=E.ease((t - T2 - 0.6) / 0.8)); E.block(cr, 440, 690)
    stand = E.pose(x=600, fua=55, ffa=118, nod=-10, torso=-3)
    blame = E.pose(x=600, fua=40, ffa=100, bua=-150, bfa=-205, nod=-16 + 5 * math.sin(t * 9), torso=-8)
    sit = E.pose(x=570, hipy=84, torso=-22, nod=-26, fth=84, fsh=2, bth=76, bsh=-4, fua=40, ffa=70, bua=30, bfa=62)
    J = E.joints(E.mix(E.mix(stand, blame, (t - T1) / 0.5), sit, (t - T2 - 0.3) / 0.8))
    sad = E.clamp((t - T1) / 0.6)
    face = dict(brow=-0.6 - 0.4 * sad, mouth=-0.5 - 0.5 * sad, ly=4 + 6 * sad, lx=8, eyes="closed" if t > T2 + 0.9 else "open")
    drop = E.clamp((t - T2) / 0.7)   # the paper slips out of the hand and lands on the wet ground
    if drop <= 0: E.paper(cr, J["fha"][0] + 30, J["fha"][1] - 40, -0.12, bad=1)
    else: E.paper(cr, E.lerp(J["fha"][0] + 30, 800, drop), E.lerp(J["fha"][1] - 40, E.GYL - 12, drop * drop), -0.12 + 1.7 * drop, bad=1)
    E.draw_fig(cr, J, face, E.HEAD_DARK, rim=E.RIM)
    if t > T1:   # the self-blame piles up around the head
        hx, hy = J["head"]; fade = 1 - 0.6 * E.ease((t - T2 - 0.5) / 1.0)
        for i in range(6):
            a = -2.9 + i * 0.52 + 0.08 * math.sin(t * 3 + i); r = 118 + 22 * (i % 2)
            E.alert(cr, hx + r * math.cos(a), hy + r * math.sin(a) * 0.9 - 10 * math.sin(t * 4 + i), E.pop(t, T1 + 0.15 + i * 0.28), fade)
    E.rain(cr, t)


def bottom(cr, t, E):   # learns from the mistake, then tries again
    E.rays(cr, t, E.ease((t - T2) / 1.2))
    learn = E.ease((t - T1) / 0.6); go = E.ease((t - T2) / 0.7)
    stand = E.pose(x=560, fua=55, ffa=118, nod=-10, torso=-3)
    study = E.pose(x=560, fua=62, ffa=128, bua=-40, bfa=-118 + 5 * math.sin(t * 11), nod=-8, torso=-2)
    x = E.lerp(560, 640, E.ease((t - T2) / 1.6))
    win = E.pose(x=x, fua=150, ffa=172, bua=-28, bfa=-40, nod=2, torso=1, lift=14 * abs(math.sin((t - T2 - 1.6) * 6)) * (t > T2 + 1.6))
    walking = E.walk(x, t * 6, amp=20); walking.update(fua=150 * go, ffa=172 * go)
    J = E.joints(E.mix(stand, study, learn) if t < T2 else E.mix(walking, win, (t - T2 - 1.4) / 0.4))
    mood = E.clamp(learn * 0.5 + go * 0.6)
    face = dict(brow=-0.6 + 0.7 * mood, mouth=-0.5 + 1.5 * mood, lx=8, ly=4 - 4 * mood, eyes="happy" if t > T2 + 1.6 else "open")
    good = E.ease((t - T2 - 1.0) / 0.5); hx, hy = J["fha"]
    E.paper(cr, hx + 30 - 20 * go, hy - 40 - 20 * go, -0.12 + 0.12 * go, bad=(1 - 0.75 * learn) * (1 - good), good=good, notes=learn, glow=good, s=1 + 0.25 * good)
    E.draw_fig(cr, J, face, E.HEAD_WARM)
    E.bulb(cr, J["head"][0] + 120, J["head"][1] - 110, E.pop(t, T1 + 0.9) * (1 - E.ease((t - T2) / 0.5)))
    if good > 0: E.sparkles(cr, hx + 20, hy - 60, t - T2 - 1.0)
    E.leaves(cr, t); E.birds(cr, t)

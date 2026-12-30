# ভিডিও ৫ (লং, ১৯২০x১০৮০): রুটিওয়ালাকে নিয়ে একটা গুজব। কণ্ঠ ও বাদ্যযন্ত্র নেই; ইঞ্জিন toon.py, শব্দ nature.py।
# চালানো: python3 story5.py (ভিডিও) | --sheet (যাচাইয়ের ফ্রেম) | --thumb
import math, os, subprocess, sys
import cairo
from PIL import Image
import nature
from toon import clamp, ease, back, seg, lerp, mix, rgb, circle, rrect, poly, stroke, pose, blend, walk, man, text, text_surface, shadow, OUT

W, H, FPS, GY = 1920, 1080, 30, 880
HERE = os.path.dirname(os.path.abspath(__file__)); FOLDER = os.path.join(HERE, "videos", "005-bakery")
WHITE, GOLD, RED, GREEN, BLUE = (255, 255, 255), (255, 218, 110), (255, 130, 110), (160, 236, 150), (170, 214, 255)

# ---------- মানুষ ----------
CAST = {"nora": dict(shirt=(190, 82, 122), s=1.0), "eli": dict(shirt=(236, 170, 56), s=.68), "sam": dict(shirt=(84, 124, 176), s=1.05),
        "ana": dict(shirt=(96, 150, 96), s=.96), "leo": dict(shirt=(140, 98, 184), s=1.02), "kim": dict(shirt=(200, 110, 70), s=.94),
        "clerk": dict(shirt=(90, 90, 116), s=1.0), "man": dict(shirt=(70, 70, 82), s=1.04)}
POSES = {"stand": pose(), "talk": pose(h1=(100, -268)), "point": pose(h1=(150, -290)), "think": pose(h1=(34, -300), head=(14, -356)),
         "sad": pose(head=(24, -344), neck=(8, -294), h0=(-20, -160), h1=(26, -160)), "cry": pose(head=(22, -346), neck=(10, -294), h0=(36, -322), h1=(56, -330)),
         "hold": pose(h0=(64, -224), h1=(108, -232)), "give": pose(h1=(140, -240)), "up": pose(h0=(-90, -390), h1=(100, -396)),
         "shock": pose(neck=(-12, -300), head=(-18, -366), h0=(40, -280), h1=(62, -300)), "cross": pose(h0=(40, -236), h1=(-12, -230)),
         "kneel": pose(hip=(-10, -100), neck=(22, -210), head=(38, -270), h0=(70, -60), h1=(116, -46), f0=(-60, 0), f1=(34, 0)),
         "sit": pose(hip=(0, -118), neck=(12, -242), head=(20, -306), h0=(70, -170), h1=(100, -176), f0=(84, 0), f1=(120, 0))}

def key(keys, t):
    """keys [(সময়, মান)] থেকে (আগের, পরের, k)"""
    a = keys[0]
    for b in keys[1:]:
        if t < b[0]: return a, b, seg(t, a[0], b[0])
        a = b
    return a, a, 1.0

def actor(c, t, who, x, p="stand", face=1, mood="flat"):
    xs = x if isinstance(x, list) else [(0, x)]; ps = p if isinstance(p, list) else [(0, p)]
    a, b, k = key(xs, t); px = lerp(a[1], b[1], k)
    cur = POSES[ps[0][1]]; prev = cur
    for at, name in ps[1:]:
        if t >= at: prev, cur = cur, blend(cur, POSES[name], ease(seg(t, at, at + .45)))
    moving = a[1] != b[1] and a[0] < t < b[0]
    if moving: face = 1 if b[1] > a[1] else -1; cur = walk(abs(px - a[1]), face)
    if isinstance(face, list): face = key(face, t)[0][1]
    if isinstance(mood, list): mood = [m for at, m in mood if t >= at][-1]
    spec = CAST[who]; s = spec["s"]
    shadow(c, px, GY + 6, 80 * s, .25)
    P = man(c, px, GY, cur, face, spec["shirt"], s, t, (sum(map(ord, who)) % 7) * .9)
    hx, hy = P["head"]; r = 55 * s
    if who in ("nora", "ana", "kim"):  # চুল
        hair = {"nora": (70, 42, 40), "ana": (196, 130, 60), "kim": (40, 36, 52)}[who]
        c.new_path(); c.arc(hx, hy - 3, r + 3, 1.02 * math.pi, 1.98 * math.pi); c.close_path(); rgb(c, hair); c.fill()
        circle(c, hx - face * r * .92, hy - r * .5, r * .42, hair, 4)
    if who == "eli": poly(c, [(hx - r, hy - r * .55), (hx - r * .5, hy - r * 1.35), (hx, hy - r), (hx + r * .5, hy - r * 1.4), (hx + r, hy - r * .55), (hx, hy - r * .75)], (80, 52, 40), 4)
    if who == "sam":  # রুটিওয়ালার টুপি, গোঁফ, অ্যাপ্রন
        rrect(c, hx - 40, hy - 92, 80, 46, 8, WHITE, 5)
        for dx in (-30, 0, 30): circle(c, hx + dx, hy - 96, 24, WHITE, 5)
        rrect(c, hx - 34, hy - 84, 68, 30, 4, WHITE)
        stroke(c, [(hx + face * 2, hy + 20), (hx + face * 46, hy + 16)], (90, 80, 90), 10, 0)
        n, h = P["neck"], P["hip"]; poly(c, [(lerp(n[0], h[0], .3) - 24, lerp(n[1], h[1], .3)), (lerp(n[0], h[0], .3) + 24, lerp(n[1], h[1], .3)), (h[0] + 38, h[1] + 44), (h[0] - 38, h[1] + 44)], (242, 238, 228), 5)
    if who == "man": rrect(c, hx - 70, hy - 52, 140, 16, 8, (50, 46, 60), 4); rrect(c, hx - 42, hy - 92, 84, 44, 10, (50, 46, 60), 4)
    if who == "clerk":
        for dx in (6, 36): c.new_path(); c.arc(hx + face * dx, hy - 10, 16, 0, 2 * math.pi); rgb(c, OUT); c.set_line_width(5); c.stroke()
    # মুখ
    for dx in (6, 34): circle(c, hx + face * dx * s, hy - 10 * s, 7 * s, OUT)
    mx = hx + face * 20 * s; c.set_line_width(6)
    if mood == "open": circle(c, mx, hy + 24 * s, 11 * s, (120, 36, 52), 4)
    else:
        a0, a1 = {"happy": (.15, .85), "sad": (1.2, 1.8), "flat": (.4, .6)}[mood]
        c.new_path(); c.arc(mx, hy + {"happy": 8, "sad": 36, "flat": -2}[mood] * s, (17 if mood != "flat" else 30) * s, a0 * math.pi, a1 * math.pi); rgb(c, OUT); c.stroke()
    if mood == "sad" and ps[-1][1] == "cry" and t >= ps[-1][0]:
        for i in range(2):
            q = (t * 1.1 + i / 2) % 1; circle(c, hx + face * (8 + 26 * i), hy + 4 + 70 * q, 8, BLUE, 3, 1 - q)
    return P

# ---------- দৃশ্যপট ----------
def sky(c, top, low):
    g = cairo.LinearGradient(0, 0, 0, GY)
    g.add_color_stop_rgb(0, *[v / 255 for v in top]); g.add_color_stop_rgb(1, *[v / 255 for v in low]); c.set_source(g); c.paint()

def bread(c, x, y, s=1.0, col=(214, 148, 70)):
    c.save(); c.translate(x, y); c.scale(1.5 * s, s); circle(c, 0, 0, 24, col, 4); c.restore()
    for dx in (-14, 4): stroke(c, [(x + dx * s, y - 12 * s), (x + (dx + 12) * s, y + 2 * s)], (255, 218, 150), 5, 0)

def board(c, x, y, s, size=40, col=(250, 240, 214), tcol=OUT):
    surf = text_surface(s, size, fill=tcol, edge=tcol, width=0); w, h = surf[2]
    rrect(c, x - w / 2 - 22, y - h / 2 - 16, w + 44, h + 32, 10, col, 5); text(c, s, x, y, size, fill=tcol, edge=tcol, width=0)

def street(c, t, night=False, loaves=9, shut=False, sale=False, price=None):
    sky(c, *(((18, 22, 52), (70, 66, 108)) if night else ((132, 190, 232), (255, 226, 188))))
    circle(c, 170, 150, 60, (232, 236, 255) if night else (255, 244, 200))
    for i in range(5): 
        x = (i * 430 + t * (8 + i)) % 2200 - 140; y = 90 + i * 37 % 150
        for dx, dy, r in ((0, 0, 34), (40, -14, 44), (84, 4, 30)): circle(c, x + dx, y + dy, r, (60, 60, 96) if night else (250, 250, 255), a=.8)
    d = .45 if night else 0
    for x, w, h, col in ((-40, 330, 470, (188, 132, 128)), (290, 240, 380, (150, 160, 180)), (1420, 260, 520, (170, 176, 140)), (1680, 300, 420, (204, 160, 116))):
        col = mix(col, (20, 20, 46), d); rrect(c, x, GY - h, w, h, 8, col, 6)
        for i in range(2):
            for j in range(3): rrect(c, x + 36 + i * (w - 140), GY - h + 40 + j * 120, 68, 76, 8, (255, 210, 120) if night and (i + j + x) % 3 == 0 else mix(col, (30, 40, 70), .45), 5)
    wall = mix((236, 196, 150), (30, 26, 56), d)
    rrect(c, 560, 250, 830, GY - 250, 10, wall, 7); poly(c, [(530, 260), (610, 150), (1340, 150), (1420, 260)], mix((176, 84, 72), (30, 26, 56), d), 7)
    board(c, 975, 210, "SAM'S BAKERY", 56, mix((255, 236, 190), (60, 50, 70), d * .8))
    for i in range(10):  # ছাউনি
        poly(c, [(560 + i * 83, 300), (643 + i * 83, 300), (660 + i * 83, 380), (577 + i * 83 - 34, 380)], mix((214, 82, 80) if i % 2 else (250, 240, 224), (30, 26, 56), d), 5)
    rrect(c, 610, 420, 460, 290, 12, (255, 206, 120) if not shut else (58, 52, 70), 8)
    for row, y in enumerate((540, 650)):
        stroke(c, [(622, y + 30), (1058, y + 30)], (150, 98, 66), 12, 0)
        for i in range(5):
            if row * 5 + i < loaves: bread(c, 660 + i * 90, y, 1.15)
    rrect(c, 1130, 420, 200, GY - 420, 10, mix((140, 92, 62), (30, 26, 56), d), 7); circle(c, 1300, 660, 11, GOLD, 4)
    if price: board(c, 1000, 448, price, 38)
    if shut:
        for a, b in (((590, 440), (1090, 690)), ((590, 690), (1090, 440)), ((1112, 560), (1350, 640))):
            stroke(c, [a, b], (168, 120, 78), 40)
        board(c, 840, 565, "CLOSED", 74, (120, 40, 50), WHITE)
    if sale: board(c, 1230, 500, "FOR SALE", 44, (250, 214, 80))
    rrect(c, -20, GY - 6, W + 40, H - GY + 30, 0, mix((150, 136, 130), (20, 20, 40), d))
    for i in range(16): stroke(c, [(i * 140 - 60, H + 20), (i * 140 + 60, GY)], mix((120, 108, 108), (10, 10, 30), d), 5, 0)

def home(c, t, night=False):
    wall = (92, 84, 122) if night else (232, 208, 176); sky(c, mix(wall, (30, 20, 40), .25), wall)
    rrect(c, 1330, 210, 330, 300, 14, (26, 34, 76) if night else (168, 214, 244), 12); stroke(c, [(1495, 210), (1495, 510)], (150, 108, 80), 12)
    circle(c, 1420, 290, 34, (232, 236, 255) if night else (255, 236, 150))
    rrect(c, 170, 300, 320, 26, 6, (130, 90, 66), 5)
    for i, col in enumerate(((180, 80, 80), (80, 130, 160), (200, 170, 90))): rrect(c, 200 + i * 80, 222, 54, 78, 8, col, 5)
    rrect(c, -20, GY - 6, W + 40, H, 0, (140, 98, 74))
    for i in range(12): stroke(c, [(i * 180, GY), (i * 180 - 110, H)], (110, 76, 60), 5, 0)
    if night: circle(c, 920, 300, 280, (255, 196, 110), a=.14); stroke(c, [(920, 0), (920, 270)], (60, 50, 60), 8, 0); circle(c, 920, 300, 34, (255, 224, 140), 5)

def table(c, x=960, w=420):
    rrect(c, x - w / 2, 696, w, 30, 10, (160, 108, 74), 6)
    for dx in (-w / 2 + 30, w / 2 - 54): rrect(c, x + dx, 724, 26, GY - 724, 4, (130, 88, 62), 5)

def office(c, t):
    sky(c, (150, 166, 170), (214, 222, 214))
    board(c, 960, 170, "SCHOOL OFFICE", 60, (70, 96, 112), WHITE)
    for i in range(3): rrect(c, 200 + i * 190, 330, 150, 200, 8, (232, 224, 204), 6); [stroke(c, [(222 + i * 190, 370 + j * 36), (326 + i * 190, 370 + j * 36)], (150, 140, 130), 7, 0) for j in range(4)]
    circle(c, 1500, 330, 90, WHITE, 8); stroke(c, [(1500, 330), (1500, 268)], OUT, 6, 0); a = t * .6; stroke(c, [(1500, 330), (1500 + 58 * math.sin(a), 330 - 58 * math.cos(a))], (200, 60, 60), 5, 0)
    rrect(c, -20, GY - 6, W + 40, H, 0, (124, 110, 112))

def envelope(c, x, y, s=1.0, label=None):
    rrect(c, x - 60 * s, y - 40 * s, 120 * s, 80 * s, 6, (240, 218, 166), 5); stroke(c, [(x - 60 * s, y - 38 * s), (x, y + 6 * s), (x + 60 * s, y - 38 * s)], (170, 140, 100), 5, 0)
    if label: text(c, label, x, y + 14 * s, int(30 * s), fill=OUT, edge=OUT, width=0)

def paper(c, x, y, w, h, lines, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); rrect(c, -w / 2, -h / 2, w, h, 12, (255, 250, 238), 7)
    for i, (s, size, col) in enumerate(lines): text(c, s, 0, -h / 2 + 62 + i * 84, size, fill=col, edge=col, width=0)
    c.restore()

def jar(c, x, y, n, label=None):
    rrect(c, x - 66, y - 150, 132, 150, 24, (196, 232, 240), 6, .75); rrect(c, x - 50, y - 172, 100, 28, 8, (150, 108, 76), 5)
    for i in range(n): circle(c, x - 38 + (i % 4) * 26, y - 20 - (i // 4) * 24, 15, GOLD, 4)
    if label: board(c, x, y - 92, label, 30)

def bicycle(c, x, y):
    for dx in (-100, 100):
        c.new_path(); c.arc(x + dx, y - 70, 66, 0, 2 * math.pi); rgb(c, OUT); c.set_line_width(14); c.stroke()
    stroke(c, [(x - 100, y - 70), (x - 30, y - 160), (x + 60, y - 160), (x + 100, y - 70), (x, y - 70), (x - 30, y - 160)], (214, 70, 70), 12)
    stroke(c, [(x, y - 70), (x - 42, y - 186), (x - 70, y - 186)], (214, 70, 70), 12); stroke(c, [(x + 60, y - 160), (x + 50, y - 214), (x + 86, y - 214)], OUT, 10, 0)
    rrect(c, x + 70, y - 196, 80, 58, 8, (170, 120, 76), 5)

def bubble(c, x, y, s, k, size=44):
    if k <= 0: return
    surf = text_surface(s, size, fill=OUT, edge=OUT, width=0); w, h = surf[2]; z = .7 + .3 * back(k)
    x = clamp(x, w / 2 + 50, W - w / 2 - 50)
    c.save(); c.translate(x, y); c.scale(z, z); poly(c, [(-22, h / 2 + 10), (22, h / 2 + 10), (0, h / 2 + 66)], WHITE, 6)
    rrect(c, -w / 2 - 32, -h / 2 - 26, w + 64, h + 52, 34, WHITE, 6); poly(c, [(-18, h / 2 + 20), (18, h / 2 + 20), (0, h / 2 + 52)], WHITE)
    text(c, s, 0, 0, size, fill=OUT, edge=OUT, width=0); c.restore()

# ---------- শট ----------
SHOTS = []
def shot(d, draw, cap=(), say=(), bed=("room", .006), cues=(), zoom=(1.0, 1.07, 960, 640)):
    SHOTS.append(dict(d=d, draw=draw, cap=cap, say=say, bed=bed, cues=list(cues), zoom=zoom))
def steps(a, b): return [(a + i * .48, "foot1" if i % 2 else "foot2", .35) for i in range(int((b - a) / .48))]

# ১. হুক
def s1(c, t):
    street(c, t, shut=True, loaves=0)
    actor(c, t, "nora", [(0, 330), (1.0, 330), (3.6, 500)], [(0, "sad"), (5.4, "cry")], 1, "sad")
shot(9, s1, cap=[(0, 4.4, "ONE SENTENCE FROM ME CLOSED THIS SHOP.", WHITE), (4.6, 9, "THEN I LEARNED WHAT HE DID FOR MY SON.", GOLD)],
     bed=("wind", .03), cues=steps(1.0, 3.6) + [(4.6, "gasp", .5)], zoom=(1.0, 1.14, 840, 600))
# ২. তিন সপ্তাহ আগে
def s2(c, t):
    street(c, t, price="BREAD: 2 COINS")
    actor(c, t, "sam", 1225, [(0, "stand"), (3.0, "give"), (6, "stand")], -1, "happy")
    actor(c, t, "eli", [(0, 120), (3.0, 1085), (5.4, 1085), (8.5, 330)], [(0, "stand"), (3.2, "give"), (5.0, "hold")], 1, "happy")
    actor(c, t, "nora", 190, "stand", 1, "happy")
    if 3.6 < t < 5.4: bread(c, 1140, 700, 1.5)
shot(10, s2, cap=[(0, 3.2, "THREE WEEKS EARLIER", BLUE), (3.6, 10, "EVERY MORNING, SAM GAVE MY SON WARM BREAD.", WHITE)],
     say=[(3.8, 6.4, (1225, 440), "Eat. Grow tall.")], cues=steps(0, 3) + [(3.5, "paper1", .4)] + steps(5.4, 8.5))
def s3(c, t):
    home(c, t)
    actor(c, t, "nora", 640, [(0, "hold"), (4.5, "sad"), (9, "think")], 1, [(0, "flat"), (4.5, "sad")]); table(c, 920)
    if t < 8: paper(c, 990, 420, 640, 300, [("SCHOOL FEES", 62, OUT), ("480 COINS", 76, (180, 50, 60)), ("DUE FRIDAY", 56, OUT)], -.03)
    else: jar(c, 900, 696, 6); paper(c, 1120, 440, 420, 180, [("I HAVE: 130", 54, OUT), ("I NEED: 480", 54, (180, 50, 60))])
    actor(c, t, "eli", 1500, "stand", -1, "happy")
shot(15, s3, cap=[(0, 4.3, "THEN THE LETTER CAME.", WHITE), (4.5, 8, "NO FEES, NO SCHOOL.", RED), (8.3, 15, "I WAS 350 COINS SHORT.", GOLD)],
     say=[(11, 14.6, (1500, 500), "Mom? Is it bad?")], cues=[(.2, "paper1", .6), (8.2, "coins", .5), (9.4, "coin", .5)])
def s4(c, t):
    home(c, t, night=True)
    actor(c, t, "nora", 700, [(0, "sit"), (3, "cry")], 1, "sad"); table(c, 930)
    jar(c, 930, 696, 6)
    actor(c, t, "eli", [(0, 1850), (4, 1850), (6.5, 1500)], "stand", -1, "sad")
shot(10, s4, cap=[(0, 5, "THAT NIGHT I CRIED. I THOUGHT HE WAS ASLEEP.", WHITE), (5.3, 10, "HE WAS NOT.", GOLD)], cues=[(3.2, "breath", .5), (5.0, "breath", .5)] + steps(4, 6.5))
# ৩. সন্দেহ
def s5(c, t):
    street(c, t, night=True)
    actor(c, t, "nora", [(0, -100), (3.5, 300)], [(0, "stand"), (8.5, "shock")], 1, [(0, "flat"), (8.5, "open")])
    Sp = actor(c, t, "sam", 1380, [(0, "stand"), (5.0, "hold"), (10.5, "stand")], 1, "flat")
    actor(c, t, "man", [(0, 2050), (3, 2050), (5.5, 1640), (10, 1640), (13, 2100)], [(0, "stand"), (5.7, "give"), (8, "hold")], -1)
    if 6.0 < t < 11: envelope(c, lerp(1560, 1470, seg(t, 6.5, 7.6)), 690, 1.2)
shot(14, s5, cap=[(0, 4.6, "TWO NIGHTS LATER, I SAW SAM AT HIS BACK DOOR.", WHITE), (4.9, 9, "A STRANGER. A THICK ENVELOPE.", GOLD), (9.3, 14, "IN THE DARK. WHY IN THE DARK?", RED)],
     say=[(7.0, 9.8, (1500, 330), "Not a word to anyone.")], bed=("wind", .025), cues=steps(0, 3.5) + [(7.2, "paper2", .6), (8.6, "gasp", .5)] + steps(10, 13), zoom=(1.0, 1.16, 1300, 620))
def s6(c, t):
    street(c, t, price="BREAD: 3 COINS")
    actor(c, t, "sam", 1225, "stand", -1, "flat")
    actor(c, t, "nora", [(0, 100), (2.5, 420)], [(0, "stand"), (3.0, "shock"), (6, "cross")], 1, [(0, "flat"), (3, "open"), (6, "sad")])
shot(9, s6, cap=[(0, 4.3, "THE NEXT MORNING, HIS PRICE WENT UP.", WHITE), (4.6, 9, "SECRET MONEY. HIGHER PRICES. I WAS SURE.", RED)], cues=steps(0, 2.5) + [(3.0, "bag", .5)])
def s7(c, t):
    street(c, t, price="BREAD: 3 COINS")
    actor(c, t, "nora", 420, [(0, "stand"), (1.5, "talk"), (5.5, "stand")], 1, [(0, "flat"), (1.5, "open"), (5.5, "flat")])
    actor(c, t, "ana", [(0, 1000), (6.5, 690), (8, 690), (11, 1800)], [(0, "stand"), (3.5, "shock")], -1, [(0, "happy"), (3.5, "open")]) if t < 6.5 else actor(c, t, "ana", [(6.5, 690), (8, 690), (11, 1800)], "stand", 1)
shot(11, s7, cap=[(6.6, 11, "IT WAS ONE SENTENCE. IT FELT SMALL.", WHITE)],
     say=[(1.5, 6, (480, 390), "I think Sam is cheating us.")], cues=[(3.6, "gasp", .4)] + steps(8, 11), zoom=(1.08, 1.22, 620, 640))
# ৪. গুজব
def pair(a, b, line, mouth):
    def f(c, t):
        street(c, t, price="BREAD: 3 COINS", loaves=9)
        actor(c, t, a, 380, [(0, "stand"), (.6, "talk")], 1, [(0, "flat"), (.6, "open")])
        actor(c, t, b, 700, [(0, "stand"), (2.6, "shock")], -1, [(0, "flat"), (2.6, "open")])
    return f
for a, b, who, line, size in (("ana", "leo", "MONDAY", "He cheats on the weight.", 46), ("leo", "kim", "TUESDAY", "He sells OLD bread!", 58), ("kim", "ana", "WEDNESDAY", "SAM IS A THIEF!", 76)):
    def f(c, t, base=pair(a, b, line, 0), line=line, size=size, a=a):
        base(c, t); bubble(c, 540, 320, line, seg(t, .8, 1.2), size)
    shot(5.5, f, cap=[(0, 5.5, who, GOLD)], cues=[(.8, "paper1", .3), (2.7, "gasp", .5)], zoom=(1.12, 1.2, 640, 600))
def s9(c, t):
    street(c, t, loaves=10, price="BREAD: 3 COINS")
    actor(c, t, "sam", 1225, [(0, "stand"), (6, "sad"), (10, "give"), (12, "sad")], -1, [(0, "happy"), (6, "sad")])
    actor(c, t, "leo", [(0, -100), (5, 480), (6, 480), (11, 2100)], [(0, "stand")], 1)
    actor(c, t, "kim", [(0, -320), (3, -320), (8, 420), (9, 420), (14, 2150)], "stand", 1)
    actor(c, t, "ana", [(0, -500), (7, -500), (14, 900)], "stand", 1)
shot(14, s9, cap=[(0, 5, "BY FRIDAY, NOBODY STOPPED AT HIS DOOR.", WHITE), (5.4, 9.6, "HE BAKED ANYWAY.", WHITE), (10, 14, "THE BREAD WENT HARD ON THE SHELF.", GOLD)],
     say=[(10.2, 13, (1225, 320), "Fresh today... please?")], cues=steps(0, 5) + steps(8, 12))
def s10(c, t):
    street(c, t, shut=t > 6.5, loaves=4 if t < 6.5 else 0, sale=t > 8.5)
    if t < 6.5: actor(c, t, "sam", [(0, 1225), (2, 1225), (6, 1600)], [(0, "sad")], -1, "sad")
    else: actor(c, t, "sam", [(6.5, 1600), (8.5, 1600), (12, 2100)], "sad", 1, "sad")
    actor(c, t, "nora", 260, [(0, "cross"), (7, "stand")], 1, "flat")
shot(12, s10, cap=[(0, 6.2, "TWELVE DAYS AFTER MY SENTENCE...", WHITE), (6.6, 12, "...SAM NAILED HIS OWN DOOR SHUT.", RED)],
     bed=("wind", .035), cues=[(6.5, "cane", .8), (7.0, "cane", .8), (7.5, "cane", .8)] + steps(8.5, 12), zoom=(1.0, 1.12, 1000, 560))
shot(5, lambda c, t: (street(c, t, shut=True, loaves=0, sale=True), actor(c, t, "nora", 420, "cross", 1, "happy")),
     cap=[(0, 5, "AND I FELT PROUD. I HAD WARNED PEOPLE.", GOLD)], bed=("wind", .03))
# ৫. মোড়
def s12(c, t):
    office(c, t)
    actor(c, t, "clerk", 1220, [(0, "stand"), (5.5, "give"), (12, "stand")], -1, "flat")
    rrect(c, 940, 680, 560, GY - 680, 12, (150, 108, 84), 7)
    actor(c, t, "nora", [(0, -80), (3, 700)], [(0, "stand"), (3.3, "sad"), (9, "shock")], 1, [(0, "sad"), (9, "open")])
shot(16, s12, cap=[(0, 3.6, "FRIDAY. THE FEES WERE DUE.", WHITE), (12.4, 16, "PAID. TWO DAYS AGO.", GREEN)],
     say=[(3.8, 6.8, (700, 390), "I can't pay. I'm taking him out."), (7.2, 9.6, (1200, 380), "Take him out? Why?"), (9.9, 12.4, (1200, 380), "His fees are paid. All 480.")],
     cues=steps(0, 3) + [(6.9, "paper1", .6), (10.0, "gasp", .6)], zoom=(1.02, 1.14, 940, 600))
def s13(c, t):
    office(c, t)
    paper(c, 960, 570, 920, 560, [("RECEIPT", 72, OUT), ("Student: Eli", 52, OUT), ("Paid: 480 coins", 52, (60, 120, 70)),
                                  ("Paid by: ...", 52, OUT) if t < 4 else ("Paid by: SAM, the baker", 60, (180, 50, 60))] + ([("\"Don't tell her. She is proud.\"", 46, (60, 70, 130))] if t > 8 else []), -.015)
    if t > 4: bread(c, 1330, 360, 1.6)
shot(13, s13, cap=[(0, 3.8, "WHO WOULD PAY FOR MY SON?", WHITE), (4.2, 13, "THE MAN I CALLED A THIEF.", RED)], cues=[(.3, "paper2", .7), (4.0, "gasp", .7), (8.0, "paper1", .5)], zoom=(1.0, 1.08, 960, 560))
def s14(c, t):
    street(c, t, night=True, price="BREAD: 3 COINS")
    actor(c, t, "eli", [(0, 330), (2.5, 960)], [(0, "stand"), (3, "talk"), (6.5, "sad")], 1, "sad")
    actor(c, t, "sam", 1220, [(0, "stand"), (6.5, "kneel")], -1, "flat")
shot(13, s14, cap=[(0, 2.8, "HOW DID HE KNOW?", GOLD), (9.6, 13, "MY SON HAD TOLD HIM.", WHITE)],
     say=[(3, 6.2, (960, 470), "My mom cries at night."), (6.8, 9.4, (1220, 500), "How much does she need?")], cues=steps(0, 2.5) + [(6.6, "bag", .4)], zoom=(1.08, 1.18, 1060, 660))
def s15(c, t):
    street(c, t, price="BREAD: 3 COINS")
    actor(c, t, "sam", 1225, [(0, "stand"), (1.5, "give"), (4, "stand")], -1, "happy")
    table(c, 850, 220)
    jar(c, 850, 700, int(lerp(2, 16, seg(t, 2, 9))), "SCHOOL")
    q = (t * 1.3) % 1
    if t < 9: circle(c, lerp(1120, 850, q), 600 - 180 * math.sin(math.pi * q) , 16, GOLD, 4)
shot(11, s15, cap=[(0, 4.2, "AND THE HIGHER PRICE?", GOLD), (4.6, 11, "THE EXTRA COIN WENT INTO A JAR. FOR SCHOOL FEES.", WHITE)], cues=[(2 + i * 1.3, "coin", .5) for i in range(5)])
def s16(c, t):
    street(c, t, night=True)
    bicycle(c, lerp(1500, 2150, seg(t, 6, 10)), GY)
    actor(c, t, "sam", 1180, [(0, "stand"), (4.5, "hold"), (9, "sad")], 1, "sad")
    actor(c, t, "man", [(0, 1720), (6, 1720), (10, 2370)], [(0, "give"), (4.5, "stand")], -1)
    if 2 < t < 9: envelope(c, lerp(1600, 1280, seg(t, 3, 4.5)), 690, 1.2)
shot(13, s16, cap=[(0, 4.4, "AND THE ENVELOPE IN THE DARK?", GOLD), (4.8, 8.8, "THE JAR WAS NOT ENOUGH.", WHITE), (9.1, 13, "SO HE SOLD HIS DELIVERY BICYCLE.", RED)],
     bed=("wind", .025), cues=[(3.2, "paper2", .6), (6, "cane", .5)] + steps(6.5, 10), zoom=(1.02, 1.12, 1400, 660))
def s17(c, t):
    street(c, t, shut=True, loaves=0, sale=True)
    actor(c, t, "nora", [(0, 100), (4, 620)], [(0, "stand"), (4.2, "kneel"), (7, "cry")], 1, "sad")
shot(12, s17, cap=[(0, 5.6, "HE SOLD HIS BICYCLE FOR MY CHILD.", WHITE), (6, 12, "I SOLD HIS NAME FOR NOTHING.", RED)], bed=("rain", .04), cues=steps(0, 4) + [(7.2, "breath", .6), (9, "breath", .6)], zoom=(1.0, 1.2, 700, 660))
# ৬. ভুল শোধরানো
def s18(c, t):
    street(c, t, shut=True, loaves=0, sale=True)
    actor(c, t, "nora", 420, [(0, "talk"), (5, "stand"), (8, "up")], 1, [(0, "open"), (5, "sad"), (8, "open")])
    for i, (who, x) in enumerate((("ana", 1000), ("leo", 1280), ("kim", 1560))):
        actor(c, t, who, [(0, x), (6.0 + i * .4, x), (8.5 + i * .4, x + 700)] if who != "ana" else x, "cross", -1, "flat")
shot(13, s18, cap=[(0, 2.6, "SO I WENT TO THE SQUARE.", WHITE), (9, 13, "A RUMOR RUNS. THE TRUTH HAS TO BE CARRIED.", GOLD)],
     say=[(2.8, 5.8, (460, 390), "I was wrong about Sam."), (5.9, 8.4, (1280, 360), "You said it yourself.")], cues=[(8.2, "foot1", .4)] + steps(6.4, 10))
def s19(c, t):
    street(c, t, shut=True, loaves=0, sale=True)
    for i, x in enumerate((330, 1530)):
        actor(c, t, "nora", [(0, 330), (30, 330)], [(0, "up"), (2, "talk"), (4, "up"), (6, "talk")], 1, "open") if i == 0 else None
    actor(c, t, "ana", 1000, [(0, "cross"), (5, "think"), (8.5, "sad")], -1, [(0, "flat"), (8.5, "sad")])
    paper(c, 560, 430, 380, 190, [("RECEIPT", 46, OUT), ("Paid by SAM", 44, (180, 50, 60))], -.06)
shot(12, s19, cap=[(0, 4.6, "DAY ONE, NOBODY LISTENED.", WHITE), (5, 12, "I CAME BACK FOR NINE DAYS, HOLDING THAT RECEIPT.", GOLD)], cues=[(.3, "paper1", .5), (8.6, "gasp", .4)])
def s20(c, t):
    opened = t > 9
    street(c, t, shut=not opened, loaves=10 if opened else 0, price="BREAD: 3 COINS" if opened else None)
    if t < 9:
        for i, (a, b, at) in enumerate((((590, 440), (1090, 690), 3), ((590, 690), (1090, 440), 5.5))):
            if t > at: pass
    actor(c, t, "nora", 420, [(0, "hold"), (9.2, "give"), (12, "stand")], 1, "happy")
    actor(c, t, "ana", [(0, -100), (4, 650)], [(0, "stand"), (4.2, "give")], 1, "happy")
    actor(c, t, "sam", [(0, 2100), (2, 2100), (7, 1225)], [(0, "stand"), (7.3, "shock"), (10, "cry")], -1, [(0, "sad"), (7.3, "open"), (10, "sad")])
    if t < 9: jar(c, 540, 800, int(lerp(1, 16, seg(t, 1, 8))), "FOR SAM")
shot(16, s20, cap=[(0, 4.6, "ON THE TENTH DAY, ANA BROUGHT A JAR.", WHITE), (5, 9, "THEN A FEW OTHERS DID.", WHITE), (9.4, 16, "THE DOOR OPENED AGAIN.", GREEN)],
     say=[(12, 15.6, (1225, 320), "You did this?")], cues=steps(0, 4) + [(t0, "coin", .5) for t0 in (1.5, 3, 4.6, 6, 7.4)] + steps(2, 7) + [(9.1, "cane", .7)])
def s21(c, t):
    street(c, t, loaves=7, price="BREAD: 3 COINS")
    actor(c, t, "sam", 1225, [(0, "stand"), (2, "give"), (6, "stand")], -1, "happy")
    actor(c, t, "eli", [(0, 250), (2.5, 1085)], [(0, "stand"), (2.7, "give")], 1, "happy")
    actor(c, t, "nora", 420, "stand", 1, [(0, "happy"), (5, "sad")])
    actor(c, t, "leo", [(0, 800), (4, 800), (12, -200)], "cross", -1)
shot(13, s21, cap=[(0, 4.6, "BUT NOT EVERYONE CAME BACK.", WHITE), (5, 9, "SOME STILL CROSS THE STREET.", RED), (9.4, 13, "THAT PART, I CANNOT TAKE BACK.", GOLD)], cues=steps(0, 2.5) + steps(4, 9), zoom=(1.0, 1.1, 820, 650))
def s22(c, t):
    street(c, t, night=True, loaves=3, price="BREAD: 3 COINS")
    actor(c, t, "nora", 380, "stand", 1, "flat"); actor(c, t, "sam", 1225, "stand", -1, "happy")
shot(9, s22, cap=[(0, 9, "WHOSE NAME HAVE YOU SPOKEN TOO SOON?", GOLD)], zoom=(1.12, 1.0, 960, 600))

START = [0]
for s in SHOTS: START.append(START[-1] + s["d"])
LENGTH = START[-1]

def frame(t):
    i = max(k for k in range(len(SHOTS)) if START[k] <= t); s = SHOTS[i]; u = t - START[i]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    z0, z1, cx, cy = s["zoom"]; z = lerp(z0, z1, ease(u / s["d"])); cy = min(cy, 340)  # ওপরের লেখা যেন সাইনবোর্ড না ঢাকে
    c.save(); c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy); s["draw"](c, u)
    for a, b, (x, y), line in s["say"]:
        if a <= u < b: bubble(c, x, y, line, seg(u, a, a + .3))
    c.restore()
    for a, b, line, col in s["cap"]:
        if a <= u < b:
            size = 68 if len(line) < 36 else 58
            w = text_surface(line, size, fill=col)[2][0]
            rrect(c, W / 2 - w / 2 - 34, 34, w + 68, 112, 30, (20, 16, 32), a=.55 * seg(u, a, a + .25)); text(c, line, W / 2, 90, size, seg(u, a, a + .3), fill=col)
    fade = 1 - min(seg(u, 0, .25), 1 - seg(u, s["d"] - .25, s["d"])) if i else seg(u, s["d"] - .25, s["d"])
    if fade > 0: c.set_source_rgba(.05, .04, .1, fade); c.paint()
    surf.flush(); return surf

def image(t): return Image.frombuffer("RGBA", (W, H), bytes(frame(t).get_data()), "raw", "BGRA", 0, 1).convert("RGB")

def soundtrack(path):
    beds, cues = [], []
    for i, s in enumerate(SHOTS):
        beds.append((START[i], START[i + 1], *s["bed"])); cues += [(START[i] + at, n, p) for at, n, p in s["cues"]]
    nature.mix(path, LENGTH, beds, cues)

def thumb():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    c.translate(W / 2, H); c.scale(1.3, 1.3); c.translate(-800, -H + 30)
    street(c, 0, shut=True, loaves=0); actor(c, 2, "nora", 500, "shock", 1, "open")
    c.identity_matrix(); text(c, "I WAS WRONG", 1180, 150, 170, fill=GOLD, width=18); surf.flush()
    Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((1280, 720)).save(os.path.join(FOLDER, "thumb.jpg"), quality=90)

# ---------- ভাগে ভাগে রেন্ডার ----------
PARTS = 6
def bounds():
    """শটের সীমা ধরে প্রায় সমান PARTS ভাগের ফ্রেম-সীমা"""
    cut = [0] + [min(START, key=lambda x: abs(x - LENGTH * i / PARTS)) for i in range(1, PARTS)] + [LENGTH]
    return [round(x * FPS) for x in cut]

def encode(path, a, b):
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", path + ".tmp.mp4"], stdin=subprocess.PIPE)
    for k in range(a, b): ff.stdin.write(bytes(frame(k / FPS).get_data()))
    ff.stdin.close(); assert ff.wait() == 0; os.replace(path + ".tmp.mp4", path)

def join():
    soundtrack("out/a.wav")
    open("out/list.txt", "w").write("".join(f"file '{os.path.join(FOLDER, 'parts', f'part{i}.mp4')}'\n" for i in range(1, PARTS + 1)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "out/list.txt", "-i", "out/a.wav", "-c:v", "copy",
        "-af", "volume=10dB,alimiter=limit=0.85:level=false", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/video.mp4"], check=True)

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True); os.makedirs(FOLDER, exist_ok=True)
    if "--sheet" in sys.argv:
        thumb()
        times = [START[i] + s["d"] * f for i, s in enumerate(SHOTS) for f in (.4, .82)]
        for n in range(0, len(times), 12):
            sh = Image.new("RGB", (3 * 640, 4 * 360))
            for i, t in enumerate(times[n:n + 12]): sh.paste(image(t).resize((640, 360)), (i % 3 * 640, i // 3 * 360))
            sh.save(f"out/sheet{n // 12}.jpg", quality=85)
        print(len(SHOTS), "shots", LENGTH, "sec")
    elif "--part" in sys.argv:
        n = int(sys.argv[sys.argv.index("--part") + 1]); B = bounds()
        os.makedirs(os.path.join(FOLDER, "parts"), exist_ok=True)
        encode(os.path.join(FOLDER, "parts", f"part{n}.mp4"), B[n - 1], B[n])
    else:  # যে পার্ট নেই শুধু সেটা বানিয়ে, সব জোড়া
        B = bounds(); os.makedirs(os.path.join(FOLDER, "parts"), exist_ok=True)
        for n in range(1, PARTS + 1):
            path = os.path.join(FOLDER, "parts", f"part{n}.mp4")
            if not os.path.exists(path): encode(path, B[n - 1], B[n])
        join()

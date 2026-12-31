# ভিডিও ৭: The Extra $50 (সততা)। চালানো: python3 youtube/story7.py [--sheet|--thumb]
import math, os, random, subprocess, sys
import cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nature
from story6 import W, H, FPS, rgb, lerp, clamp, seg, key, col, line, disc, glow, box, text, joint, limb
T, G = 31.0, 1350

def person(c, x, t, who, face=1, mood="calm", walk=0, hands=None, lean=.03, hip=None):
    old = who == "seller"; s = 1.75 if old else 1.4
    body, dark = ("5fbf8a", "3f8f66") if old else ("ffd23f", "d9a514")
    skin = "f2c49b"; hip = hip or 92
    c.save(); c.translate(x, G); c.scale(face * s, s)
    p = t * 12
    feet = ((26 * walk * math.sin(p) + 18 * (1 - walk), max(0, 16 * math.cos(p)) * walk), (-26 * walk * math.sin(p) - 18 * (1 - walk), max(0, -16 * math.cos(p)) * walk))
    hands = hands or ((36, 80), (-32, 80))
    hp = (0, -hip); sh = (math.sin(lean) * 82, -hip - math.cos(lean) * 82); hd = (sh[0] + math.sin(lean) * 48, sh[1] - math.cos(lean) * 48)
    for i, cl in ((1, dark), (0, body)):
        k, e = joint(hp, (feet[i][0], -feet[i][1]), 50, 50, -1); limb(c, hp, k, e, 21, "3b4570")
        k, e = joint(sh, (hands[i][0], -hands[i][1]), 45, 45, 1); limb(c, sh, k, e, 17, cl); disc(c, *e, 11, skin)
        if i == 1: line(c, [hp, sh], 48, "05070f"); line(c, [hp, sh], 39, body)
    if old: line(c, [(sh[0] * .6, sh[1] + 34), (hp[0], hp[1])], 30, "f4efe2")
    disc(c, *hd, 47, "05070f"); disc(c, *hd, 42, skin)
    ex, ey = hd[0] + 9, hd[1] - 3
    for dx in (0, 21):
        disc(c, ex + dx, ey, 8 if mood == "shock" else 5.5, "10142a")
        if mood == "sad": line(c, [(ex + dx - 9, ey - 11 + (dx > 0) * -6), (ex + dx + 9, ey - 17 + (dx > 0) * 6)], 4, "10142a")
    my = hd[1] + 17
    c.set_line_width(4); col(c, "10142a")
    if mood == "happy": c.arc(ex + 10, my - 7, 13, .4, 2.7); c.stroke()
    elif mood == "sad": c.arc(ex + 10, my + 11, 11, 3.7, 5.7); c.stroke()
    elif mood == "shock": disc(c, ex + 10, my + 3, 9, "10142a")
    else: line(c, [(ex + 2, my), (ex + 18, my)], 4, "10142a")
    if old:
        for bx, by, r in ((-4, 33, 13), (12, 38, 15), (29, 32, 12)): disc(c, hd[0] + bx, hd[1] + by, r, "eef0f5")
        c.arc(hd[0], hd[1] - 16, 40, math.pi, 2 * math.pi); col(c, "8b5a3c"); c.fill(); line(c, [(hd[0] - 44, hd[1] - 17), (hd[0] + 50, hd[1] - 17)], 10, "6d432b")
    else:
        for i in range(6):
            a = 3.4 + i * .48; line(c, [(hd[0] + 34 * math.cos(a), hd[1] + 34 * math.sin(a)), (hd[0] + 58 * math.cos(a + .15), hd[1] + 58 * math.sin(a + .15))], 13, "5a3420")
    c.restore()

def note(c, x, y, s=1.0, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    box(c, -52, -28, 104, 56, "7fe0a0", 8); text(c, "$50", 0, 13, 36, "ffffff", 7); c.restore()

def apple(c, x, y, r=19):
    disc(c, x, y, r + 3, "05070f"); disc(c, x, y, r, "e8364f"); line(c, [(x, y - r), (x + 6, y - r - 10)], 4, "4a7a2a")

def kite(c, x, y, a=0.0, s=1.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    c.move_to(0, -80); c.line_to(55, 0); c.line_to(0, 90); c.line_to(-55, 0); c.close_path(); col(c, "ff6b4a"); c.fill_preserve(); col(c, "05070f"); c.set_line_width(5); c.stroke()
    line(c, [(0, -80), (0, 90)], 4, "ffe08a"); line(c, [(-55, 0), (55, 0)], 4, "ffe08a"); c.restore()

def robot(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    box(c, -36, -62, 72, 52, "6fc3ff", 10); box(c, -44, -6, 88, 74, "4f8fe0", 12); disc(c, -16, -38, 9, "fff36b"); disc(c, 16, -38, 9, "fff36b")
    line(c, [(0, -62), (0, -84)], 6, "cdd8ff"); disc(c, 0, -88, 9, "e8364f"); box(c, -32, 68, 22, 26, "3b4570"); box(c, 10, 68, 22, 26, "3b4570"); c.restore()

def camera(t):
    return key(t, [(0, 470, 1120, 1.3), (2.2, 470, 1120, 1.36), (3.0, 560, 1100, 1.0), (6.2, 1180, 1100, 1.05), (8.6, 1190, 1070, 1.12),
                   (9.4, 400, 1120, 1.22), (13.0, 400, 1120, 1.3), (14.0, 820, 1060, .82), (17.4, 1170, 1100, 1.2), (19.0, 1150, 1100, 1.2),
                   (21.6, 520, 1100, 1.15), (25.0, 470, 1110, 1.25), (27.0, 580, 940, .92), (31, 560, 900, .88)])

def kid(t):
    k = dict(x=600, face=-1, mood="calm"); note_in = t >= 1.3
    if t < 1.3: k.update(hands=((72, 118), (-32, 80)))
    elif t < 2.6: k.update(mood="shock", hands=((50, 130), (-32, 80)))
    elif t < 6.4: k.update(x=lerp(600, 1170, seg(t, 3.0, 6.4)), face=1, walk=1 if 3.0 < t < 6.4 else 0, mood="calm", hands=((50, 110), (-32, 80)))
    elif t < 14.4: k.update(x=1170, face=1, mood="happy", hands=((66, 120), (50, 100)) if t < 9 else ((45, 105), (-32, 80)))
    elif t < 17.6: k.update(x=1170, face=-1, mood="shock" if t < 15.6 else "sad", hands=((40, 100), (-32, 80)))
    elif t < 21.4: k.update(x=lerp(1170, 560, seg(t, 17.8, 21.4)), face=-1, walk=1, mood="calm", lean=.22, hands=((60, 120), (-48, 110)))
    elif t < 24.0: k.update(x=560, mood="calm", hands=((82, 122), (-32, 80)))
    elif t < 27.0: k.update(x=560, mood="happy", hands=((74, 130), (60, 115)))
    else: k.update(x=lerp(560, 860, seg(t, 27.0, 29.5)), face=1, walk=1 if 27.0 < t < 29.5 else 0, mood="happy", hands=((44, 165), (-32, 80)))
    return k, note_in and t < 22.6

def seller(t):
    k = dict(x=330, face=1, mood="happy")
    if t < 1.3: k.update(hands=((78, 112), (-32, 80)))
    elif t < 9.0: k.update(hands=((36, 80), (-32, 80)))
    elif t < 11.6: k.update(mood="calm", lean=.2, hands=((62, 88 + 10 * math.sin(t * 8)), (48, 84)))
    elif t < 14.4: k.update(mood="sad", lean=.15, hands=((24, 160), (-32, 80)))
    elif t < 21.4: k.update(mood="sad", lean=.35, hip=82, hands=((74, 62 + 12 * math.sin(t * 5)), (54, 58)))
    elif t < 24.0: k.update(mood="shock" if t < 23 else "happy", hands=((76, 108), (-32, 80)))
    elif t < 27.0: k.update(hands=((76, 120), (60, 105)))
    else: k.update(hands=((30, 150 + 12 * math.sin(t * 7)), (-32, 80)))
    return k

def shop(c, t):
    box(c, 1240, 800, 380, 550, "4a3f6b", 14)
    for i in range(6): box(c, 1225 + i * 68, 770, 68, 80, "e8667a" if i % 2 else "f4efe2", 12)
    text(c, "TOY SHOP", 1430, 735, 62, "ffd166")
    box(c, 1275, 900, 260, 330, "ffdf8a", 16); glow(c, 1405, 1060, 190, "ffffff", .35); robot(c, 1405, 1055, 1.25)
    box(c, 1345, 1180, 120, 66, "ffffff", 10); text(c, "$50", 1405, 1228, 46, "e8364f", 6)

def stall(c, t):
    packed = seg(t, 14.6, 20.0) - seg(t, 23.0, 24.6)
    for x in (20, 390): line(c, [(x, G), (x, 790)], 20, "7a4a22")
    for i in range(6): box(c, -5 + i * 74, 730 + 6 * (i % 2), 74, 90, "2fa39a" if i % 2 else "f4efe2", 14)
    text(c, "FRUIT", 217, 700, 62)
    if t < 24.4:
        kite(c, 85, 930, .15 + .05 * math.sin(t * 2), .8); line(c, [(85, 820), (85, 865)], 3, "f4efe2")
    if packed > .5:
        box(c, 85, 830, 200, 80, "c0392b", 10); text(c, "CLOSED", 185, 885, 42)

def counter(c, t):
    gone = seg(t, 14.6, 20.0) - seg(t, 23.0, 24.6)
    box(c, 30, 1230, 345, 135, "a9713f", 10)
    for i in range(3): line(c, [(40, 1262 + 34 * i), (365, 1262 + 34 * i)], 3, "7a4a22")
    n = int(round(12 * (1 - .75 * clamp(gone))))
    for i in range(n): apple(c, 70 + (i % 6) * 54 + (i // 6) * 24, 1212 - (i // 6) * 30)
    if gone > .1: box(c, -130, 1250, 140, 100, "8b5a3c", 8); apple(c, -90, 1245); apple(c, -40, 1245)

def bubble(c, x, y, w, h, tail):
    for width, color in ((12, "05070f"),):
        c.move_to(x - 30, y + h / 2 - 8); c.line_to(*tail); c.line_to(x + 30, y + h / 2 - 8); c.set_line_width(width); col(c, color); c.stroke_preserve(); col(c, "ffffff"); c.fill()
    box(c, x - w / 2, y - h / 2, w, h, "ffffff", 40)
    c.move_to(x - 27, y + h / 2 - 4); c.line_to(*tail); c.line_to(x + 27, y + h / 2 - 4); col(c, "ffffff"); c.fill()

rng = random.Random(7)
RAIN = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.7, 1.3)) for _ in range(220)]
def frame(c, t):
    storm = seg(t, 13.6, 15.0) - seg(t, 22.0, 24.0); gold = seg(t, 23.0, 26.0)
    g = cairo.LinearGradient(0, 0, 0, H)
    for stop, a, b, d in ((0, "5aa9e6", "3a4663", "4b3b7a"), (.65, "ffe3c2", "7b879e", "ff9d5c")):
        g.add_color_stop_rgb(stop, *[lerp(lerp(u, v, storm), w, gold) for u, v, w in zip(rgb(a), rgb(b), rgb(d))])
    c.set_source(g); c.paint()
    cx, cy, z = camera(t)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    for i in range(-4, 16):
        h = 260 + 70 * ((i * 5) % 4); x = i * 150
        box(c, x, G - h - 40, 132, h + 40, "6c6f9c" if i % 2 else "7d7fae", 6)
        for r in range(3):
            for q in range(2): box(c, x + 22 + q * 58, G - h + r * 70, 30, 38, "ffd27a" if (i + r + q) % 3 == 0 else "4d5079", 4)
    box(c, -900, G, 3300, 900, "54506b", 4); box(c, -900, G, 3300, 34, "a9a3b8", 4)
    for i in range(-8, 24): line(c, [(i * 120, G + 36), (i * 120 - 70, G + 420)], 4, "46425c")
    stall(c, t); shop(c, t)
    k, has = kid(t); s = seller(t)
    sx = s.pop("x"); kx = k.pop("x")
    person(c, sx, t, "seller", **s); counter(c, t); person(c, kx, t, "kid", **k)
    f = k.get("face", 1)
    if t < 1.3: note(c, lerp(470, 510, seg(t, 0, 1.3)), 1140, 1.35)
    elif has:
        if t < 2.8: note(c, kx + f * 90, 1120, 1.4, -.1)
        elif t >= 21.4: note(c, lerp(kx - 115, 468, seg(t, 21.6, 22.5)), 1150, 1.25)
        else: note(c, kx + f * 72, 1195, .9, .1)
    if 1.3 <= t < 24.0: apple(c, kx - f * 46, 1238, 24)
    if 1.3 <= t < 2.9: text(c, "TOO MUCH!", 620, 870, 74, "ffd166", 12)
    if 6.8 <= t < 9.0:
        bubble(c, 1050, 740, 250, 250, (kx - 10, 965)); robot(c, 1050, 735, .95)
    if 9.6 <= t < 14.4:
        bubble(c, 420, 660, 440, 250, (sx + 20, 890))
        text(c, "RENT TODAY", 420, 615, 48, "2b3352", 3)
        text(c, "$%d" % int(50 * seg(t, 11.0, 11.01)) if False else "NEED  $50", 420, 690, 52, "2b3352", 3)
        if t > 11.6: text(c, "I HAVE  $5", 420, 755, 52, "e8364f", 4)
    if 15.2 <= t < 17.6:
        bubble(c, 1010, 760, 250, 200, (kx - 20, 965)); robot(c, 955, 750, .7); text(c, "?", 1075, 790, 100, "2b3352", 3)
    if t >= 24.4:
        u = seg(t, 24.4, 25.8)
        if t < 27.0: kite(c, lerp(85, 470, u), lerp(930, 1100, u), .15 - .3 * u, lerp(.8, 1.1, u))
        else:
            v = seg(t, 27.0, 29.5); px, py = lerp(470, 1010, v) + 20 * math.sin(t * 3), lerp(1100, 480, v)
            line(c, [(kx + 62, G - 231), ((kx + 62 + px) / 2 + 60, (G - 231 + py) / 2 + 40), (px, py + 98)], 4, "f4efe2"); kite(c, px, py, .25 + .1 * math.sin(t * 4), 1.15)
            for i in range(1, 5): disc(c, px - 26 * i + 12 * math.sin(t * 6 + i), py + 90 + 42 * i, 12, "ffd166")
    c.restore()
    if storm > 0:
        for x, y, q in RAIN:
            yy = (y + t * 1500 * q) % H; xx = (x - t * 220) % W; line(c, [(xx, yy), (xx - 7, yy + 40 * q)], 2.5, "e6efff", .45 * storm)
    if t < 2.9: text(c, "You got $50 by mistake.", W / 2, 170, 70, "ffffff", 12); text(c, "Now what?", W / 2, 265, 80, "ffd166", 12)
    if t >= 28.2: text(c, "Would you go back?", W / 2, 300, 88, "ffd166", 14)

def render(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); frame(cairo.Context(s), t); s.flush(); return s

def soundtrack(path):
    beds = [(0, 13.8, "wind", .012), (13.6, 23.0, "rain", .09), (23.0, 31, "wind", .03)]
    cues = [(1.1, "paper1", .7), (1.6, "gasp", .5), (9.8, "coins", .6), (11.2, "coin", .6), (15.0, "drops", .5), (19.9, "bag", .5),
            (22.3, "paper2", .7), (22.7, "breath", .4), (24.6, "paper1", .5), (28.4, "laugh", .35)]
    cues += [(3.1 + .4 * i, "foot1", .35) for i in range(8)] + [(17.9 + .27 * i, "foot2", .55) for i in range(13)] + [(27.1 + .4 * i, "step", .3) for i in range(6)]
    nature.mix(path, T, beds, cues)

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if "--sheet" in sys.argv:
        for part in range(2):
            s = cairo.ImageSurface(cairo.FORMAT_RGB24, 270 * 8, 480 * 2); c = cairo.Context(s)
            for i in range(16):
                tm = min(part * 16 + i + .5, T - .1)
                c.save(); c.translate(270 * (i % 8), 480 * (i // 8)); c.scale(.25, .25); c.set_source_surface(render(tm)); c.rectangle(0, 0, W, H); c.fill(); c.restore()
            s.write_to_png(f"out/sheet{part}.png")
        sys.exit()
    if "--thumb" in sys.argv:
        render(1.8).write_to_png("out/thumb.png")
        sys.exit(subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "out/thumb.png", "-q:v", "3", os.path.join(HERE, "videos/007-change/thumb.jpg")]).returncode)
    soundtrack("out/a.wav")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "out/a.wav", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "out/video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)): p.stdin.write(bytes(render(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())

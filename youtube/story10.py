# ভিডিও ১০: She Drew a Line in the Snow — ওপর থেকে দেখা বরফের মাঠ, ভাই-বোন, ক্ষমা। python3 story10.py [--sheet|--thumb]
import math, os, random, subprocess, sys
import cairo
import nature
W, H, FPS, T = 1080, 1920, 30, 32.0
HERE = os.path.dirname(os.path.abspath(__file__))
rnd = random.Random(10)
FLECK = [(rnd.uniform(-200, 1280), rnd.uniform(-200, 2120), rnd.uniform(2, 7)) for _ in range(700)]
clamp = lambda x: max(0, min(1, x))
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(clamp(x))
def at(t, keys):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / (b[0] - a[0])); return tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
    return keys[-1][1:]
def oval(c, x, y, rx, ry, col, line=None, lw=6):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 7); c.restore()
    c.set_source_rgba(*col)
    if line: c.fill_preserve(); c.set_source_rgba(*line); c.set_line_width(lw); c.stroke()
    else: c.fill()
INK = (.16, .2, .3, 1); SNOW = (.99, .99, 1, 1); SHADE = (.45, .55, .75, .28)
RED = (.85, .24, .25, 1); BLUE = (.18, .38, .72, 1); SKIN = (.97, .78, .62, 1)
def capsule(c, x1, y1, x2, y2, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, k in ((w + 12, INK), (w, col)):
        c.set_source_rgba(*k); c.set_line_width(lw); c.move_to(x1, y1); c.line_to(x2, y2); c.stroke()
def kid(c, x, y, coat, mood="ok", walk=0, reach=None, sit=False, girl=False):
    s = math.sin(walk * 11) if walk else 0
    oval(c, x + 35, y + 85, 95, 40, SHADE)
    for side in (-1, 1):  # জুতা
        oval(c, x + side * 34, y + 82 + (s * side * 22 if not sit else 12), 25, 30, (.25, .18, .16, 1), INK)
    oval(c, x, y + 20, 68, 72 if not sit else 60, coat, INK)
    for side in (-1, 1):
        hx, hy = reach if reach and side == 1 else (x + side * 100, y + 45 - s * side * 18)
        capsule(c, x + side * 52, y + 5, hx, hy, 30, coat); oval(c, hx, hy, 19, 19, (.95, .93, .9, 1), INK)
    if girl:
        for side in (-1, 1): oval(c, x + side * 70, y - 45, 24, 34, (.35, .2, .12, 1), INK)
    hy = y - 68 + (18 if mood == "sad" else 0)
    oval(c, x, hy, 66, 62, SKIN, INK)
    oval(c, x, hy - 36, 66, 36, coat, INK); oval(c, x, hy - 74, 19, 19, SNOW, INK)  # টুপি
    c.set_source_rgba(*INK); c.set_line_width(7)
    for side in (-1, 1):
        oval(c, x + side * 23, hy + 8, 7, 9 if mood != "happy" else 4, INK)
        tilt = {"angry": -13, "sad": 11}.get(mood)
        if tilt: c.move_to(x + side * 39, hy - 10 + min(tilt, 0)); c.line_to(x + side * 10, hy - 10 - tilt if tilt > 0 else hy - 4); c.stroke()
    if mood == "happy": c.arc(x, hy + 22, 20, .2, 2.94)
    elif mood in ("sad", "angry"): c.arc(x, hy + 46, 17, 3.6, 5.8)
    else: c.move_to(x - 12, hy + 32); c.line_to(x + 12, hy + 32)
    c.stroke()
def ball(c, x, y, r):
    if r < 1: return
    oval(c, x + r * .45, y + r * .65, r, r * .45, SHADE); oval(c, x, y, r, r * .93, SNOW, INK)
    oval(c, x - r * .3, y - r * .3, r * .3, r * .22, (.86, .91, 1, .7))
def carrot(c, x, y, s=1):
    c.move_to(x, y - 13 * s); c.line_to(x + 75 * s, y + 4 * s); c.line_to(x, y + 15 * s); c.close_path()
    c.set_source_rgba(.95, .5, .1, 1); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(5); c.stroke()
def face(c, x, y, r, nose):
    for side in (-1, 1): oval(c, x + side * r * .32, y - r * .18, r * .09, r * .11, INK)
    for i in range(-2, 3): oval(c, x + i * r * .17, y + r * .45 - abs(i) * r * .07, r * .055, r * .055, INK)
    if nose: carrot(c, x, y + r * .1, r / 80)
def twigs(c, x, y, r):
    for side in (-1, 1):
        capsule(c, x + side * r * .9, y, x + side * r * 1.75, y - r * .55, 10, (.4, .27, .17, 1))
        capsule(c, x + side * r * 1.45, y - r * .35, x + side * r * 1.5, y - r * .75, 7, (.4, .27, .17, 1))
def steps(c, keys, t):
    # পায়ের ছাপ থেকে যায়
    t0, t1 = keys[0][0], min(t, keys[-1][0]); i = 0; q = t0
    while q < t1:
        x, y = at(q, keys); x2, y2 = at(q + .25, keys)
        if abs(x2 - x) + abs(y2 - y) > 8: oval(c, x + (24 if i % 2 else -24), y + 95, 20, 27, (.62, .71, .87, .65))
        q += .24; i += 1
def moving(t, keys):
    a, b = at(t - .08, keys), at(t + .08, keys); return t if math.dist(a, b) > 3 else 0
LINE_Y = 960
GIRL = [(0, 300, 640), (3.2, 300, 640), (4.2, 150, 860), (6.6, 900, 860), (8, 320, 600), (20.4, 320, 600), (23.6, 520, 1150), (24.8, 360, 1240), (32, 360, 1240)]
BOY = [(0, 980, -250), (1.2, 560, 500), (2.6, 760, 1320), (7.2, 760, 1320), (9, 420, 1400), (17.6, 420, 1400), (18.8, 600, 1330), (20.2, 760, 1160), (21, 780, 1230), (24.8, 800, 1240), (32, 800, 1240)]
def world(c, t):
    c.set_source_rgb(.91, .94, .99); c.paint()
    for x, y, r in FLECK: oval(c, x, y, r, r * .6, (.76, .83, .95, .6))
    for x, y in ((40, 220), (1050, 420), (30, 1700), (1040, 1620)):  # মাঠের ধারে পাইন
        oval(c, x + 45, y + 55, 150, 90, SHADE)
        for i, r in enumerate((150, 110, 70)):
            for k in range(14):
                a = k * math.pi / 7; rr = r if k % 2 else r * .62
                (c.move_to if k == 0 else c.line_to)(x + rr * math.cos(a), y - i * 14 + rr * math.sin(a))
            c.close_path(); c.set_source_rgb(.1 + i * .05, .33 + i * .08, .27 + i * .05); c.fill()
    # দাগ
    u = clamp((t - 4.2) / 2.4)
    if u > 0:
        for col, lw, dy in (((.55, .65, .85, 1), 22, 0), ((1, 1, 1, .9), 7, 16)):
            c.set_source_rgba(*col); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
            x = 60
            while x < 60 + 960 * u:
                y = LINE_Y + dy + 9 * math.sin(x / 47); (c.move_to if x == 60 else c.line_to)(x, y); x += 12
            c.stroke()
    steps(c, GIRL, t); steps(c, BOY, t)
def snowmen(c, t):
    if t < 1.2:  # বোনের তুষার-মানব
        ball(c, 560, 640, 105); twigs(c, 560, 510, 75); ball(c, 560, 505, 75); ball(c, 560, 400, 58); face(c, 560, 400, 58, False)
    else:
        u = ease((t - 1.2) / .9)
        for i, (dx, dy, r) in enumerate(((-40, 20, 90), (210, -60, 55), (-220, -130, 40), (150, 120, 38), (60, -200, 30), (-150, 100, 26))):
            if t < 24.8 or i < 2: ball(c, 560 + dx * u, 560 + dy * u, r)
    if 7.4 <= t:  # ভাইয়ের ছোট চেষ্টা
        g = ease((t - 7.4) / 2.4); fall = ease((t - 11) / .5)
        ball(c, 200, 1520, 30 + 45 * g)
        if t > 9.8: ball(c, 200 + 150 * fall, 1432 + 140 * fall, 45); face(c, 200 + 150 * fall, 1432 + 140 * fall, 45, False)
    if t >= 24.8:  # দুজনে বড় তুষার-মানব
        a, b, d = ease((t - 24.8) / .7), ease((t - 25.8) / .7), ease((t - 26.8) / .6)
        x = 575
        ball(c, x, 1300, 150 * a)
        if t > 25.8: ball(c, x, 1130 - 300 * (1 - b), 105)
        if t > 26.8: twigs(c, x, 1130, 105); ball(c, x, 975 - 300 * (1 - d), 78); face(c, x, 975 - 300 * (1 - d), 78, t > 28)
def sled(c, t):
    x, y = at(t, [(0, 1150, -160), (1.2, 590, 520), (2.4, 830, 1260), (17.6, 830, 1260), (18.8, 690, 1310), (20.2, 700, 1060), (32, 700, 1060)])
    if t >= 24.8: x, y = 930, 1520
    oval(c, x + 25, y + 45, 110, 55, SHADE)
    for side in (-1, 1): capsule(c, x + side * 70, y - 75, x + side * 70, y + 85, 14, (.45, .45, .5, 1))
    for i in range(3): capsule(c, x - 65, y - 45 + i * 46, x + 65, y - 45 + i * 46, 30, (.76, .45, .2, 1))
CAPS = [(0, 3.4, "Your brother broke your snowman.\nYou drew a line. Do you cross it?"), (3.4, 7.2, "So she drew a line."), (7.2, 11.2, "He tried to fix it. Alone."), (11.2, 14.6, "It didn't work."),
        (14.6, 17.6, "She had the nose. No snowman."), (17.6, 20.4, "He left his sled at the line."), (20.4, 24.6, "She crossed it first."), (24.6, 29, "Together it stood."), (29, 32, "Who will you forgive today?")]
SIZE = [54]
def render(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    z, cx, cy = at(t, [(0, 1.18, 600, 640), (1.2, 1.3, 560, 560), (2.8, 1.05, 540, 900), (6.6, 1.0, 540, 960), (8.4, 1.4, 340, 1400), (11.6, 1.5, 320, 1430), (13.8, 1.5, 340, 1420),
                      (15, 1.5, 340, 640), (17.2, 1.4, 340, 660), (18.4, 1.15, 620, 1180), (22, 1.2, 560, 1080), (24.8, 1.15, 570, 1190), (28.4, 1.3, 575, 1150), (30.5, .92, 540, 960), (32, .9, 540, 960)])
    if 1.2 < t < 1.6: cx += 18 * math.sin(t * 90)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    world(c, t); snowmen(c, t); sled(c, t)
    gm = "ok" if t < 1.2 else "angry" if t < 14.6 else "sad" if t < 20.4 else "ok" if t < 24.8 else "happy"
    bm = "happy" if t < 1.2 else "sad" if t < 22 else "ok" if t < 27 else "happy"
    gx, gy = at(t, GIRL); bx, by = at(t, BOY)
    reach = None
    if 4.2 < t < 6.6: reach = (gx + 60, LINE_Y)
    if not (t < 1.2): kid(c, bx, by, BLUE, bm, moving(t, BOY), sit=11.6 < t < 17.4)
    kid(c, gx, gy, RED, gm, moving(t, GIRL), reach, sit=13.8 < t < 20.4, girl=True)
    if t < 1.2: kid(c, bx, by, BLUE, bm)
    if 14.6 < t < 20.4 or 26.8 < t <= 27.4: carrot(c, gx + 90, gy + 42)
    if 27.4 < t <= 28:  # গাজর হাত থেকে মুখে
        u = ease((t - 27.4) / .6); carrot(c, gx + 90 + (575 - gx - 90) * u, gy + 42 + (983 - gy - 42) * u - 90 * math.sin(u * math.pi))
    if 4.2 < t < 6.6: capsule(c, gx + 60, LINE_Y, gx + 130, LINE_Y - 90, 12, (.4, .27, .17, 1))
    c.restore()
    for a, b, text in CAPS:
        if a <= t < b:
            c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(54)
            for n, line in enumerate(text.split("\n")):
                c.set_font_size(SIZE[0]); wd = c.text_extents(line).x_advance
                if wd > 940: c.set_font_size(SIZE[0] * 940 / wd); wd = 940
                x, y, h = (W - wd) / 2, 250 + n * 120, SIZE[0] * 1.9
                c.new_sub_path(); c.arc(x, y, h / 2, math.pi / 2, 1.5 * math.pi); c.arc(x + wd, y, h / 2, -math.pi / 2, math.pi / 2); c.close_path()
                c.set_source_rgba(.1, .14, .26, .92); c.fill(); c.set_source_rgb(1, 1, 1); c.move_to(x, y + SIZE[0] * .35); c.show_text(line)
    return s
def soundtrack(path):
    beds = [(0, T, "wind", .012)]
    cues = [(.1, "sled", .6), (1.15, "thud", 1.0), (2.0, "sled", .35), (11.35, "thud", .7), (12.4, "breath", .5), (14.8, "cloth", .5), (19.0, "sled", .45), (20.3, "cloth", .4),
            (24.85, "thud", .5), (26.4, "thud", .55), (27.35, "thud", .35), (28.05, "cloth", .6), (28.6, "laugh", .6)]
    cues += [(4.25 + .42 * i, "sled", .25) for i in range(6)]
    for keys in (GIRL, BOY):
        q, i = .2, 0
        while q < T:
            if moving(q, keys): cues.append((q, "snow1" if i % 2 else "snow2", .6))
            q += .3; i += 1
    nature.mix(path, T, beds, cues)
if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if "--sheet" in sys.argv:
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, 270 * 6, 480 * 3); c = cairo.Context(s)
        for i, tm in enumerate([.6, 1.7, 3, 5.4, 8.6, 10.4, 11.8, 13, 15.6, 18, 19.6, 21.6, 23, 25.3, 26.4, 27.8, 28.8, 31.5]):
            c.save(); c.translate(270 * (i % 6), 480 * (i // 6)); c.scale(.25, .25); c.set_source_surface(render(tm)); c.rectangle(0, 0, W, H); c.fill(); c.restore()
        s.write_to_png("out/sheet10.png"); sys.exit()
    if "--thumb" in sys.argv:
        global_caps = CAPS[:]; SIZE[0] = 118; CAPS.clear(); CAPS.append((0, T, "CROSS IT?")); render(21.7).write_to_png("out/thumb.png")
        sys.exit(subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "out/thumb.png", "-q:v", "3", os.path.join(HERE, "videos/010-snow/thumb.jpg")]).returncode)
    soundtrack("out/a.wav")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "out/a.wav", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "out/video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)): p.stdin.write(bytes(render(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())

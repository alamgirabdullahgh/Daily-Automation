# ভিডিও ৪: বৃদ্ধের ছোট চারা বনাম যুবকের কেনা ছাতা। একটাই খোলা মাঠ, বছর এগোয়; ইঞ্জিন toon.py, শব্দ nature.py।
import math, os, subprocess, sys
import cairo
from PIL import Image
import nature
from toon import *

HERE = os.path.dirname(os.path.abspath(__file__))
LENGTH = 31.0
TX, OX, UX = 355, 205, 830           # চারা, বৃদ্ধ, ছাতা
GREEN, PURPLE, ORANGE = (74, 140, 100), (140, 98, 184), (238, 140, 56)
SKIES["heat"] = ((250, 190, 110), (255, 236, 176), (214, 160, 100), (190, 138, 82), (206, 160, 96))
YEARS = [(7.0, 1), (8.6, 2), (10.2, 3), (11.8, 5), (13.4, 7), (15.0, 9)]

def grow(t):  # গাছের বড় হওয়া ০..১
    g = 0
    for at, y in YEARS: g = lerp(g, y / 9, ease(seg(t, at, at + .6)))
    return g

def tree(c, t):
    g = grow(t); sway = math.sin(t * 1.6) * (4 + 10 * (16 < t < 19.5))
    h = 60 + 560 * g; w = 7 + 62 * g
    poly(c, [(TX - w, GY), (TX - w * .45 + sway, GY - h), (TX + w * .45 + sway, GY - h), (TX + w, GY)], (134, 88, 58), 6)
    if g > .45:
        for s in (-1, 1): stroke(c, [(TX + sway * .6, GY - h * .62), (TX + s * 170 * g + sway, GY - h * .95)], (134, 88, 58), 20 * g)
    R = 24 + 190 * g
    for dx, dy, r in ((-1.05, .15, .72), (1.05, .15, .72), (-.55, -.5, .8), (.55, -.5, .8), (0, -.05, 1.0)):
        circle(c, TX + dx * R + sway, GY - h + dy * R, r * R * .8, mix((112, 184, 96), (62, 132, 80), g), 6)
    for i, (dx, dy) in enumerate(((-150, 40), (-60, 100), (50, 70), (140, 20), (0, -70), (-100, -60), (110, -90))):
        k = back(seg(t, 13.6 + i * .2, 14.0 + i * .2))
        if k > 0 and not (i == 2 and t >= 23.6): circle(c, TX + dx + sway, GY - h + dy, 24 * k, (255, 172, 50), 5)

def umbrella(c, t):
    if t < 4.6: return
    wear = seg(t, 7.0, 16.0); fly = seg(t, 17.0, 18.8)
    x, y = UX + 520 * fly ** 1.5, GY - 500 - 260 * math.sin(math.pi * fly * .7)
    k = back(seg(t, 4.6, 5.3))
    stroke(c, [(UX, GY), (UX, GY - 500 * k)], (110, 100, 116), 16)
    if k <= 0 or fly >= 1: return
    col = mix((232, 74, 92), (170, 140, 128), wear)
    c.save(); c.translate(x, y if fly else GY - 500 * k); c.rotate(fly * 3.4); c.scale(k, k)
    c.new_path(); c.arc(0, 0, 200, math.pi, 2 * math.pi); c.close_path(); rgb(c, col); c.fill_preserve(); rgb(c, OUT); c.set_line_width(7); c.stroke()
    for dx in (-100, 0, 100): stroke(c, [(0, -196), (dx, 0)], mix(col, (90, 30, 50), .35), 6, 0)
    for i, at in enumerate((9.4, 11.6, 13.8, 15.6)):  # ছেঁড়া
        if t > at: circle(c, -120 + i * 76, -60 - 40 * (i % 2), 22, mix((150, 196, 232), (250, 210, 140), seg(t, 14, 16)), 5)
    c.restore()

def can(c, x, y, tilt):
    c.save(); c.translate(x, y); c.rotate(tilt)
    rrect(c, -30, -26, 60, 52, 8, (90, 160, 200), 5); stroke(c, [(28, 0), (74, -26)], (90, 160, 200), 12)
    c.restore()

def old(t):
    kneel = pose(hip=(-10, -100), neck=(22, -210), head=(38, -270), h0=(70, -60), h1=(116, -46), f0=(-60, 0), f1=(34, 0))
    pour = pose(neck=(14, -294), head=(24, -356), h0=(60, -190), h1=(112, -214))
    if t < 3.0: return OX + 40, 1, kneel
    if t < 16.0:
        q = (t % 1.6) / 1.6; return OX - 20, 1, blend(pour, pose(pour, h1=(112, -240)), math.sin(math.pi * q))
    if t < 23.0: return OX - 20, 1, pose()
    give = ease(seg(t, 23.2, 23.8)) - ease(seg(t, 25.0, 25.6))
    return OX - 20, 1, blend(pose(), pose(h1=(128, -260)), give)

def young(t):
    """ফেরত: x, মুখের দিক, ভঙ্গি"""
    sit = pose(hip=(0, -100), neck=(-16, -224), head=(-18, -288), h0=(-60, -120), h1=(50, -130), f0=(80, 0), f1=(120, 0))
    if t < 3.0:
        b = abs(math.sin(t * 13)) * 12
        return 700, -1, pose(neck=(-10, -298 - b), head=(-18, -358 - b), h1=(130, -250), h0=(-20, -200))
    if t < 4.6: k = seg(t, 3.0, 4.6); return lerp(700, UX - 110, k), 1, walk(k * 260)
    if t < 5.8: return UX - 110, 1, pose(h0=(70, -250), h1=(110, -270))
    if t < 7.0: k = ease(seg(t, 5.8, 7.0)); return lerp(UX - 110, UX, k), -1, blend(pose(), sit, k)
    if t < 17.2: return UX, -1, sit
    if t < 19.0: return UX, 1, blend(sit, pose(h0=(60, -330), h1=(130, -390)), ease(seg(t, 17.2, 17.8)))
    if t < 21.0:  # রোদে হাঁপানো
        q = math.sin(t * 14); return UX, -1, pose(neck=(18, -278), head=(34, -326), h0=(0, -160), h1=(80, -320 + 26 * q))
    if t < 23.0: k = seg(t, 21.0, 23.0); return lerp(UX, 540, k), -1, walk(k * 420)
    if t < 26.6:
        take = ease(seg(t, 23.4, 24.0)); return 540, -1, blend(pose(head=(10, -356)), pose(h1=(120, -258)), take)
    if t < 28.0: k = seg(t, 26.6, 28.0); return lerp(540, 760, k), 1, walk(k * 260)
    k = ease(seg(t, 28.0, 28.7)); return 760, 1, blend(pose(), pose(hip=(-10, -100), neck=(22, -210), head=(38, -270), h0=(70, -60), h1=(116, -46), f0=(-60, 0), f1=(34, 0)), k)

def face(c, head, f, mood):
    x, y = head
    for dx in (4, 30): circle(c, x + f * dx, y - 10, 7, OUT)
    mx = x + f * 18
    if mood == "laugh": c.new_path(); c.arc(mx, y + 12, 17, 0, math.pi); c.close_path(); rgb(c, (150, 40, 56)); c.fill()
    else:
        a, b = (.15, .85) if mood == "happy" else (1.2, 1.8)
        c.new_path(); c.arc(mx, y + (6 if mood == "happy" else 32), 17, a * math.pi, b * math.pi); rgb(c, OUT); c.set_line_width(6); c.stroke()

def sprout(c, x, s):
    stroke(c, [(x, GY), (x, GY - 60 * s)], (100, 150, 80), 9)
    for d in (-1, 1): circle(c, x + d * 24 * s, GY - 62 * s, 22 * s, (112, 184, 96), 5)

def scene(c, t):
    hot = ease(seg(t, 15.0, 17.0)) - ease(seg(t, 27.0, 29.0))
    pal = sky_at([(0, "morning"), (7, "morning"), (10.2, "gold"), (13, "morning"), (15, "morning"), (17, "heat"), (27, "heat"), (29, "dawn")], t)
    c.translate(W / 2, GY); c.scale(1.07, 1.07); c.translate(-W / 2, -GY + 8)
    background(c, t, pal, 0)
    if hot > 0:
        for r, a in ((300, .12), (200, .2)): circle(c, 850, 250, r, (255, 150, 60), a=a * hot)
    shadow(c, TX, GY + 6, 70 + 330 * grow(t), .34)
    if t >= 3.0 or t >= .8: tree(c, t) if t >= 1.4 else sprout(c, TX, ease(seg(t, .5, 1.4)))
    umbrella(c, t)
    ox, of, op = old(t); ux, uf, up = young(t)
    O = man(c, ox, GY, op, of, GREEN, 1.0, t, 2.0, shawl=True)
    face(c, O["head"], of, "happy")
    Y = man(c, ux, GY, up, uf, PURPLE, 1.0, t, .5)
    face(c, Y["head"], uf, "laugh" if t < 3 else "sad" if 17 <= t < 23 else "happy")
    if 3.0 <= t < 16.0:
        hx, hy = O["h1"]; can(c, hx, hy, .5)
        for i in range(5):
            q = (t * 2.2 + i / 5) % 1; circle(c, lerp(hx + 74, TX, q), lerp(hy + 8, GY - 10, q * q), 8, (130, 200, 255), a=.95)
    if 19.0 <= t < 22.0:  # ঘাম
        for i in range(4):
            q = (t * 1.5 + i / 4) % 1; hx, hy = Y["head"]; circle(c, hx - 62 + i * 42, hy - 20 + 110 * q, 10, (140, 206, 255), 3, 1 - q)
    if 23.0 <= t:  # ফল হাতবদল
        k = ease(seg(t, 23.6, 24.4)); a, b = O["h1"], Y["h1"]
        if t < 26.6: circle(c, lerp(a[0], b[0], k), lerp(a[1], b[1], k) - 24, 26, (255, 172, 50), 5)
    if t >= 28.7: sprout(c, 860, ease(seg(t, 28.7, 29.6)))

    c.identity_matrix()
    year = [y for at, y in YEARS if t >= at]
    if year and t < 17.0: text(c, f"YEAR {year[-1]}", W / 2, 320, 110, seg(t, 7.0, 7.3), fill=(255, 224, 120))
    if t < 3.0:
        text(c, "HE LAUGHED AT", W / 2, 260, 100, 1); text(c, "THIS TINY TREE", W / 2, 390, 100, 1, fill=(255, 224, 120))
    if .5 <= t < 2.8: text(c, "HA HA!", 720, 800, 76, seg(t, .5, .8), fill=(255, 220, 90))
    if 5.2 <= t < 7.0: text(c, "INSTANT SHADE", 760, 660, 62, seg(t, 5.2, 5.5))
    if 17.0 <= t < 20.0: text(c, "THEN CAME SUMMER", W / 2, 320, 90, seg(t, 17.0, 17.3), fill=(255, 140, 100))
    if 24.2 <= t < 26.8: text(c, '"SIT. IT\'S FOR YOU TOO."', W / 2, 340, 66, seg(t, 24.2, 24.5))
    if t >= 28.9: text(c, "WHAT ARE YOU", W / 2, 300, 100, seg(t, 28.9, 29.2))
    if t >= 29.3: text(c, "PLANTING TODAY?", W / 2, 430, 100, seg(t, 29.3, 29.6), fill=(160, 236, 150))

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); scene(c, t); s.flush(); return s

def image(t): return Image.frombuffer("RGBA", (W, H), bytes(frame(t).get_data()), "raw", "BGRA", 0, 1).convert("RGB")

def soundtrack(path):
    cues = [(.55, "laugh", .6), (1.4, "bag", .35), (3.4, "foot1", .4), (3.8, "foot2", .4), (4.2, "foot1", .4), (5.0, "bag", .7), (6.9, "bag", .4)]
    cues += [(3.2 + i * 1.6, "drops", .25) for i in range(8)]
    cues += [(at, "paper2", .3) for at, _ in YEARS] + [(at, "paper1", .5) for at in (9.4, 11.6, 13.8, 15.6)]
    cues += [(17.0, "bag", .8), (19.2, "breath", .7), (20.3, "breath", .7), (21.3, "foot1", .45), (21.8, "foot2", .45), (22.3, "foot1", .45), (23.0, "foot2", .4),
             (23.6, "bag", .35), (27.0, "foot1", .4), (27.5, "foot2", .4), (28.7, "bag", .4)]
    nature.mix(path, LENGTH, [(0, 16.5, "room", .006), (16.5, 21.0, "wind", .05), (21.0, LENGTH, "room", .006)], cues)

if __name__ == "__main__":
    folder = os.path.join(HERE, "videos", "004-tree"); os.makedirs("out", exist_ok=True)
    if "--sheet" not in sys.argv:
        soundtrack("out/a.wav")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", "out/a.wav", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-af", "volume=10dB,alimiter=limit=0.85:level=false", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/video.mp4"], stdin=subprocess.PIPE)
        for k in range(round(LENGTH * FPS)): ff.stdin.write(bytes(frame(k / FPS).get_data()))
        ff.stdin.close(); assert ff.wait() == 0
        if not os.path.exists(os.path.join(folder, "thumb.jpg")):
            th = image(16.2).crop((0, 620, 1080, 1420)).resize((972, 720)); out = image(16.2).crop((0, 0, 1080, 200)).resize((1280, 720)); out.paste(th, (154, 0))
            sf = text_surface("9 YEARS LATER", 110, fill=(255, 224, 120))
            d = Image.frombuffer("RGBa", sf[2], bytes(sf[1]), "raw", "BGRa", 0, 1).convert("RGBA")
            out.paste(d, ((1280 - d.width) // 2, 30), d); out.save(os.path.join(folder, "thumb.jpg"), quality=90)
    times = [1.5, 4.0, 6.2, 8.0, 10.8, 14.6, 17.8, 20.0, 22.2, 24.6, 27.4, 30.0]
    sheet = Image.new("RGB", (6 * 360, 2 * 640))
    for i, t in enumerate(times): sheet.paste(image(t).resize((360, 640)), (i % 6 * 360, i // 6 * 640))
    sheet.save("out/sheet.jpg", quality=88)

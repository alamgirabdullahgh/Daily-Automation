# ডেটা থেকে ভিডিও: videos/<ফোল্ডার>/spec.json -> out/video.mp4, thumb.jpg। ধাঁচ: money | study | practice
# চালানো: python3 youtube/anim.py <ফোল্ডার> [--sheet]   (বা env FOLDER)
import json, math, os, subprocess, sys
import cairo
from PIL import Image
import nature
from toon import *

HERE = os.path.dirname(os.path.abspath(__file__))
RED, BLUE, GOLD, GOOD, BAD = (228, 82, 60), (66, 138, 216), (255, 214, 90), (150, 236, 150), (255, 140, 120)
AX, BX, FY = 290, 790, 1400
STEPS = [3.0 + i * 2.0 for i in range(6)]  # ছয় ধাপ
TEST, ACT, END, LEN = 15.0, 17.5, 22.5, 27.5

def say(c, s, x, y, size, k=1.0, fill=(255, 255, 255), wide=1000):
    w = text_surface(s, size, fill=fill)[2][0]
    if w > wide: size = int(size * wide / w)
    text(c, s, x, y, size, k, fill=fill)

def coin(c, x, y, r=20): circle(c, x, y, r, (255, 204, 70), 4); circle(c, x, y, r * .55, (255, 226, 130))

def room(c, t, fmt):
    walls = {"money": ((244, 196, 170), (176, 206, 232)), "study": ((214, 196, 232), (188, 222, 190)), "practice": ((150, 176, 196), (196, 176, 150))}[fmt]
    rrect(c, 0, 0, W, H, 0, (46, 36, 58))
    for i, col in enumerate(walls):
        x = i * 540
        rrect(c, x + 14, 520, 512, FY - 520, 12, col, 8)
        rrect(c, x + 14, FY, 512, 130, 8, (160, 112, 80), 8)
        for k in range(1, 8): stroke(c, [(x + 14 + k * 64, FY + 8), (x + k * 70, FY + 124)], (128, 86, 62), 3, 0)
        poly(c, [(x + 230, 610), (x + 310, 610), (x + 450, FY), (x + 90, FY)], (255, 226, 160), a=.16)
        stroke(c, [(x + 270, 524), (x + 270, 580)], OUT, 4, 0)
        poly(c, [(x + 240, 580), (x + 300, 580), (x + 324, 616), (x + 216, 616)], (244, 180, 90), 6)
    for x in (60, 920):
        rrect(c, x, 640, 100, 120, 8, (150, 204, 236), 8); stroke(c, [(x + 50, 646), (x + 50, 754)], (112, 78, 60), 7, 0)

def jar(c, x, y, n):
    rrect(c, x - 70, y - 200, 140, 200, 28, (214, 240, 255), a=.35)
    for i in range(n): coin(c, x - 40 + (i % 3) * 40, y - 24 - (i // 3) * 30)
    rrect(c, x - 70, y - 200, 140, 200, 28, (255, 255, 255), 7, a=.12)
    rrect(c, x - 56, y - 228, 112, 34, 9, (176, 112, 72), 6)

def box(c, x, y, i):
    col = ((214, 168, 108), (150, 112, 190), (236, 90, 140), (90, 170, 160))[i % 4]
    rrect(c, x - 45, y - 72, 90, 72, 8, col, 6); rrect(c, x - 8, y - 72, 16, 72, 0, (240, 220, 120))

def phone(c, x, y): rrect(c, x - 24, y - 70, 48, 78, 10, (40, 44, 62), 6); rrect(c, x - 16, y - 62, 32, 58, 4, (130, 216, 255))

def book(c, x, y, i):
    col = ((228, 82, 60), (66, 138, 216), (112, 176, 110), (240, 190, 80))[i % 4]
    rrect(c, x - 55, y - 32, 110, 30, 5, col, 5); rrect(c, x - 40, y - 26, 80, 8, 2, (250, 248, 240))

def sheet(c, x, y, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a)
    rrect(c, -44, -56, 88, 112, 6, (250, 248, 240), 5)
    for k in range(5): stroke(c, [(-30, -34 + k * 18), (30, -34 + k * 18)], (130, 140, 170), 4, 0)
    c.restore()

def desk(c, x):
    for dx in (-120, 120): stroke(c, [(x + dx, FY - 140), (x + dx, FY)], (130, 88, 62), 18)
    rrect(c, x - 150, FY - 160, 300, 28, 8, (176, 122, 84), 6)

def bike(c, x, y, fixed):
    wheels = [(-95, -60), (95, -60 if fixed else -34)]
    for i, (dx, dy) in enumerate(wheels):
        c.save(); c.translate(x + dx, y + dy)
        if i == 1 and not fixed: c.scale(1, .55)
        c.new_path(); c.arc(0, 0, 58, 0, 2 * math.pi); rgb(c, OUT); c.set_line_width(14); c.stroke(); c.restore()
    a, b = (x - 95, y - 60), (x + 95, y + wheels[1][1])
    stroke(c, [a, (x - 15, y - 55), (x - 45, y - 140), a], RED, 10, 7)
    stroke(c, [(x - 15, y - 55), (x + 62, y - 145), (x - 45, y - 140)], RED, 10, 7)
    stroke(c, [b, (x + 55, y - 172), (x + 88, y - 178)], RED, 10, 7); rrect(c, x - 76, y - 170, 62, 18, 8, OUT)

def hoop(c, x):
    rrect(c, x - 62, 800, 124, 90, 8, (250, 248, 240), 7)
    stroke(c, [(x - 46, 886), (x + 46, 886)], (240, 120, 50), 10, 6)
    for k in range(5): stroke(c, [(x - 44 + k * 22, 894), (x - 28 + k * 14, 946)], (240, 240, 244), 3, 0)

def ball(c, x, y): circle(c, x, y, 30, (240, 140, 50), 6); stroke(c, [(x - 30, y), (x + 30, y)], OUT, 3, 0); stroke(c, [(x, y - 30), (x, y + 30)], OUT, 3, 0)

def flight(c, t, at, x0, x1, hit):
    # হাত থেকে ঝুড়ি; hit না হলে রিং-এ লেগে পড়ে
    k = seg(t, at, at + .8)
    if 0 < k < 1:
        tx = x1 if hit else x1 + 62
        ball(c, lerp(x0, tx, k), lerp(1090, 866, k) - 230 * math.sin(math.pi * k))
    q = seg(t, at + .8, at + 1.3)
    if 0 < q < 1: ball(c, x1 if hit else x1 + 62 + 40 * q, lerp(886, FY - 40, q * q))

def scene(c, t, s):
    f = s["format"]; n = sum(t >= a + .5 for a in STEPS)
    room(c, t, f)
    idle = pose()
    a, b = idle, idle
    think = pose(neck=(12, -294), head=(20, -356), h1=(62, -330), h0=(-20, -200))
    hold = pose(h0=(60, -250), h1=(96, -262), head=(12, -356))
    put = math.sin(math.pi * seg((t - 3.0) % 2.0, 0, 1.1)) if 3.0 <= t < TEST else 0
    if f == "money":
        for i, at in enumerate(STEPS):
            if t >= at:
                k = ease(seg(t, at, at + .5)); box(c, lerp(-60, 90 + (i % 2) * 96, k), FY - (i // 2) * 74, i)
        if 3 <= t < TEST: a = blend(idle, hold, put); b = blend(idle, pose(neck=(20, -292), head=(34, -354), h1=(126, -268)), put)
    if f == "study":
        desk(c, BX)
        for i in range(n): book(c, BX - 75, FY - 160 - i * 30, i)
        if 3 <= t < TEST:
            a = pose(neck=(14, -292), head=(30, -342), h0=(64, -238 + 8 * math.sin(t * 9)), h1=(92, -250))
            b = pose(neck=(18, -288), head=(34, -340), h0=(70, -210), h1=(112, -214 - 16 * put))
    if f == "practice":
        desk(c, 130); hoop(c, 430); hoop(c, 940)
        for i in range(n): sheet(c, 120 + (i % 2) * 18, FY - 182 - i * 16, (-1) ** i * .14)
        if 3 <= t < TEST:
            a = blend(think, pose(neck=(14, -292), head=(26, -348), h1=(116, -228)), put)
            u = (t - 3.0) % 2.0
            b = blend(pose(h0=(40, -250), h1=(70, -262)), pose(h0=(60, -400), h1=(96, -420)), ease(seg(u, 0, .35)) - ease(seg(u, 1.3, 1.8)))
    if TEST <= t < ACT:
        a = b = pose(neck=(6, -298), head=(14, -364))
    good = t >= ACT + 2.5
    if t >= ACT:
        a = pose(neck=(18, -286), head=(36, -332), h0=(0, -176), h1=(32, -174))
        b = blend(pose(), pose(h0=(-84, -396), h1=(92, -404), head=(4, -368)), ease(seg(t, ACT + 2.5, ACT + 3.0)))
        if f == "practice":
            for who in (0, 1):
                up = ease(seg(t, ACT + who * 1.2, ACT + who * 1.2 + .3)) - ease(seg(t, ACT + who * 1.2 + .9, ACT + who * 1.2 + 1.2))
                p = blend(a if who == 0 else pose(), pose(h0=(60, -400), h1=(96, -420)), up)
                if who == 0: a = p
                else: b = blend(p, b, ease(seg(t, ACT + 2.6, ACT + 3.0)))
    xa, xb = AX, BX
    for x in (xa, xb): shadow(c, x, FY, 90)
    A = man(c, xa, FY, a, 1, RED, 1.0, t, 0)
    B = man(c, xb, FY, b, -1 if f != "practice" or t >= ACT + 2.6 else 1, BLUE, 1.0, t, 1.4)

    if f == "money":
        jar(c, BX - 200, FY, max(3, round(n * 3 * (1 - seg(t, ACT + .6, ACT + 2.9) * s["bill"] / (6 * s["amount"]))))  if n else 0)
        if 3 <= t < TEST:
            u = (t - 3.0) % 2.0
            if .15 < u < .55:
                k = seg(u, .15, .55); coin(c, lerp(B["h1"][0], BX - 200, k), lerp(B["h1"][1], FY - 235, k) - 50 * math.sin(math.pi * k))
        if t >= TEST:
            bike(c, 540, 1530, t >= ACT + 3.0)
            for i in range(12):
                at = ACT + .6 + i * .14
                k = seg(t, at, at + .6)
                if 0 < k < 1: coin(c, lerp(BX - 200, 540, k), lerp(FY - 150, 1400, k) - 150 * math.sin(math.pi * k))
    if f == "study":
        if 3 <= t < TEST:
            phone(c, A["h1"][0], A["h1"][1])
            x, y = B["h0"][0], B["h0"][1]
            poly(c, [(x - 62, y - 20), (x - 8, y - 4), (x + 46, y - 20), (x + 46, y + 14), (x - 8, y + 30), (x - 62, y + 14)], (250, 248, 240), 5)
        if t >= TEST:
            k = ease(seg(t, TEST, TEST + .7))
            for x, mark, col, at in ((AX + 120, s["score_a"], (210, 60, 50), ACT + .3), (BX - 175, s["score_b"], (40, 140, 70), ACT + 2.5)):
                sheet(c, x, lerp(400, 1000, k))
                if t >= at: say(c, mark, x, 1000, 70, seg(t, at, at + .3), fill=col, wide=90)
    if f == "practice":
        if 3 <= t < TEST:
            u = (t - 3.0) % 2.0; i = int((t - 3.0) // 2.0)
            if u < .35: ball(c, B["h1"][0], B["h1"][1] - 20)
            flight(c, t, STEPS[i] + .35, BX + 80, 940, i >= 4)
        if t >= ACT:
            flight(c, t, ACT + .3, AX + 80, 430, False); flight(c, t, ACT + 1.5, BX + 80, 940, True)
            if t < ACT + .3: ball(c, A["h1"][0], A["h1"][1] - 20)

    for name, x, col in ((s["name_a"], AX, RED), (s["name_b"], BX, BLUE)):
        rrect(c, x - 110, FY + 150, 220, 60, 18, col, 6); say(c, name, x, FY + 180, 42, wide=200)
    if 3 <= t < TEST:
        say(c, f"{s['unit']} {min(6, int((t - 3) // 2) + 1)}", 540, 330, 100, seg((t - 3) % 2, 0, .25) + .5, fill=GOLD)
        for label, x, col in ((s["label_a"], AX, BAD), (s["label_b"], BX, GOOD)):
            say(c, label, x, 440, 54, fill=col, wide=480)
        if f == "money":
            say(c, f"${n * s['amount']}", BX, 850, 62, fill=GOOD); say(c, "$0", AX, 850, 62, fill=BAD)
    if t < 3:
        for i, line in enumerate(s["hook"][:3]):
            say(c, line, 540, 220 + i * 105, 82, seg(t, i * .2, i * .2 + .25) + (.5 if i == 0 else 0), fill=GOLD if i else (255, 255, 255))
    if TEST <= t < END:
        say(c, s["test"], 540, 260, 92, seg(t, TEST, TEST + .3), fill=BAD)
        if f == "money": say(c, f"REPAIR: ${s['bill']}", 540, 380, 70, seg(t, TEST + .5, TEST + .8))
    if ACT + 1.0 <= t < END: say(c, s["fail"], AX, 760, 68, seg(t, ACT + 1.0, ACT + 1.3), fill=BAD, wide=470)
    if good and t < END: say(c, s["win"], BX, 760, 68, seg(t, ACT + 2.5, ACT + 2.8), fill=GOOD, wide=470)
    if t >= END:
        for i, line in enumerate(s["lesson"][:2]): say(c, line, 540, 230 + i * 115, 90, seg(t, END + i * .5, END + i * .5 + .3), fill=GOLD if i else (255, 255, 255))
        say(c, s["question"], 540, 470, 68, seg(t, END + 2.0, END + 2.3), fill=GOOD)

def frame(t, s):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); scene(cairo.Context(sf), t, s); sf.flush(); return sf

def image(t, s): return Image.frombuffer("RGBA", (W, H), bytes(frame(t, s).get_data()), "raw", "BGRA", 0, 1).convert("RGB")

def sound(path, s):
    f = s["format"]; cues = []
    for i, at in enumerate(STEPS):
        if f == "money": cues += [(at + .45, "bag", .4), (at + .55, "coin", .6)]
        if f == "study": cues += [(at + .5, "paper1" if i % 2 else "paper2", .5)]
        if f == "practice": cues += [(at + .45, "paper1", .35), (at + 1.15, "cane", .25 if i >= 4 else .55)]
    cues += [(TEST, "gasp", .5), (ACT + 2.5, "laugh", .5)]
    if f == "money": cues += [(ACT + .7 + i * .28, "coin", .4) for i in range(6)] + [(ACT + 3.0, "cane", .5), (ACT + 1.0, "wallet", .7)]
    if f == "study": cues += [(TEST + .1, "paper1", .6), (ACT + .3, "paper2", .6)]
    if f == "practice": cues += [(ACT + 1.1, "cane", .6), (ACT + 2.3, "bag", .4)]
    nature.mix(path, LEN, [(0, LEN, "room", .008)], cues)

def thumbnail(s, path):
    th = image(ACT + 3.4, s).crop((0, 700, 1080, 1520)).resize((949, 720))
    bg = Image.new("RGB", (1280, 720), (46, 36, 58)); bg.paste(th, (165, 0))
    sf = text_surface(s["thumb"], 130, fill=GOLD)
    d = Image.frombuffer("RGBa", sf[2], bytes(sf[1]), "raw", "BGRa", 0, 1).convert("RGBA")
    if d.width > 1200: d = d.resize((1200, int(d.height * 1200 / d.width)))
    bg.paste(d, ((1280 - d.width) // 2, 20), d); bg.save(path, quality=90)

def render(folder, sheet_only=False):
    s = json.load(open(os.path.join(folder, "spec.json"), encoding="utf-8")); os.makedirs("out", exist_ok=True)
    if not sheet_only:
        sound("out/a.wav", s)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "out/a.wav",
            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-af", "volume=10dB,alimiter=limit=0.85:level=false", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/video.mp4"], stdin=subprocess.PIPE)
        for k in range(round(LEN * FPS)): ff.stdin.write(bytes(frame(k / FPS, s).get_data()))
        ff.stdin.close(); assert ff.wait() == 0
        thumbnail(s, os.path.join(folder, "thumb.jpg"))
    out = Image.new("RGB", (5 * 360, 2 * 640))
    for i, t in enumerate((1.5, 5.4, 9.0, 13.4, 16.3, 18.0, 19.4, 21.0, 24.0, 26.5)): out.paste(image(t, s).resize((360, 640)), (i % 5 * 360, i // 5 * 640))
    out.save("out/sheet.jpg", quality=88)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    render(os.path.join(HERE, "videos", args[0] if args else os.environ["FOLDER"]), "--sheet" in sys.argv)

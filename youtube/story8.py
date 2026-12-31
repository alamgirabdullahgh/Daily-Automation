# ভিডিও ৮: Dad's Bike (কৃতজ্ঞতা)। চালানো: python3 youtube/story8.py [--sheet|--thumb]
import math, os, random, subprocess, sys
import cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nature
from story6 import W, H, FPS, rgb, lerp, clamp, seg, key, col, line, disc, glow, box, text, joint, limb
T, G = 30.0, 1350

def person(c, x, t, who, face=1, mood="calm", walk=0, hands=None, lean=.03, hip=None, shirt=None):
    old = who == "seller"; s = 1.75 if old else 1.4
    body, dark = ("5fbf8a", "3f8f66") if old else ("ffd23f", "d9a514")
    if shirt: body, dark = shirt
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

def bike(c, x, new=False, face=1, t=0, move=0, s=1.0):
    frame_c = "e8364f" if new else "8a6a4a"
    c.save(); c.translate(x, G); c.scale(face * s, s)
    for wx in (-105, 105):
        disc(c, wx, -70, 74, "10142a"); disc(c, wx, -70, 58, "d8dcea" if new else "9a948a"); disc(c, wx, -70, 10, "10142a")
        for i in range(4):
            a = i * math.pi / 4 + t * 7 * move
            line(c, [(wx - 56 * math.cos(a), -70 - 56 * math.sin(a)), (wx + 56 * math.cos(a), -70 + 56 * math.sin(a))], 4, "10142a")
    tube = [(-105, -70), (-35, -165), (65, -165), (0, -70), (-105, -70), (0, -70), (-35, -165)]
    line(c, tube, 17, "10142a"); line(c, tube, 10, frame_c)
    line(c, [(105, -70), (58, -205), (90, -215)], 16, "10142a"); line(c, [(105, -70), (58, -205), (90, -215)], 9, frame_c)
    line(c, [(-62, -180), (-12, -180)], 18, "10142a")
    if new: glow(c, 20, -200, 60, "ffffff", .5); line(c, [(72, -250), (72, -230)], 5, "ffffff"); line(c, [(62, -240), (82, -240)], 5, "ffffff")
    else: line(c, [(-130, -150), (-80, -150)], 8, "6d432b")
    c.restore()

def rider(c, x, t, who, new, face=1, mood="calm", move=0):
    big = who == "seller"; bs = 1.15 if big else .95
    dy = 28 if big else 40
    bike(c, x, new, face, t, move, bs)
    c.save(); c.translate(0, -dy)
    person(c, x - face * 38, t, who, face, mood, hands=((66, 135), (58, 128)), lean=.28, hip=88)
    c.restore()

def bill(c, x, y):
    box(c, -44 + x, y - 26, 88, 52, "7fe0a0", 8); text(c, "$", x, y + 14, 42, "ffffff", 6)

def bubble(c, x, y, w, h, tail):
    c.move_to(x - 40, y + h / 2 - 10); c.line_to(*tail); c.line_to(x + 40, y + h / 2 - 10); col(c, "05070f"); c.set_line_width(12); c.stroke()
    box(c, x - w / 2, y - h / 2, w, h, "ffffff", 40)
    c.move_to(x - 36, y + h / 2 - 8); c.line_to(tail[0], tail[1] - 8); c.line_to(x + 36, y + h / 2 - 8); col(c, "ffffff"); c.fill()

def sack(c, x, y):
    disc(c, x, y, 66, "05070f"); disc(c, x, y, 59, "b08a55"); line(c, [(x - 16, y - 68), (x, y - 52), (x + 16, y - 68)], 12, "6d432b")

def sky(c, a, b):
    g = cairo.LinearGradient(0, 0, 0, G)
    c.save(); c.identity_matrix()
    g.add_color_stop_rgb(0, *rgb(a)); g.add_color_stop_rgb(1, *rgb(b)); c.set_source(g); c.paint(); c.restore()

def ground(c, a="54506b"):
    box(c, -40, G, 1160, 620, a, 4); box(c, -40, G, 1160, 30, "a9a3b8", 4)

def building(c, x, w, h, color, sign):
    box(c, x, G - h, w, h, color, 14)
    for r in range(2):
        for q in range(3): box(c, x + 40 + q * (w - 130) / 2, G - h + 110 + r * 130, 50, 70, "ffdf8a", 6)
    text(c, sign, x + w / 2, G - h + 65, 56, "ffd166")

rng = random.Random(8)
RAIN = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.7, 1.3)) for _ in range(200)]

CAP = []
def caption(c, a, b=""): CAP[:] = [(a, b)]

def draw_caption(c):
    a, b = CAP[0]
    text(c, a, W / 2, 230, 66, "ffffff", 14)
    if b: text(c, b, W / 2, 325, 72, "ffd166", 14)

def frame(c, t):
    c.save(); c.translate(W / 2, G + 90); c.scale(1.12, 1.12); c.translate(-W / 2, -G)
    world(c, t); c.restore(); draw_caption(c)

def world(c, t):
    if t < 8.5:  # স্কুলের গেট
        sky(c, "5aa9e6", "ffe3c2"); building(c, 570, 450, 620, "8a5a8f", "SCHOOL"); ground(c)
        laughing = 1.6 < t < 4.8
        for i, (x, sh) in enumerate(((760, ("6fc3ff", "4f8fe0")), (900, ("c98bff", "9a5fd0")))):
            bike(c, x, True, -1, s=.7)
            person(c, x + 40, t, "kid", -1, "happy" if t < 5 else "calm", hands=((80, 135), (-30, 80)) if laughing else None, shirt=sh, lean=-.08 if laughing else .03)
        x = lerp(-180, 270, seg(t, 0, 2.2))
        rider(c, x, t, "seller", False, 1, "happy" if t < 2.2 else "sad", 1 if t < 2.2 else 0)
        person(c, 560, t, "kid", -1 if t < 4.6 else -1, "happy" if t < 1.6 else "sad", hands=((60, 190), (50, 175)) if 2.6 < t < 4.6 else ((70, 130), (-30, 80)) if t > 5 else None)
        if laughing: text(c, "HA HA!", 800, 920 + 10 * math.sin(t * 16), 70, "ffd166", 12)
        if t >= 5:
            bubble(c, 660, 690, 620, 250, (575, 1000)); text(c, "I WANT A", 660, 670, 72, "2b3352", 3); text(c, "NEW BIKE!", 660, 765, 82, "e8364f", 4)
        if t < 5: caption(c, "THEY LAUGHED AT", "HIS DAD'S OLD BIKE")
        else: caption(c, "HIS SON WAS", "ASHAMED")
    elif t < 13.5:  # পুরোনো সাইকেলের দোকান
        sky(c, "ff9d5c", "ffe3c2"); building(c, 540, 480, 640, "4a3f6b", "WE BUY BIKES"); ground(c)
        sold = seg(t, 10.8, 12.2)
        bike(c, lerp(400, 800, sold), False, 1, t, 1 if 0 < sold < 1 else 0, 1.15)
        person(c, 180, t, "seller", 1, "sad" if t > 11.5 else "calm", hands=((75, 120), (-30, 80)))
        c.save(); c.translate(900, G); c.scale(1.2, 1.2); c.translate(-900, -G); person(c, 900, t, "kid", -1, "calm", shirt=("d9d9d9", "a8a8a8"), hands=((70, 115), (-30, 80))); c.restore()
        if t > 9.6: bill(c, lerp(840, 310, seg(t, 9.6, 10.8)), 1140)
        caption(c, "THAT NIGHT, DAD", "SOLD HIS OLD BIKE")
    elif t < 18.0:  # বাড়ি: নতুন সাইকেল
        sky(c, "8fd0ff", "fff0d0"); box(c, 40, G - 560, 420, 560, "c9785a", 14); box(c, 180, G - 330, 160, 330, "6d432b", 10); text(c, "HOME", 250, G - 450, 60, "ffffff", 8); ground(c, "6a8f5a")
        u = seg(t, 13.5, 15.2)
        bike(c, lerp(520, 700, u), True, 1, t, 1 if u < 1 else 0)
        person(c, lerp(330, 470, u), t, "seller", 1, "happy", hands=((78, 115), (-30, 80)), walk=1 if u < 1 else 0)
        jump = abs(math.sin(t * 7)) * 45 if t > 15 else 0
        c.save(); c.translate(0, -jump); person(c, 880, t, "kid", -1, "shock" if t < 15 else "happy", hands=((60, 215), (-55, 215)) if t > 15 else None); c.restore()
        caption(c, "AND BOUGHT HIS SON", "A NEW ONE")
    elif t < 23.5:  # বৃষ্টিতে বাবা হাঁটছেন
        sky(c, "2c3550", "7b879e"); building(c, -60, 330, 520, "5c5f88", ""); building(c, 800, 340, 460, "6c6f9c", ""); ground(c, "3f3c55")
        x = lerp(80, 430, seg(t, 18, 23.5))
        person(c, x, t, "seller", 1, "sad", walk=1 if t < 22 else 0, lean=.4, hands=((-20, 175), (-50, 165)))
        sack(c, x - 25, 1035)
        k = lerp(1200, 790, seg(t, 19.0, 21.0))
        rider(c, k, t, "kid", True, -1, "happy" if t < 21.2 else "shock", 1 if t < 21 else 0)
        for px, py, q in RAIN:
            yy = (py + t * 1500 * q) % H; xx = (px - t * 220) % W; line(c, [(xx, yy), (xx - 7, yy + 40 * q)], 3, "e6efff", .5)
        if t < 21.2: caption(c, "NOW DAD", "HAS TO WALK")
        else: caption(c, "THEN HIS SON", "SAW HIM")
    else:  # একসাথে ফেরা
        sky(c, "4b3b7a", "ff9d5c"); glow(c, 850, 900, 320, "ffe08a", .7); ground(c)
        u = seg(t, 24.6, 29.5); move = 1 if 24.6 < t < 29.5 else 0
        x = lerp(400, 560, u)
        bike(c, x, True, 1, t, move, 1.1)
        person(c, x - 190, t, "seller", 1, "sad" if t < 24.6 else "happy", walk=move, hands=((85, 130), (-30, 80)))
        sack(c, lerp(x - 190, x - 45, seg(t, 23.5, 24.6)), lerp(1050, 1105, seg(t, 23.5, 24.6)))
        person(c, x + 185, t, "kid", 1, "happy", walk=move, hands=((-55, 160), (-65, 150)))
        if t < 26.5: caption(c, "THIS TIME, HE", "WALKED WITH DAD")
        else: caption(c, "WHO WALKED SO", "YOU COULD RIDE?")

def render(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); frame(cairo.Context(s), t); s.flush(); return s

def soundtrack(path):
    beds = [(0, 18, "wind", .02), (18, 23.5, "rain", .12), (23.5, 30, "wind", .04)]
    cues = [(1.8, "laugh", .6), (5.2, "gasp", .5), (9.7, "paper1", .7), (10.6, "coins", .7), (15.1, "laugh", .4), (18.3, "drops", .5),
            (21.3, "gasp", .5), (23.8, "bag", .7), (27.0, "breath", .5)]
    cues += [(18.2 + .6 * i, "foot2", .6) for i in range(7)] + [(24.7 + .45 * i, "step", .5) for i in range(11)]
    nature.mix(path, T, beds, cues)

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if "--sheet" in sys.argv:
        times = [.6, 2.0, 4.0, 6.5, 9.8, 12, 14.3, 16.5, 19.5, 22.5, 24.2, 28]
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, 360 * 6, 640 * 2); c = cairo.Context(s)
        for i, tm in enumerate(times):
            c.save(); c.translate(360 * (i % 6), 640 * (i // 6)); c.scale(1 / 3, 1 / 3); c.set_source_surface(render(tm)); c.rectangle(0, 0, W, H); c.fill(); c.restore()
        s.write_to_png("out/sheet8.png"); sys.exit()
    if "--thumb" in sys.argv:
        render(2.6).write_to_png("out/thumb.png")
        sys.exit(subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "out/thumb.png", "-q:v", "3", os.path.join(HERE, "videos/008-bike/thumb.jpg")]).returncode)
    soundtrack("out/a.wav")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "out/a.wav", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "out/video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)): p.stdin.write(bytes(render(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())

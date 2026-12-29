# ভিডিও ২: পানির খোঁজে দুই লোক (ধৈর্যের গল্প)। ইঞ্জিন stick.py থেকে।
import json, math, os, subprocess
from PIL import Image, ImageDraw
from stick import W, H, FPS, GY, DAD as BLUE, KID as ORANGE, man, gradient, glow, caption, sound

SCENES = [(4.0, "Two men looked for water.", None), (5.0, "One dug ten holes.", None), (5.0, "The other dug only one.", None),
          (5.0, "Day 30. Still dry.", None), (4.0, "He almost quit too.", None), (5.5, "He dug one more day.", None),
          (4.0, "Follow for one small lesson a day.", None)]
META = {"snippet": {"title": "He dug 10 holes. His friend dug 1. 💧 #shorts", "categoryId": "1",
        "description": "Stay with one thing long enough.\nFollow for one small lesson a day.\n\n#shorts #motivation #patience #stickman",
        "tags": ["motivation", "patience", "never give up", "stickman story", "shorts"]},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}

def desert(top, bottom, sun_y=None, night=False):
    im = gradient(top, bottom)
    if sun_y:
        glow(im, 800, sun_y, 330, (255, 214, 140), .7); ImageDraw.Draw(im).ellipse([720, sun_y - 80, 880, sun_y + 80], fill=(255, 228, 150))
    d = ImageDraw.Draw(im)
    if night:
        for i in range(110): x, y = (i * 263) % W, (i * 149) % 900; d.ellipse([x, y, x + 5, y + 5], fill=(225, 228, 245))
        d.ellipse([160, 640, 280, 760], fill=(240, 240, 215))
    for base, amp, k in ((1100, 70, .75), (1220, 50, .9)):
        c = (34, 32, 62) if night else tuple(int(v * k) for v in (226, 168, 106))
        d.polygon([(0, H)] + [(x, base + amp * math.sin(x / 170 + base)) for x in range(0, W + 40, 40)] + [(W, H)], fill=c)
    d.rectangle([0, GY, W, H], fill=(48, 38, 52) if night else (178, 120, 76))
    for x in (90, 960):
        c = (30, 62, 58) if night else (72, 122, 80)
        d.line([(x, GY), (x, GY - 200)], fill=c, width=36); d.line([(x, GY - 100), (x + 55, GY - 110), (x + 55, GY - 170)], fill=c, width=24, joint="curve")
    return im

def hole(d, x, w=130, depth=40):
    d.ellipse([x - w / 2, GY + 30 - depth / 2, x + w / 2, GY + 30 + depth / 2], fill=(62, 38, 30))
    d.pieslice([x + w / 2 - 20, GY - 20, x + w / 2 + 80, GY + 50], 180, 360, fill=(206, 146, 92))

def digger(d, x, color, t, face=1, dig=True):
    k = (math.sin(t * 7) + 1) / 2 if dig else 0
    hand = (x + face * (95 - 15 * k), 1150 + 100 * (1 - k)) if dig else (x + face * 90, 1140)
    man(d, x, color, bend=.25 + .3 * (1 - k) if dig else 0, face=face, arm=hand, t=t)
    tip = (hand[0] + face * (55 if dig else 0), min(GY + 25, hand[1] + 170))
    d.line([hand, tip], fill=(120, 80, 55), width=14)
    d.polygon([(tip[0] - 30, tip[1] - 10), (tip[0] + 30, tip[1] - 10), (tip[0], tip[1] + 45)], fill=(190, 196, 210))
    if dig and k > .6:
        for i in range(7): d.ellipse([tip[0] - face * (i * 24), tip[1] - 60 - (i % 3) * 34, tip[0] - face * (i * 24) + 14, tip[1] - 46 - (i % 3) * 34], fill=(120, 76, 50))

BG = {"dawn": desert((96, 130, 190), (250, 190, 140), 900), "noon": desert((86, 160, 220), (196, 222, 238), 660),
      "dusk": desert((74, 56, 116), (242, 132, 90), 1020), "night": desert((8, 10, 30), (40, 44, 84), night=True)}

def scene(n, p, t):
    im = BG[("dawn", "noon", "noon", "dusk", "night", "dawn", "dawn")[n]].copy(); d = ImageDraw.Draw(im)
    if n == 0:  # পাশাপাশি দুই বন্ধু
        digger(d, 330, BLUE, t, 1, False); digger(d, 750, ORANGE, t + 1, -1, False)
    elif n == 1:
        i = min(3, int(p * 4)); xs = (250, 440, 630, 820)
        for x in xs[:i]: hole(d, x)
        hole(d, xs[i] + 40, 100, 30); digger(d, xs[i] - 70, ORANGE, t)
    elif n == 2:
        hole(d, 600, 150 + 130 * p, 40 + 50 * p); digger(d, 420, BLUE, t)
    elif n == 3:  # বন্ধু চলে যায়
        hole(d, 420, 280, 90); digger(d, 240, BLUE, t * .5)
        go = 420 * p; man(d, 620 + go, ORANGE, walk=go, sad=True, bend=.3, t=t)
    elif n == 4:
        hole(d, 640, 280, 90); man(d, 420, BLUE, bend=.8, sad=True, t=t)
        d.line([(510, GY), (600, GY - 30)], fill=(120, 80, 55), width=14)
    elif n == 5:
        hole(d, 600, 290, 95)
        if p < .5: digger(d, 420, BLUE, t)
        else:
            r = min(1, (p - .5) * 5); top = GY - 520 * r
            d.line([(600, GY + 30), (600, top)], fill=(90, 180, 245), width=56)
            for i in range(90):
                a = (i * .37 + t * 1.8) % 1; side = 1 if i % 2 else -1
                x = 600 + side * a * (60 + i % 7 * 34); y = top + 420 * a * a - 70 * a
                if r >= 1: d.ellipse([x - 11, y - 14, x + 11, y + 14], fill=(130, 205, 255))
            man(d, 320, BLUE, arm=(420, 900), t=t)
    else:
        d.ellipse([520, GY - 30, 960, GY + 90], fill=(80, 160, 230))
        man(d, 320, BLUE, t=t); man(d, 190, ORANGE, t=t + 1)
    return im

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True); total = sum(s[0] for s in SCENES)
    sound("out/a.wav", total, SCENES, rain=(), walks={3: 420})
    json.dump(META, open("out/meta.json", "w"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", "out/a.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "out/video.mp4"], stdin=subprocess.PIPE)
    t = 0
    for n, (dur, text, _) in enumerate(SCENES):
        for k in range(int(dur * FPS)):
            p = k / (dur * FPS); im = scene(n, p, t); caption(im, text, p); ff.stdin.write(im.tobytes()); t += 1 / FPS
    ff.stdin.close(); assert ff.wait() == 0

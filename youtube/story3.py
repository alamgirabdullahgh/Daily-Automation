# ভিডিও ৩: দুই ভাই, একই বেতন। ইঞ্জিন stick.py, শব্দ nature.py (আসল রেকর্ড)।
import os, subprocess, sys
from PIL import Image, ImageDraw
import nature
from stick import W, H, FPS, GY, GOLD, INK, F, DAD as BLUE, KID as ORANGE, man, room, city, caption

GREY = (205, 205, 215)
HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = [(2.4, "One night, only one son could help.", "heartbeat"), (2.0, "Two brothers. Same salary.", "step"),
          (1.8, "Then came payday.", "drops"), (2.2, "Arman bought a new phone.", "step"),
          (2.3, "Sami saved a little first.", "drops"), (1.8, "Arman laughed at him.", "wind"),
          (2.4, "Month after month...", "wind"), (2.4, "Then Dad fell sick.", "rain"),
          (2.2, "Arman's wallet was empty.", "gasp"), (2.4, "Sami opened his jar.", "breath"),
          (3.0, "Same salary. Different habit. Follow for #4.", "water")]
BG = {"home": room(True), "dim": room(False), "day": city((72, 60, 108), (238, 138, 100), sun=1010, seed=9),
      "night": city((6, 8, 24), (32, 36, 70), moon=True)}

def jar(d, x, y, fill):
    d.rounded_rectangle([x - 70, y - 160, x + 70, y], 24, outline=INK, width=9)
    d.rectangle([x - 55, y - 182, x + 55, y - 160], fill=(150, 105, 74))
    for i in range(int(fill * 18)):
        cx, cy = x - 44 + (i % 3) * 44, y - 24 - (i // 3) * 22
        d.ellipse([cx - 22, cy - 13, cx + 22, cy + 13], fill=GOLD, outline=(150, 110, 40), width=3)

def bag(d, x, color):
    d.arc([x - 28, GY - 135, x + 28, GY - 65], 180, 360, fill=INK, width=7)
    d.rectangle([x - 55, GY - 100, x + 55, GY], fill=color)

def bed(d, p):
    d.rectangle([330, 1215, 800, 1265], fill=(112, 80, 62))
    for x in (345, 785): d.line([(x, 1150), (x, GY)], fill=(90, 64, 52), width=22)
    d.ellipse([355, 1120, 455, 1220], fill=(250, 246, 236), outline=GREY, width=14)
    for x in (385, 425): d.line([(x - 12, 1165), (x + 12, 1165)], fill=(35, 30, 40), width=6)
    d.rounded_rectangle([455, 1160, 790, 1225], 30, fill=(96, 120, 170))

def note(d, x, y): d.rectangle([x - 45, y - 24, x + 45, y + 24], fill=(120, 200, 130), outline=(40, 100, 60), width=5)

def scene(n, p, t):
    sky = ["dim", "home", "day", "day", "home", "home", "day", "night", "night", "home", "home"][n]
    im = BG[sky].copy(); d = ImageDraw.Draw(im); e = min(1, p * 1.8)
    if n == 0:
        bed(d, p); man(d, 190, BLUE, sad=True, bend=.3, t=t); man(d, 900, ORANGE, face=-1, sad=True, bend=.3, t=t + 1)
    elif n == 1:
        go = 120 * e
        man(d, 200 + go, BLUE, walk=go, t=t); man(d, 880 - go, ORANGE, walk=go, face=-1, t=t + 1)
    elif n == 2:
        for x, c, f in ((300, BLUE, 1), (780, ORANGE, -1)):
            man(d, x, c, face=f, arm=(x + f * 110, 1060), t=t); note(d, x + f * 130, 1045 - 40 * e)
    elif n == 3:
        man(d, 500, ORANGE, arm=(630, 960), t=t)
        d.rounded_rectangle([600, 860, 690, 1010], 16, fill=(20, 22, 30), outline=(130, 220, 255), width=8)
        for i in range(3): note(d, 790 + i * 70, 860 - 150 * p - i * 75)  # টাকা উড়ে যাচ্ছে
    elif n == 4:
        jar(d, 700, GY, .15 + .15 * e); man(d, 400, BLUE, arm=(640, 1050), bend=.25, t=t)
        y = 1050 + 130 * ((p * 3) % 1); d.ellipse([678, y - 18, 722, y + 18], fill=GOLD)
    elif n == 5:
        man(d, 330, BLUE, sad=True, t=t); jar(d, 180, GY, .3)
        man(d, 720, ORANGE, face=-1, arm=(520, 1000), bend=.15, t=t * 3)
        d.text((760, 790 + 15 * (int(t * 8) % 2)), "HA HA", font=F[80], fill=GOLD, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    elif n == 6:
        man(d, 300, ORANGE, t=t)
        for i in range(int(1 + 3 * p)): bag(d, 100 + i * 105, [(230, 90, 100), (90, 170, 200), (180, 130, 220), (240, 160, 80)][i])
        man(d, 640, BLUE, face=1, t=t + 1); jar(d, 880, GY, .3 + .7 * p)
    elif n == 7:
        for i in range(160): x, y = (i * 137 - int(t * 260)) % W, (i * 251 + int(t * 1500)) % GY; d.line([(x, y), (x - 8, y + 46)], fill=(150, 182, 224), width=4)
        man(d, 540, GREY, bend=.3 + .7 * e, sad=True, t=t)
        d.line([(650, GY), (650 + 80 * e, GY - 250 + 230 * e)], fill=(150, 105, 74), width=14)
    elif n == 8:
        man(d, 520, ORANGE, sad=True, bend=.35, arm=(660, 1050), t=t)
        d.polygon([(610, 1020), (760, 990), (770, 1070), (620, 1100)], fill=(120, 80, 60), outline=INK)
        d.text((690, 900 - 40 * e), "0", font=F[80], fill=(255, 90, 90), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    elif n == 9:
        jar(d, 640, GY, 1 - .6 * e); man(d, 390, BLUE, arm=(580, 1150), bend=.4, t=t)
        for i in range(5): note(d, 640 + i * 50 * e, 1130 - i * 45 * e)
    else:
        man(d, 250, BLUE, t=t); man(d, 520, GREY, 380, bend=.2, t=t + 1); man(d, 820, ORANGE, face=-1, bend=.2, t=t + 2)
        jar(d, 120, GY, .5)
    z = 1 + .07 * p; cw, ch = W / z, H / z; top = (GY - 200) * (1 - 1 / z)
    return im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, top, (W - cw) / 2 + cw, top + ch))

def frame(n, p, t):
    im = scene(n, p, t); caption(im, SCENES[n][1], max(p, .2) if n == 0 else p); return im

def thumb(path):
    im = Image.new("RGB", (1280, 720), (18, 20, 36))
    for x, n in ((0, 8), (640, 9)): im.paste(scene(n, .9, 1.0).crop((0, 600, 1080, 1600)).resize((640, 593)), (x, 127))
    d = ImageDraw.Draw(im); d.line([(640, 127), (640, 720)], fill=INK, width=8)
    d.text((640, 65), "SAME SALARY", font=F[80], fill=GOLD, anchor="mm")
    im.save(path, quality=90)

if __name__ == "__main__":
    folder = os.path.join(HERE, "videos", "003-brothers")
    os.makedirs("out", exist_ok=True)
    nature.render("out/a.wav", [(dur, s) for dur, _, s in SCENES])
    if not os.path.exists(os.path.join(folder, "thumb.jpg")): thumb(os.path.join(folder, "thumb.jpg"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", "out/a.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "out/video.mp4"], stdin=subprocess.PIPE)
    t = 0
    for n, (dur, _, _) in enumerate(SCENES):
        for k in range(round(dur * FPS)):
            ff.stdin.write(frame(n, k / (dur * FPS), t).tobytes()); t += 1 / FPS
    ff.stdin.close(); assert ff.wait() == 0
    sheet = Image.new("RGB", (6 * 270, 2 * 480))
    for n in range(len(SCENES)): sheet.paste(frame(n, .75, 1.0).resize((270, 480)), (n % 6 * 270, n // 6 * 480))
    sheet.save("out/sheet.jpg")

# দৃশ্যপট (Pillow, ২ গুণ বড় এঁকে ছোট করা): street, night, pay, shop, home। স্থানাঙ্ক ১২৮০x৭২০, মেঝে y=610।
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, K = 1920, 1080, 3.0   # K: ১২৮০ স্থানাঙ্ক -> ৩৮৪০ পিক্সেল

def S(*v): return [x * K for x in v]
def grad(top, bot, y0=0, y1=720):
    g = Image.new("RGB", (1, 720))
    for y in range(720):
        k = min(1, max(0, (y - y0) / (y1 - y0))); g.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    return g.resize((int(1280 * K), int(720 * K))).convert("RGBA")

def box(d, x, y, w, h, fill, r=6, line=(45, 35, 50), lw=3):
    d.rounded_rectangle(S(x, y, x + w, y + h), r * K, fill=fill, outline=line, width=int(lw * K) if line else 0)
def oval(d, x, y, rx, ry, fill): d.ellipse(S(x - rx, y - ry, x + rx, y + ry), fill=fill)
def poly(d, pts, fill): d.polygon([(x * K, y * K) for x, y in pts], fill=fill)

def glow(im, x, y, r, col, a=110):
    lay = Image.new("RGBA", (im.width // 4, im.height // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = K / 4; d.ellipse([(x - r) * f, (y - r) * f, (x + r) * f, (y + r) * f], fill=col + (a,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r * f / 2)).resize(im.size))

def shadow(d, x, w): d.ellipse(S(x - w / 2, 603, x + w / 2, 620), fill=(0, 0, 0, 40))

def floor(d, base, line):
    box(d, -10, 580, 1300, 150, base, 0, None)
    for i in range(-2, 16): d.line(S(i * 100 + 40, 580, i * 130 - 120, 720), fill=line, width=int(2 * K))
    d.line(S(0, 580, 1280, 580), fill=(45, 35, 50), width=int(3 * K))

def window(d, x, y, sky, night=False):
    box(d, x, y, 190, 150, sky, 8, (90, 60, 45), 8)
    if night:
        oval(d, x + 140, y + 42, 22, 22, (250, 240, 200))
        for i in range(14): oval(d, x + 15 + (i * 53) % 165, y + 15 + (i * 37) % 115, 1.6, 1.6, (255, 255, 255))
    else:
        oval(d, x + 55, y + 45, 28, 12, (255, 255, 255)); oval(d, x + 80, y + 38, 20, 14, (255, 255, 255))
        poly(d, [(x + 4, y + 146), (x + 60, y + 100), (x + 120, y + 135), (x + 160, y + 110), (x + 186, y + 146)], (130, 190, 130))
    d.line(S(x + 95, y, x + 95, y + 150), fill=(90, 60, 45), width=int(6 * K))
    d.line(S(x, y + 75, x + 190, y + 75), fill=(90, 60, 45), width=int(5 * K))

def plant(d, x, y):
    box(d, x - 24, y - 44, 48, 44, (196, 100, 70), 6)
    for dx, dy, r in ((-22, -70, 20), (0, -92, 25), (24, -68, 19), (-4, -62, 18)): oval(d, x + dx, y + dy, r, r, (76, 150, 100))

def street():
    im = grad((244, 176, 120), (255, 226, 180), 0, 520); d = ImageDraw.Draw(im, "RGBA")
    glow(im, 960, 180, 150, (255, 240, 200), 200); oval(d, 960, 180, 52, 52, (255, 246, 214))
    r = random.Random(4)
    for layer, (col, top) in enumerate((((196, 146, 140), 250), ((150, 110, 122), 330))):
        x = -20
        while x < 1300:
            w, h = r.randint(70, 140), r.randint(0, 130); box(d, x, top - h, w, 600 - top + h, col, 4, None)
            for wy in range(top - h + 18, 540, 34):
                for wx in range(x + 14, x + w - 16, 28): box(d, wx, wy, 11, 16, (255, 214, 150) if r.random() < .35 else (120, 86, 100), 2, None)
            x += w + r.randint(4, 18)
    box(d, 60, 150, 330, 430, (92, 110, 140), 8); box(d, 90, 180, 270, 44, (240, 240, 244), 6)
    for i in range(3):
        for j in range(3): box(d, 92 + j * 94, 248 + i * 74, 76, 54, (170, 208, 232), 4)
    box(d, 165, 470, 120, 110, (60, 50, 70), 4); box(d, 172, 478, 50, 102, (130, 170, 196), 2); box(d, 228, 478, 50, 102, (130, 170, 196), 2)
    floor(d, (178, 166, 170), (150, 138, 146))
    d.line(S(1150, 580, 1150, 330), fill=(60, 50, 70), width=int(10 * K)); oval(d, 1150, 322, 22, 16, (255, 236, 170))
    plant(d, 450, 590)
    return im

def night():
    im = grad((40, 44, 92), (74, 66, 116)); d = ImageDraw.Draw(im, "RGBA")
    box(d, 636, -10, 8, 600, (30, 26, 50), 0, None)
    for x0, wall in ((0, (66, 62, 112, 255)), (644, (58, 74, 116, 255))):
        box(d, x0, 0, 636, 580, wall, 0, None); window(d, x0 + 400, 110, (30, 40, 90), True)
        box(d, x0 + 70, 150, 110, 90, (200, 180, 160), 4); box(d, x0 + 82, 162, 86, 66, (120, 150, 190), 2)
    floor(d, (104, 74, 88), (84, 58, 74))
    for x in (60, 704):
        box(d, x, 500, 46, 100, (110, 72, 60)); box(d, x + 40, 520, 330, 70, (226, 224, 236), 18); box(d, x + 56, 488, 80, 40, (250, 250, 252), 16)
        box(d, x + 140, 510, 232, 74, (120, 90, 160) if x > 600 else (176, 82, 90), 20)
    for x0 in (0, 644):
        beam(im, [(x0 + 410, 120), (x0 + 580, 120), (x0 + 420, 660), (x0 + 120, 660)], (170, 190, 255), 46)
        box(d, x0 + 378, 92, 26, 200, (150, 92, 130), 10); box(d, x0 + 586, 92, 26, 200, (150, 92, 130), 10)
    d = ImageDraw.Draw(im, "RGBA"); oval(d, 300, 215, 30, 30, (235, 232, 245)); d.line(S(300, 215, 300, 195), fill=(45, 35, 50), width=int(4 * K)); d.line(S(300, 215, 314, 222), fill=(45, 35, 50), width=int(4 * K))
    glow(im, 1180, 420, 130, (255, 200, 120), 130); d = ImageDraw.Draw(im, "RGBA"); poly(d, [(1156, 420), (1204, 420), (1220, 462), (1140, 462)], (246, 190, 100)); box(d, 1176, 462, 8, 100, (60, 45, 50), 2, None)
    return im

def texture(im, amt=7, seed=3):
    n = np.random.default_rng(seed).normal(0, amt, (im.height // 3, im.width // 3))
    n = Image.fromarray(np.uint8(np.clip(128 + n, 0, 255))).resize(im.size, Image.BILINEAR)
    a = np.asarray(im).astype(np.int16); a[..., :3] += (np.asarray(n).astype(np.int16) - 128)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)), "RGBA")

def beam(im, pts, col, a):
    lay = Image.new("RGBA", (im.width // 4, im.height // 4), (0, 0, 0, 0)); f = K / 4
    ImageDraw.Draw(lay).polygon([(x * f, y * f) for x, y in pts], fill=col + (a,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9)).resize(im.size, Image.BILINEAR))

def vignette(im, a=120):
    y, x = np.mgrid[0:180, 0:320]
    r = np.clip((np.hypot((x - 160) / 190, (y - 80) / 130) - .45) * a * 1.4, 0, a)
    lay = Image.new("RGBA", (320, 180), (20, 10, 35, 0)); lay.putalpha(Image.fromarray(np.uint8(r)))
    im.alpha_composite(lay.resize(im.size, Image.BILINEAR)); return im

def rug(d, x, w, col):
    d.ellipse(S(x - w / 2, 592, x + w / 2, 668), fill=col, outline=(45, 35, 50), width=int(2 * K))
    d.ellipse(S(x - w / 2 + 22, 601, x + w / 2 - 22, 659), outline=(255, 240, 214), width=int(3 * K))

def lamp(im, x, col=(255, 214, 140)):
    glow(im, x, 190, 150, col, 120); d = ImageDraw.Draw(im, "RGBA")
    d.line(S(x, 0, x, 130), fill=(45, 35, 50), width=int(3 * K)); poly(d, [(x - 20, 130), (x + 20, 130), (x + 46, 168), (x - 46, 168)], (232, 150, 90)); oval(d, x, 170, 18, 7, (255, 240, 190))

def room(wall, trim):
    im = grad(wall, tuple(max(0, c - 22) for c in wall)); d = ImageDraw.Draw(im, "RGBA")
    for x in range(30, 1281, 64):
        for y in range(40 + (x // 64 % 2) * 32, 420, 64): poly(d, [(x, y - 7), (x + 5, y), (x, y + 7), (x - 5, y)], (255, 255, 255, 46))
    box(d, -10, 440, 1300, 112, tuple(max(0, c - 38) for c in wall), 0, None)
    for x in range(16, 1280, 128): box(d, x, 456, 104, 80, None, 6, tuple(max(0, c - 70) for c in wall), 2)
    d.line(S(0, 440, 1280, 440), fill=(255, 250, 240), width=int(7 * K)); box(d, -10, -10, 1300, 34, trim, 0)
    box(d, -10, 552, 1300, 30, trim, 0)
    floor(d, (176, 124, 86), (150, 100, 68))
    return im, d

def pay():
    im, d = room((246, 210, 170), (160, 110, 90)); window(d, 545, 130, (150, 206, 240)); rug(d, 640, 620, (188, 92, 86))
    for x in (130, 990):
        box(d, x, 150, 150, 110, (255, 250, 240), 6, (90, 60, 45), 7); oval(d, x + 75, 205, 30, 30, (240, 190, 80))
    box(d, 470, 440, 340, 120, (90, 140, 160), 30); box(d, 455, 500, 370, 80, (104, 156, 176), 24); plant(d, 70, 592); plant(d, 1215, 592)
    return im

def shop():
    im, d = room((200, 214, 240), (90, 100, 140))
    box(d, 640, 90, 560, 80, (66, 60, 120), 16); 
    for i in range(3):
        y = 200 + i * 100; box(d, 660, y + 70, 540, 14, (140, 110, 100), 4)
        for j in range(6):
            x = 685 + j * 86; box(d, x, y, 40, 70, (38, 42, 64), 8); box(d, x + 5, y + 7, 30, 52, ((120, 214, 255), (255, 150, 180), (150, 236, 170))[(i + j) % 3], 3, None)
    glow(im, 920, 300, 260, (255, 255, 255), 50); d = ImageDraw.Draw(im, "RGBA"); box(d, 760, 500, 340, 90, (230, 120, 90), 10)
    return im

def home():
    im, d = room((188, 222, 200), (80, 130, 110)); window(d, 150, 130, (150, 206, 240))
    box(d, 860, 150, 300, 14, (140, 100, 80), 3); box(d, 860, 260, 300, 14, (140, 100, 80), 3)
    for i in range(16): box(d, 872 + i * 17, 100 + (i % 3) * 6, 14, 50 - (i % 3) * 6, ((228, 82, 60), (66, 138, 216), (240, 190, 80))[i % 3], 2)
    plant(d, 1120, 260); plant(d, 80, 592)
    rug(d, 600, 640, (92, 130, 160))
    box(d, 690, 478, 210, 18, (150, 104, 74), 5); box(d, 704, 496, 16, 110, (120, 82, 58), 3); box(d, 870, 496, 16, 110, (120, 82, 58), 3)
    return im

def finish(name, im):
    d = ImageDraw.Draw(im, "RGBA")
    if name in ("pay", "home"):
        wx = 545 if name == "pay" else 150
        beam(im, [(wx + 10, 140), (wx + 180, 140), (wx + 420, 700), (wx + 90, 700)], (255, 244, 200), 55)
    if name == "shop":
        for x in (240, 520): lamp(im, x, (210, 230, 255))
    if name == "home": lamp(im, 520)
    return vignette(texture(im), 150 if name == "night" else 105)

def scene(name): return finish(name, SCENES[name]())

SCENES = {"street": street, "night": night, "pay": pay, "shop": shop, "home": home}

# কণ্ঠ ছাড়া স্টিক-ফিগার Shorts: ছবি PIL দিয়ে, সংগীত ও শব্দ নিজে বানানো (numpy)।
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
GY = 1350
INK, DAD, KID, GOLD = (235, 238, 245), (120, 190, 255), (255, 196, 90), (255, 214, 110)
FONT = next(p for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"] if os.path.exists(p))
F = {n: ImageFont.truetype(FONT, n) for n in (48, 64, 80)}
# (সেকেন্ড, পর্দার লেখা, আকাশের রং)
SCENES = [(4.5, "He said he wasn't hungry.", (32, 36, 58)), (4.5, "He said his shoes were fine.", (45, 38, 60)),
          (5.5, "He said the rain felt nice.", (24, 32, 46)), (3.5, "Dad lied a lot.", (12, 14, 22)),
          (6.0, "Years later, I understood.", (70, 52, 60)), (4.0, "Call your dad today.", (18, 20, 32))]

def man(d, x, color, h=420, bend=0.0, walk=0.0, arm=None, sad=False):
    s = h / 420; w = int(16 * s)
    hip = (x, GY - 170 * s); neck = (x + bend * 90 * s, hip[1] - (160 - bend * 30) * s)
    for k in (-1, 1):
        sw = math.sin(walk + (0 if k < 0 else math.pi)) * 45 * s if walk else k * 45 * s
        d.line([hip, (x + sw, GY)], fill=color, width=w)
    d.line([hip, neck], fill=color, width=w)
    sh = (neck[0], neck[1] + 25 * s)
    d.line([sh, (sh[0] - 70 * s, sh[1] + 110 * s)], fill=color, width=w)
    hand = arm or (sh[0] + 70 * s, sh[1] + 110 * s)
    d.line([sh, hand], fill=color, width=w)
    r = 55 * s; cx, cy = neck[0] + bend * 25 * s, neck[1] - r
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)
    for k in (-1, 1):
        d.ellipse([cx + k * 18 * s - 6 * s, cy - 12 * s, cx + k * 18 * s + 6 * s, cy], fill=color)
    y = cy + 16 * s
    d.arc([cx - 20 * s, y, cx + 20 * s, y + 24 * s], 200 if sad else 20, 340 if sad else 160, fill=color, width=int(6 * s))

def umbrella(d, x, y, color=(230, 90, 100)):
    d.pieslice([x - 170, y - 120, x + 170, y + 120], 180, 360, fill=color)
    d.line([(x, y), (x, y + 210)], fill=INK, width=10)

def scene(n, p, t, sky):
    im = Image.new("RGB", (W, H), sky); d = ImageDraw.Draw(im)
    d.rectangle([0, GY, W, H], fill=tuple(int(c * .55) for c in sky)); d.line([(0, GY), (W, GY)], fill=INK, width=6)
    e = min(1, p * 1.6)
    if n == 0:  # একটাই রুটি
        d.rectangle([330, 1180, 750, 1200], fill=(150, 110, 80))
        for x in (360, 720): d.line([(x, 1200), (x, GY)], fill=(150, 110, 80), width=14)
        px = 440 + 200 * e
        man(d, 250, DAD, arm=(px - 40, 1150), sad=p > .7); man(d, 820, KID, 290)
        d.ellipse([px - 60, 1130, px + 60, 1180], fill=GOLD)
    elif n == 1:  # নতুন জুতা, বাবার ছেঁড়া জুতা
        man(d, 320, DAD); man(d, 760, KID, 290)
        for x in (715, 805): d.ellipse([x - 40, GY - 25, x + 40, GY + 12], fill=(255, 80, 80))
        for x in (275, 365):
            d.ellipse([x - 40, GY - 20, x + 40, GY + 10], fill=(110, 90, 70))
            d.line([(x - 15, GY - 15), (x, GY + 2), (x + 14, GY - 12)], fill=sky, width=8)
    elif n == 2:  # বৃষ্টি
        x = 300 + 300 * p
        man(d, x, DAD, walk=t * 6, arm=(x + 190, 1090)); umbrella(d, x + 200, 880); man(d, x + 220, KID, 290, walk=t * 7)
        for i in range(150):
            rx = (i * 137) % W; ry = (i * 251 + int(t * 1500)) % GY
            if not (abs(rx - (x + 200)) < 170 and ry > 800): d.line([(rx, ry), (rx - 8, ry + 40)], fill=(130, 160, 200), width=4)
    elif n == 3:  # রাতে একা, ক্লান্ত বাবা
        d.ellipse([780, 620, 900, 740], fill=(230, 230, 200)); d.ellipse([810, 600, 930, 720], fill=sky)
        man(d, 500, DAD, bend=.6, sad=True)
        for x, y in ((440, 1345), (600, 1345)): d.ellipse([x - 40, y - 20, x + 40, y + 10], fill=(110, 90, 70))
    elif n == 4:  # বড় ছেলে বুড়ো বাবার ওপর ছাতা ধরে
        d.ellipse([390, 1000 - 250 * e, 690, 1300 - 250 * e], fill=(240, 150, 90)); d.rectangle([0, GY, W, H], fill=(38, 28, 33))
        x = 330 + 130 * p
        man(d, x, DAD, 370, bend=.5, walk=t * 3); man(d, x + 270, KID, 450, walk=t * 3, arm=(x + 100, 990)); umbrella(d, x + 60, 790)
    else:
        man(d, 420, DAD, 370, bend=.3); man(d, 660, KID, 450, arm=(470, 1070))
        k = 1 + .08 * math.sin(t * 6); cx, cy, r = 540, 700, 55 * k
        for s in (-1, 1): d.ellipse([cx + s * r - r, cy - r, cx + s * r + r, cy + r], fill=(235, 80, 100))
        d.polygon([(cx - 2 * r + 5, cy + 20), (cx + 2 * r - 5, cy + 20), (cx, cy + 2.2 * r)], fill=(235, 80, 100))
    return im

def caption(im, text, p):
    d = ImageDraw.Draw(im); size = 80
    words, lines = text.split(), [""]
    for w in words:
        c = (lines[-1] + " " + w).strip()
        if d.textlength(c, font=F[size]) > 900: lines.append(w)
        else: lines[-1] = c
    pop = min(1, p * 8)
    for i, l in enumerate(lines):
        d.text((W / 2, 420 + i * 105 + (1 - pop) * 40), l, font=F[size], fill=GOLD if "lied" in l else INK, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))

def sound(path, total):
    N = int(total * SR); a = np.zeros(N); rng = np.random.default_rng(7)
    def tone(at, f, dur, vol, decay):
        i = int(at * SR); n = min(int(dur * SR), N - i); t = np.arange(n) / SR
        a[i:i + n] += vol * np.minimum(1, t * 30) * np.exp(-t * decay) * (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t))
    chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]
    for k in range(int(total / .55)):
        c = chords[(k // 8) % 4]; tone(k * .55, c[[0, 1, 2, 1][k % 4]] * 2, 1.6, .10, 2.5)
        if k % 8 == 0:
            for f in c: tone(k * .55, f / 2, 4.4, .05, .4)
    at = 0
    for n, (d, _, _) in enumerate(SCENES):
        tone(at + .05, 880, .5, .12, 9)
        if n == 2:
            i, m = int(at * SR), int(d * SR)
            a[i:i + m] += np.convolve(rng.standard_normal(m), np.ones(4) / 4, "same") * .05 * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / SR * 3)
        at += d
    a *= .8 / np.abs(a).max()
    a[-SR:] *= np.linspace(1, 0, SR)
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32767).astype(np.int16).tobytes())

def build(out="out"):
    os.makedirs(out, exist_ok=True)
    total = sum(s[0] for s in SCENES); sound(f"{out}/a.wav", total)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", f"{out}/a.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", f"{out}/video.mp4"], stdin=subprocess.PIPE)
    t = 0
    for n, (dur, text, sky) in enumerate(SCENES):
        for k in range(int(dur * FPS)):
            p = k / (dur * FPS); im = scene(n, p, t, sky); caption(im, text, p); ff.stdin.write(im.tobytes()); t += 1 / FPS
    ff.stdin.close(); assert ff.wait() == 0

if __name__ == "__main__":
    build()

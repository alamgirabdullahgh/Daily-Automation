# কথা ছাড়া স্টিক-ফিগার Shorts: ছবি PIL দিয়ে; বাদ্যযন্ত্র নেই, শুধু কণ্ঠের মতো গুনগুন ও পরিবেশের শব্দ (numpy)।
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 44100
GY = 1350
INK, DAD, KID, GOLD = (235, 238, 245), (120, 190, 255), (255, 196, 90), (255, 214, 110)
FONT = next(p for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"] if os.path.exists(p))
F = {n: ImageFont.truetype(FONT, n) for n in (48, 64, 80)}
# (সেকেন্ড, পর্দার লেখা, আকাশের রং)
SCENES = [(4.5, "He said he wasn't hungry.", (32, 36, 58)), (4.5, "He said his shoes were fine.", (45, 38, 60)),
          (5.5, "He said the rain felt nice.", (24, 32, 46)), (3.5, "Dad lied a lot.", (12, 14, 22)),
          (6.0, "Years later, I understood.", (70, 52, 60)), (4.0, "Call your dad today.", (18, 20, 32))]

def limb(d, a, b, l, side, color, w):
    # দুই হাড়ের অঙ্গ: side=+1 হলে গিঁট ডানে বাঁকে, -1 হলে বামে
    dx, dy = b[0] - a[0], b[1] - a[1]; D = max(1, min(math.hypot(dx, dy), 2 * l - 1)); ang = math.atan2(dy, dx)
    b = (a[0] + D * math.cos(ang), a[1] + D * math.sin(ang)); bend = math.acos(D / (2 * l))
    j = max((( a[0] + l * math.cos(ang + k * bend), a[1] + l * math.sin(ang + k * bend)) for k in (-1, 1)), key=lambda p: p[0] * side)
    d.line([a, j, b], fill=color, width=w, joint="curve")
    for x, y in (a, j, b): d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)

def man(d, x, color, h=420, bend=0.0, walk=None, face=1, arm=None, sad=False, t=0.0):
    # walk = পথ চলার দূরত্ব (পিক্সেল); মাটিতে থাকা পা স্থির থাকে, হাঁটু সামনের (face) দিকে বাঁকে
    s = h / 420; w = int(20 * s); leg = 89 * s; step = 110 * s
    bob = 8 * s * abs(math.sin(math.pi * walk / step)) if walk is not None else 2 * s * math.sin(t * 2.2)
    hip = (x, GY - 170 * s - bob)
    neck = (x + face * bend * 80 * s, hip[1] - (150 - bend * 28) * s)
    sh = (neck[0], neck[1] + 28 * s)
    swing = 0
    for k in (0, 1):
        if walk is None: foot = (x + (k * 2 - 1) * 38 * s, GY)
        else:
            u = (walk / (2 * step) + k * .5) % 1
            if u < .5: fx, fy = step / 2 - u * 2 * step, 0
            else: q = (u - .5) * 2; fx, fy = -step / 2 + step * q, 34 * s * math.sin(math.pi * q)
            foot = (x + face * fx, GY - fy)
            if k == 0: swing = -fx / step
        limb(d, hip, foot, leg, face, color, w)
        d.line([foot, (foot[0] + face * 30 * s, foot[1])], fill=color, width=w)
    d.line([hip, neck], fill=color, width=w)
    hands = [(sh[0] - 55 * s + face * swing * 60 * s, sh[1] + 125 * s), arm or (sh[0] + 55 * s - face * swing * 60 * s, sh[1] + 125 * s)]
    for k, hand in enumerate(hands):
        limb(d, sh, hand, 72 * s, -face if walk is not None else (-1 if k == 0 else 1), color, int(w * .85))
    r = 58 * s; cx, cy = neck[0] + face * bend * 26 * s, neck[1] - r + 4
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 246, 236), outline=color, width=w)
    ink = (35, 30, 40); ex = cx + face * 12 * s
    for k in (-1, 1):
        a = ex + k * 17 * s
        if (t % 3.1) < .12: d.line([(a - 8 * s, cy - 6 * s), (a + 8 * s, cy - 6 * s)], fill=ink, width=int(6 * s))
        else: d.ellipse([a - 7 * s, cy - 15 * s, a + 7 * s, cy + 3 * s], fill=ink)
        if sad: d.line([(a - k * 11 * s, cy - 32 * s), (a + k * 11 * s, cy - 23 * s)], fill=ink, width=int(5 * s))
    y = cy + 18 * s
    d.arc([ex - 19 * s, y, ex + 19 * s, y + 24 * s], 200 if sad else 20, 340 if sad else 160, fill=ink, width=int(6 * s))

def umbrella(d, x, y, color=(230, 90, 100)):
    d.pieslice([x - 190, y - 130, x + 190, y + 130], 180, 360, fill=color)
    for k in range(4): d.pieslice([x - 190 + k * 95, y - 22, x - 95 + k * 95, y + 22], 180, 360, fill=tuple(int(c * .72) for c in color))
    d.line([(x, y - 150), (x, y + 215)], fill=INK, width=11)

def mix(a, b, k): return tuple(int(i + (j - i) * k) for i, j in zip(a, b))

def gradient(top, bottom):
    g = Image.new("RGB", (1, H))
    for y in range(H): g.putpixel((0, y), mix(top, bottom, min(1, y / GY)))
    return g.resize((W, H))

def glow(im, x, y, r, color, k=.6):
    m = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(m).ellipse([(x - r) / 4, (y - r) / 4, (x + r) / 4, (y + r) / 4], fill=int(255 * k))
    im.paste(Image.new("RGB", (W, H), color), (0, 0), m.filter(ImageFilter.GaussianBlur(r / 8)).resize((W, H)))

def room(warm):
    im = gradient((58, 44, 62) if warm else (38, 40, 66), (122, 86, 74) if warm else (76, 72, 98)); d = ImageDraw.Draw(im)
    d.rectangle([610, 690, 940, 1000], fill=(22, 30, 62), outline=(150, 110, 85), width=18)
    for x, y in ((660, 740), (720, 850), (880, 930), (840, 760), (690, 950)): d.ellipse([x, y, x + 7, y + 7], fill=(240, 240, 210))
    d.ellipse([800, 730, 880, 810], fill=(246, 236, 190))
    d.line([(775, 690), (775, 1000)], fill=(150, 110, 85), width=12); d.line([(610, 845), (940, 845)], fill=(150, 110, 85), width=12)
    d.rectangle([110, 760, 330, 920], fill=(196, 160, 118), outline=(105, 74, 56), width=14)
    d.polygon([(135, 895), (200, 815), (245, 868), (270, 840), (305, 895)], fill=(92, 120, 96))
    glow(im, 500, 800, 330, (255, 196, 110), .5); d = ImageDraw.Draw(im)
    d.line([(500, 0), (500, 740)], fill=(30, 24, 30), width=6); d.polygon([(450, 740), (550, 740), (590, 810), (410, 810)], fill=(240, 176, 90))
    d.rectangle([0, GY, W, H], fill=(84, 58, 50))
    for x in range(-200, W + 200, 160): d.line([(x, GY), ((x - 540) * 1.8 + 540, H)], fill=(66, 45, 40), width=5)
    d.rectangle([0, GY - 14, W, GY + 6], fill=(55, 38, 36))
    return im

def city(top, bottom, sun=None, moon=False, seed=3):
    im = gradient(top, bottom); rng = np.random.default_rng(seed)
    if sun: glow(im, 540, sun, 420, (255, 170, 100), .75); ImageDraw.Draw(im).ellipse([410, sun - 130, 670, sun + 130], fill=(255, 205, 130))
    if moon:
        glow(im, 850, 700, 200, (200, 210, 255), .35); ImageDraw.Draw(im).ellipse([790, 640, 910, 760], fill=(240, 240, 215))
    d = ImageDraw.Draw(im)
    if moon:
        for _ in range(80):
            x, y = rng.integers(0, W), rng.integers(40, 850); d.ellipse([x, y, x + 5, y + 5], fill=(220, 225, 240))
    for depth, base in ((.55, 900), (.28, 1040)):
        x = -30
        while x < W:
            bw = int(rng.integers(110, 210)); y = base + int(rng.integers(-90, 130)); c = mix((16, 18, 32), bottom, depth)
            d.rectangle([x, y, x + bw, GY], fill=c)
            for wx in range(x + 20, x + bw - 30, 42):
                for wy in range(y + 24, GY - 70, 58):
                    if rng.random() < .22: d.rectangle([wx, wy, wx + 18, wy + 27], fill=mix(c, (255, 214, 130), .75))
            x += bw + 8
    d.rectangle([0, GY, W, H], fill=(34, 32, 44)); d.rectangle([0, GY, W, GY + 16], fill=(92, 88, 108))
    for x in range(20, W, 190): d.rectangle([x, GY + 150, x + 100, GY + 164], fill=(120, 112, 90))
    return im

BG = [room(True), room(False), city((14, 20, 40), (52, 66, 92), seed=5), city((6, 8, 24), (32, 36, 70), moon=True),
      city((72, 60, 108), (238, 138, 100), sun=1010, seed=9), city((30, 34, 80), (190, 110, 120), sun=1180, seed=11)]

def scene(n, p, t, sky):
    im = BG[n].copy()
    if n == 2: glow(im, 175, 800, 190, (255, 210, 130), .6)
    d = ImageDraw.Draw(im); e = min(1, p * 1.6); e = e * e * (3 - 2 * e)
    if n == 0:  # একটাই রুটি
        d.rectangle([330, 1180, 750, 1206], fill=(176, 126, 86))
        for x in (360, 720): d.line([(x, 1200), (x, GY)], fill=(150, 105, 74), width=18)
        px = 440 + 200 * e
        d.ellipse([px - 66, 1146, px + 66, 1184], fill=(235, 236, 240)); d.ellipse([px - 46, 1134, px + 46, 1170], fill=GOLD)
        man(d, 250, DAD, arm=(px - 66, 1165), sad=p > .7, t=t); man(d, 830, KID, 290, face=-1, t=t + 1.3)
    elif n == 1:  # নতুন জুতা, বাবার ছেঁড়া জুতা
        man(d, 320, DAD, t=t); man(d, 760, KID, 290, face=-1, t=t + 1.3)
        for x in (734, 788): d.ellipse([x - 42, GY - 26, x + 26, GY + 14], fill=(255, 84, 84))
        for x in (288, 350):
            d.ellipse([x - 30, GY - 24, x + 44, GY + 12], fill=(120, 96, 76))
            d.line([(x + 8, GY - 16), (x + 22, GY), (x + 38, GY - 12)], fill=(25, 20, 25), width=8)
    elif n == 2:  # বৃষ্টি
        d.line([(110, GY), (110, 770), (175, 770)], fill=(20, 22, 32), width=16); d.ellipse([150, 770, 205, 815], fill=(255, 224, 150))
        go = 380 * p; x = 250 + go
        man(d, x + 200, KID, 290, walk=go, t=t); man(d, x, DAD, walk=go, arm=(x + 130, 1080), t=t + 1)
        umbrella(d, x + 130, 865)
        for i in range(190):
            rx = (i * 137 - int(t * 260)) % W; ry = (i * 251 + int(t * 1500)) % (GY + 200)
            if not (abs(rx - (x + 130)) < 190 and ry > 840): d.line([(rx, ry), (rx - 8, ry + 46)], fill=(150, 182, 224), width=4)
    elif n == 3:  # রাতে একা, ক্লান্ত বাবা
        d.rectangle([330, 1225, 640, 1260], fill=(112, 80, 62))
        for x in (360, 610): d.line([(x, 1250), (x, GY)], fill=(90, 64, 52), width=18)
        man(d, 480, DAD, bend=.75, sad=True, t=t)
        for x in (720, 800): d.ellipse([x - 38, GY - 22, x + 38, GY + 10], fill=(120, 96, 76))
    elif n == 4:  # বড় ছেলে বুড়ো বাবার ওপর ছাতা ধরে
        go = 260 * p; x = 300 + go
        man(d, x + 250, KID, 450, walk=go, arm=(x + 130, 1000), t=t); man(d, x, DAD, 370, bend=.55, walk=go, t=t + 1)
        umbrella(d, x + 130, 760)
    else:
        man(d, 420, DAD, 370, bend=.3, t=t); man(d, 660, KID, 450, face=-1, arm=(470, 1080), t=t + 1.3)
        k = 1 + .08 * math.sin(t * 6); cx, cy, r = 540, 720, 52 * k
        for s in (-1, 1): d.ellipse([cx + s * r - r, cy - r, cx + s * r + r, cy + r], fill=(240, 88, 108))
        d.polygon([(cx - 2 * r + 5, cy + 20), (cx + 2 * r - 5, cy + 20), (cx, cy + 2.2 * r)], fill=(240, 88, 108))
    z = 1 + .05 * p; cw, ch = W / z, H / z  # ধীরে কাছে আসা
    return im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (GY - 200) * (1 - 1 / z), (W - cw) / 2 + cw, (GY - 200) * (1 - 1 / z) + ch))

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

def sound(path, total, scenes=None, rain=(2,), walks={2: 380, 4: 260}):
    scenes = scenes or SCENES
    N = int(total * SR); a = np.zeros(N); rng = np.random.default_rng(7)
    def hum(at, f, dur, vol):  # কণ্ঠের মতো "আ-উ" গুনগুন: হারমোনিক + স্বরধ্বনির অনুরণন
        i = int(at * SR); n = min(int(dur * SR), N - i)
        if n <= 0: return
        t = np.arange(n) / SR; y = np.zeros(n)
        for v in range(3):
            ph = 2 * np.pi * np.cumsum(f * (1 + (v - 1) * .004) * (1 + .008 * np.sin(2 * np.pi * (4.8 + v * .4) * t + v))) / SR
            for h in range(1, 14):
                g = sum(q * math.exp(-((h * f - c) / b) ** 2) for c, b, q in ((500, 180, 1), (900, 200, .5), (2500, 300, .08))) + .04 / h
                y += g * np.sin(h * ph)
        a[i:i + n] += vol * y * np.minimum(1, np.minimum(t / .35, (n / SR - t) / .45))
    def noise(at, dur, vol, smooth):
        i = int(at * SR); n = min(int(dur * SR), N - i)
        e = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / SR * 30)
        a[i:i + n] += vol * np.convolve(rng.standard_normal(n), np.ones(smooth) / smooth, "same") * e
    notes = [220, 261.6, 246.9, 220, 196, 220, 261.6, 293.7, 329.6, 293.7, 261.6, 246.9, 220]
    at, k = 0, 0
    while at < total - .5:
        hum(at, notes[k % len(notes)], 2.3, .11); hum(at, notes[k % len(notes)] / 2, 2.3, .05); at += 2.1; k += 1
    at = 0
    for n, (dur, _, _) in enumerate(scenes):
        if n in rain: noise(at, dur, .05, 4)
        if n in walks:
            speed = walks[n] / dur
            step = 110
            for j in range(int(dur * speed / step)): noise(at + j * step / speed, .07, .12, 30)
        at += dur
    a *= .7 / np.abs(a).max()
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

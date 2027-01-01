# ভিডিও ৯: The Broken Window (সাহস করে ভুল স্বীকার)। কাগজ-কাটা ধরন, সরু গলি, কাছে-দূরে ক্যামেরা।
import math, os, subprocess, sys
import cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nature
W, H, FPS, T = 1080, 1920, 30, 33.0

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease(x): return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def col(c, h, a=1.0): c.set_source_rgba(*[int(h[i:i+2], 16) / 255 for i in (0, 2, 4)], a)

def paper(c, pts, h, dx=9, dy=12):  # কাগজের টুকরো, নিচে ছায়া
    for ox, oy, fill, a in ((dx, dy, "2a1420", .28), (0, 0, h, 1)):
        c.move_to(pts[0][0] + ox, pts[0][1] + oy)
        for x, y in pts[1:]: c.line_to(x + ox, y + oy)
        c.close_path(); col(c, fill, a); c.fill()
def rect(c, x, y, w, h, color, d=9): paper(c, [(x, y), (x+w, y+3), (x+w-2, y+h), (x+3, y+h-2)], color, d, d + 3)
def disc(c, x, y, r, color, d=7):
    for ox, fill, a in ((d, "2a1420", .28), (0, color, 1)):
        c.arc(x + ox, y + ox, r, 0, 2 * math.pi); col(c, fill, a); c.fill()
def line(c, pts, w, color):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(w); col(c, color)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()

def figure(c, x, y, s, shirt, old=False, mood="calm", walk=0.0, arm=(70, -150), face=1):
    # y = পায়ের মাটি
    c.save(); c.translate(x, y); c.scale(s * face, s)
    sw = math.sin(walk) * 34 if walk else 0
    line(c, [(-22, -120), (-28 + sw, -8)], 30, "33263f"); line(c, [(22, -120), (28 - sw, -8)], 30, "33263f")
    top = -285 if old else -270
    paper(c, [(-52, top), (52, top), (70, -105), (-70, -105)], shirt)
    line(c, [(-45, top + 25), (-82, -165)], 24, shirt)
    line(c, [(45, top + 25), arm], 24, shirt); disc(c, arm[0], arm[1], 17, "e8b48c", 3)
    hy = top - 70
    disc(c, 0, hy, 78, "e8b48c")
    if old:  # বাবা: কালো চুল ও গোঁফ
        paper(c, [(-80, hy - 20), (-66, hy - 74), (0, hy - 90), (68, hy - 70), (80, hy - 30), (40, hy - 52), (-50, hy - 50)], "2b1a16", 4, 5)
        paper(c, [(-18, hy + 20), (42, hy + 20), (36, hy + 34), (-12, hy + 34)], "2b1a16", 2, 3)
    else:
        paper(c, [(-82, hy - 6), (-58, hy - 76), (10, hy - 96), (72, hy - 62), (80, hy - 24), (20, hy - 50)], "4a2b22", 4, 5)
    for ex in (-18, 34): disc(c, ex, hy - 4, 9, "2a1420", 0)
    if mood in ("sad", "stern"):
        k = 10 if mood == "sad" else -10
        line(c, [(-32, hy - 24), (-6, hy - 24 - k)], 6, "2a1420"); line(c, [(24, hy - 24 - k), (50, hy - 24)], 6, "2a1420")
    c.set_line_width(7); col(c, "7a2f35")
    if mood == "happy": c.arc(10, hy + 14, 24, .25, math.pi - .25); c.stroke()
    elif mood == "shock": disc(c, 10, hy + 32, 14, "7a2f35", 0)
    elif mood in ("sad", "stern"): c.arc(10, hy + 46, 22, math.pi + .4, -.4); c.stroke()
    else: line(c, [(-6, hy + 30), (28, hy + 30)], 7, "7a2f35")
    c.restore()

def window(c, broken, shade=0.0, fixed=False):
    rect(c, 590, 620, 360, 390, "6b3f3a")
    rect(c, 620, 650, 300, 330, "ffd98a" if fixed else "3a2b4f", 3)
    if shade:
        a = lerp(1060, 990, shade)
        c.save(); c.rectangle(620, 650, 300, 330); c.clip(); figure(c, 770, a + 130, 1.0, "1d1430", True, "stern", arm=(60, -160)); c.restore()
    line(c, [(770, 655), (770, 975)], 16, "6b3f3a"); line(c, [(625, 815), (915, 815)], 16, "6b3f3a")
    if broken:
        hole = [(690, 690), (745, 735), (830, 680), (815, 770), (890, 800), (820, 845), (850, 930), (760, 880), (690, 940), (715, 850), (645, 800), (720, 780)]
        paper(c, hole, "120b20", 3, 3) if not shade else None
        for p in hole[::2]: line(c, [(770, 815), p, (p[0] + (p[0] - 770) * .5, p[1] + (p[1] - 815) * .5)], 5, "fff4dd")

def alley(c, broken, shade=0.0, fixed=False):
    rect(c, -100, -100, 1300, 2120, "f7a65a", 0)
    disc(c, 250, 330, 150, "ffd98a")
    for x, y, w, color in ((-60, 420, 300, "b8566a"), (230, 520, 260, "8f4a72"), (900, 380, 300, "b8566a")):
        rect(c, x, y, w, 900, color)
    rect(c, 470, 430, 640, 880, "d97757")
    paper(c, [(440, 450), (790, 300), (1140, 450)], "7d3f52")
    window(c, broken, shade, fixed)
    rect(c, 990, 870, 190, 440, "5a3550")
    rect(c, -100, 1300, 1300, 900, "7b5063", 0)
    for i in range(14): rect(c, (i % 5) * 240 - 40 + (i // 5) * 90, 1360 + (i // 5) * 130, 170, 60, "8d6072", 4)

def ball(c, x, y, r=52, spin=0.0):
    disc(c, x, y, r, "e84a4a")
    line(c, [(x + math.cos(spin) * r * .8, y + math.sin(spin) * r * .8), (x - math.cos(spin) * r * .8, y - math.sin(spin) * r * .8)], r * .22, "fff4dd")

def jar(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rect(c, -62, -70, 124, 140, "bfe3e0"); rect(c, -50, -96, 100, 28, "8a5a3c", 4)
    for dx, dy in ((-24, 40), (22, 44), (0, 14)): disc(c, dx, dy, 22, "ffc83d", 3)
    c.restore()

def tag(c, a, k=1.0):
    c.select_font_face("Noto Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(66)
    lines = a.split("|"); w = max(c.text_extents(s).x_advance for s in lines) + 90; h = 96 * len(lines) + 40
    c.save(); c.translate(540, 1500); c.rotate(-.02); s = .85 + .15 * ease(k); c.scale(s, s)
    paper(c, [(-w/2, -h/2), (w/2, -h/2 + 6), (w/2 - 6, h/2), (-w/2 + 8, h/2 - 4)], "fff4dd")
    for i, s_ in enumerate(lines):
        col(c, "2a1420"); c.move_to(-c.text_extents(s_).x_advance / 2, -h/2 + 90 + 96 * i); c.show_text(s_)
    c.restore()

def cam(c, cx, cy, z): c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy)

# (শুরু, লেখা)
TEXT = [(0, "YOU BROKE|DAD’S WINDOW."), (1.8, "RUN?|OR KNOCK?"), (3.2, "HIS FRIENDS|RAN."), (7.0, "SHOULD HE|RUN TOO?"), (11.0, "HE KNOCKED ON|DAD’S DOOR."),
        (15.0, "HE HAD ONLY|3 COINS."), (19.2, "“KEEP THEM, SON.|HELP ME FIX IT.”"), (23.6, "“30 YEARS AGO,|I RAN.”"),
        (28.0, "WOULD YOU|HAVE KNOCKED?"), (30.8, "SUBSCRIBE FOR|THE NEXT STORY")]

def frame(c, t):
    c.save()
    if t < 3.2:  # লাথি ও ভাঙা
        k = seg(t, .35, 1.5); hit = t >= 1.5
        sh = math.sin(t * 70) * 16 * (1 - seg(t, 1.5, 2.0)) if hit else 0
        z = lerp(1.0, 1.5, ease(seg(t, .9, 1.5))); cam(c, lerp(540, 720, ease(seg(t, .9, 1.5))) + sh, lerp(960, 900, ease(seg(t, .9, 1.5))), z)
        alley(c, hit)
        figure(c, 260, 1430, 1.15, "2f9c95", mood="shock" if hit else "happy", arm=(90, -230))
        if not hit: ball(c, lerp(340, 770, k), lerp(1360, 815, k) - math.sin(k * math.pi) * 150, lerp(56, 40, k), t * 12)
        else:
            d = t - 1.5
            for i in range(16):
                an = i * 2.4; v = 120 + 40 * (i % 4)
                x = 770 + math.cos(an) * v * d * 2; y = 815 + math.sin(an) * v * d + 520 * d * d
                paper(c, [(x, y), (x + 34, y + 8), (x + 8, y + 36)], "dff3f5", 3, 4)
    elif t < 7.0:  # বন্ধুরা পালায়
        cam(c, 540, 1060, 1.0); alley(c, True)
        for i, color in enumerate(("e3b23c", "4d6fb0")):
            u = seg(t, 3.5 + .25 * i, 5.6 + .25 * i); x = lerp(450 - 150 * i, -320, u)
            figure(c, x, 1450 - 40 * i, 1.0, color, mood="shock", walk=t * 13 + i, face=-1)
        figure(c, 640, 1430, 1.1, "2f9c95", mood="sad", arm=(70, -140))
    elif t < 11.0:  # কাছ থেকে মুখ, তারপর জানালার ছায়া
        if t < 8.9:
            cam(c, 655, 1060, lerp(2.2, 2.6, seg(t, 7.0, 8.9))); alley(c, True)
            figure(c, 640, 1430, 1.1, "2f9c95", mood="sad", arm=(70, -140))
        else:
            cam(c, 770, 850, lerp(1.9, 2.3, seg(t, 8.9, 11.0))); alley(c, True, ease(seg(t, 9.0, 10.2)))
    elif t < 15.0:  # দরজায় কড়া
        cam(c, 820, 1090, 1.45); alley(c, True)
        op = ease(seg(t, 13.6, 14.4))
        if op:
            rect(c, 1000, 880, 170, 420, "ffd98a", 2)
            figure(c, 1060, 1300, 1.05, "7c8a4a", True, "stern", arm=(-60, -170), face=-1)
        u = seg(t, 11.0, 12.2)
        knock = 30 if any(a < t < a + .14 for a in (12.4, 12.8, 13.2)) else 0
        figure(c, lerp(520, 830, u), 1400, 1.0, "2f9c95", mood="sad", walk=t * 9 if u < 1 else 0, arm=(110 + knock, -250))
    elif t < 19.2:  # তিনটি কয়েন
        cam(c, 760, 1100, lerp(1.35, 1.5, seg(t, 15, 19.2))); alley(c, True)
        figure(c, 900, 1420, 1.25, "7c8a4a", True, "stern" if t < 17.8 else "calm", face=-1, arm=(60, -140))
        figure(c, 610, 1420, 1.05, "2f9c95", mood="sad", arm=(120, -200))
        jar(c, 750, 1215, .9)
    elif t < 23.6:  # একসাথে কাচ বসানো
        done = t >= 22.2
        cam(c, 720, 1000, lerp(1.25, 1.4, seg(t, 19.2, 23.6))); alley(c, not done, 0, done)
        u = ease(seg(t, 20.0, 22.2))
        if not done: paper(c, [(620, lerp(1090, 650, u)), (920, lerp(1090, 650, u)), (920, lerp(1420, 980, u)), (620, lerp(1420, 980, u))], "cfeff2", 4, 5)
        figure(c, 520, 1420, 1.1, "2f9c95", mood="happy" if done else "calm", arm=(100, lerp(-180, -330, u)))
        figure(c, 990, 1420, 1.2, "7c8a4a", True, "happy" if done else "calm", face=-1, arm=(100, lerp(-180, -330, u)))
        jar(c, 300, 1370, .8)
    elif t < 28.0:  # পুরোনো ছবি
        rect(c, -100, -100, 1300, 2120, "5a3550", 0); cam(c, 540, 960, lerp(1.0, 1.12, seg(t, 23.6, 28)))
        rect(c, 150, 420, 780, 850, "8a5a3c", 16); rect(c, 190, 460, 700, 770, "d9bf94", 4)
        rect(c, 520, 560, 270, 290, "8a6a4a", 3); rect(c, 545, 585, 220, 240, "5c432f", 2)
        for p in ((650, 700), (700, 640), (610, 610), (720, 760), (590, 760)): line(c, [(655, 705), p], 7, "efe0bd")
        figure(c, 370, 1180, 1.25, "a5825a", mood="shock", walk=1.6, face=-1)
        ball(c, 760, 1120, 50, .6)
    else:  # সিঁড়িতে দুজন, বল গড়িয়ে আসে
        cam(c, 600, 1080, lerp(1.25, 1.0, ease(seg(t, 28, 31)))); alley(c, False, 0, True)
        rect(c, 330, 1330, 560, 90, "a87b86")
        figure(c, 490, 1420, 1.05, "2f9c95", mood="happy", arm=(90, -160))
        figure(c, 740, 1420, 1.15, "7c8a4a", True, "happy", face=-1, arm=(90, -170))
        u = ease(seg(t, 28.2, 30.2)); ball(c, lerp(-80, 300, u), 1440, 52, u * 14)
    c.restore()
    start, s = [x for x in TEXT if x[0] <= t][-1]
    tag(c, s, seg(t, start, start + .25))

def render(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); frame(cairo.Context(s), t); s.flush(); return s

def soundtrack(path):
    beds = [(0, T, "room", .03)]
    cues = [(.35, "ball", .8), (1.5, "glass", 1.0), (7.3, "breath", .6), (9.1, "creak", .7), (13.6, "door", .8),
            (15.6, "coin", .7), (17.0, "coins", .5), (20.2, "tap", .4), (22.2, "tap", .8), (23.7, "paper2", .7), (28.4, "ball", .4)]
    cues += [(a, "knock", .9) for a in (12.4, 12.8, 13.2)]
    cues += [(3.5 + .22 * i, "foot1" if i % 2 else "foot2", .7) for i in range(10)]
    cues += [(11.0 + .4 * i, "step", .5) for i in range(3)]
    nature.mix(path, T, beds, cues)

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if "--sheet" in sys.argv:
        times = [.7, 1.7, 5, 8, 10.4, 13, 14.6, 17, 21, 23, 26, 31.5]
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, 360 * 6, 640 * 2); c = cairo.Context(s)
        for i, tm in enumerate(times):
            c.save(); c.translate(360 * (i % 6), 640 * (i // 6)); c.scale(1/3, 1/3); c.set_source_surface(render(tm)); c.rectangle(0, 0, W, H); c.fill(); c.restore()
        s.write_to_png("out/sheet9.png"); sys.exit()
    if "--thumb" in sys.argv:
        render(17.0).write_to_png("out/thumb.png")
        sys.exit(subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "out/thumb.png", "-q:v", "3", os.path.join(HERE, "videos/009-window/thumb.jpg")]).returncode)
    soundtrack("out/a.wav")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "out/a.wav", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "out/video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)): p.stdin.write(bytes(render(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())

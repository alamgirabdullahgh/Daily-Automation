# স্টিক-ফিগার মঞ্চ (cairo): স্তরওয়ালা ব্যাকগ্রাউন্ড, বাহ্যরেখাসহ চরিত্র, বাংলা লেখা (PIL+raqm দিয়ে আকার)।
import math, random
import cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, GY = 1080, 1920, 30, 1390
OUT = (32, 26, 40)
FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):  # একটু বেশি গিয়ে ফিরে আসা
    x = clamp(x) - 1; return 1 + 2.7 * x ** 3 + 1.7 * x ** 2
def seg(t, a, b): return clamp((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def mix(a, b, k): return tuple(lerp(i, j, k) for i, j in zip(a, b))
def rgb(c, col, a=1.0): c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)

def circle(c, x, y, r, col, line=0, a=1.0):
    c.new_path(); c.arc(x, y, r, 0, 2 * math.pi); rgb(c, col, a)
    if line:
        c.fill_preserve(); rgb(c, OUT, a); c.set_line_width(line); c.stroke()
    else: c.fill()

def rrect(c, x, y, w, h, r, col, line=0, a=1.0, lcol=OUT):
    r = min(r, w / 2, h / 2); c.new_path()
    for cx, cy, s in ((x + w - r, y + r, -.5), (x + w - r, y + h - r, 0), (x + r, y + h - r, .5), (x + r, y + r, 1)):
        c.arc(cx, cy, r, s * math.pi, (s + .5) * math.pi)
    c.close_path(); rgb(c, col, a)
    if line:
        c.fill_preserve(); rgb(c, lcol, a); c.set_line_width(line); c.stroke()
    else: c.fill()

def poly(c, pts, col, line=0, a=1.0):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); rgb(c, col, a)
    if line:
        c.fill_preserve(); rgb(c, OUT); c.set_line_width(line); c.stroke()
    else: c.fill()

def stroke(c, pts, col, w, outline=9):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for color, width in ((OUT, w + outline), (col, w)) if outline else ((col, w),):
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        rgb(c, color); c.set_line_width(width); c.stroke()

def joint(a, b, l, side):
    # দুই হাড়: a থেকে b, প্রতিটি হাড় l; side দিকে ভাঁজ। ফেরত: (গিঁট, প্রান্ত)
    dx, dy = b[0] - a[0], b[1] - a[1]; D = clamp(math.hypot(dx, dy), 1, 2 * l - .5); ang = math.atan2(dy, dx)
    b = (a[0] + D * math.cos(ang), a[1] + D * math.sin(ang)); k = math.acos(D / (2 * l))
    js = [(a[0] + l * math.cos(ang + s * k), a[1] + l * math.sin(ang + s * k)) for s in (-1, 1)]
    return max(js, key=lambda p: p[0] * side[0] + p[1] * side[1]), b

# ভঙ্গি: পায়ের মাঝখান (0,0) ধরে, উচ্চতা ১ = ৪২০ পিক্সেল; face=+1 ডানে মুখ
STAND = dict(hip=(0, -172), neck=(2, -298), head=(4, -362), h0=(-42, -178), h1=(46, -178), f0=(-30, 0), f1=(30, 0))
def pose(base=STAND, **kw): p = dict(base); p.update(kw); return p
def blend(a, b, k): return {n: (lerp(a[n][0], b[n][0], k), lerp(a[n][1], b[n][1], k)) for n in a}

def walk(dist, face=1):
    # পা মাটিতে স্থির থাকে, হাত উল্টো দিকে দোলে
    step = 96; p = pose(); bob = 9 * abs(math.sin(math.pi * dist / step))
    for n in ("hip", "neck", "head"): p[n] = (p[n][0] + 6, p[n][1] - bob + 5)
    for k in (0, 1):
        u = (dist / (2 * step) + k * .5) % 1
        if u < .5: fx, fy = step / 2 - u * 2 * step, 0
        else: q = (u - .5) * 2; fx, fy = -step / 2 + step * ease(q), 38 * math.sin(math.pi * q)
        p[f"f{k}"] = (fx, -fy); p[f"h{k}"] = (-fx * .8, -180 - abs(fx) * .15)
    return p

def man(c, x, y, p, face=1, shirt=None, s=1.0, t=0.0, phase=0.0, skin=(250, 248, 242), shawl=False):
    br = 3.0 * math.sin(t * 2.4 + phase)  # শ্বাস
    P = {n: (x + face * v[0] * s, y + (v[1] + (br if n in ("neck", "head") else br * .6 if n[0] == "h" and n != "hip" else 0)) * s) for n, v in p.items()}
    shade = mix(skin, (120, 122, 150), .42); w = 27 * s; hip, neck = P["hip"], P["neck"]
    sh = (lerp(neck[0], hip[0], .14), lerp(neck[1], hip[1], .14))
    def leg(k, col, pants):
        kn, ft = joint(hip, P[f"f{k}"], 93 * s, (face, -.2))
        stroke(c, [hip, kn, ft, (ft[0] + face * 30 * s, ft[1])], col, w * .92)
        if pants: stroke(c, [hip, (lerp(hip[0], kn[0], .85), lerp(hip[1], kn[1], .85))], pants, w * 1.25)
    def arm(k, col, sleeve):
        el, hd = joint(sh, P[f"h{k}"], 76 * s, (-face, .5))
        stroke(c, [sh, el, hd], col, w * .82); circle(c, hd[0], hd[1], w * .52, col, 5)
        if sleeve: stroke(c, [sh, (lerp(sh[0], el[0], .7), lerp(sh[1], el[1], .7))], sleeve, w * 1.12)
    dark = mix(shirt, (20, 10, 30), .28) if shirt else None
    arm(0, shade, dark); leg(0, shade, dark)
    leg(1, skin, mix(shirt, (20, 10, 30), .12) if shirt else None)
    stroke(c, [hip, neck], shirt or skin, w * (1.75 if shirt else 1.05))
    stroke(c, [neck, P["head"]], skin, w * .7)
    hx, hy = P["head"]; r = 55 * s
    circle(c, hx, hy, r, skin, 6)
    c.new_path(); c.arc(hx, hy, r - 9, .1 * math.pi, .9 * math.pi); rgb(c, shade, .55); c.set_line_width(9); c.stroke()
    if shawl:  # বাবা: সাদা দাড়ি ও টুপি
        c.new_path(); c.arc(hx, hy - 5, r + 1, 1.08 * math.pi, 1.92 * math.pi); c.close_path(); rgb(c, (74, 112, 96)); c.fill_preserve(); rgb(c, OUT); c.set_line_width(5); c.stroke()
        poly(c, [(hx + face * 8, hy + 24 * s), (hx + face * 56 * s, hy + 18 * s), (hx + face * 30 * s, hy + 86 * s)], (214, 214, 224), 5)
    arm(1, skin, shirt)
    return P

_cache = {}
def text_surface(text, size, fill=(255, 255, 255), edge=OUT, width=10):
    key = (text, size, fill, edge, width)
    if key not in _cache:
        font = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        x0, y0, x1, y1 = font.getbbox(text, stroke_width=width)
        im = Image.new("RGBA", (int(x1 - x0) + 4, int(y1 - y0) + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 - x0, 2 - y0), text, font=font, fill=fill + (255,), stroke_width=width, stroke_fill=edge + (255,))
        r, g, b, a = im.convert("RGBa").split()  # আগে-গুণিত আলফা
        buf = bytearray(Image.merge("RGBa", (b, g, r, a)).tobytes())
        _cache[key] = (cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), buf, im.size)
    return _cache[key]

def text(c, s, x, y, size=64, k=1.0, **kw):
    if k <= 0: return
    surf, _, (w, h) = text_surface(s, size, **kw); z = .6 + .4 * back(k)
    c.save(); c.translate(x, y); c.scale(z, z); c.set_source_surface(surf, -w / 2, -h / 2); c.paint_with_alpha(clamp(k * 2)); c.restore()

# ---------- ব্যাকগ্রাউন্ড ----------
SKIES = {"morning": ((142, 196, 232), (255, 228, 190), (150, 176, 170), (112, 146, 118), (190, 150, 102)),
         "gold": ((246, 176, 108), (255, 224, 160), (196, 140, 104), (160, 108, 80), (188, 132, 82)),
         "storm": ((20, 24, 48), (74, 82, 112), (44, 52, 80), (30, 38, 60), (78, 70, 80)),
         "dawn": ((120, 120, 200), (255, 196, 170), (132, 124, 164), (96, 100, 130), (170, 128, 108))}
def sky_at(keys, t):
    # keys: [(সময়, নাম)]
    a = keys[0]
    for b in keys[1:]:
        if t < b[0]:
            k = ease(seg(t, a[0], b[0])); return [mix(i, j, k) for i, j in zip(SKIES[a[1]], SKIES[b[1]])]
        a = b
    return list(SKIES[a[1]])

def background(c, t, pal, dark):
    top, low, far, near, soil = pal
    g = cairo.LinearGradient(0, 0, 0, 1100)
    for o, col in ((0, top), (1, low)): g.add_color_stop_rgb(o, *[v / 255 for v in col])
    c.set_source(g); c.paint()
    sx, sy = 850, 250 + 260 * dark
    for r, a in ((190, .10), (130, .18), (92, .9)): circle(c, sx, sy, r, mix((255, 246, 214), (200, 210, 255), dark), a=a * (1 - .65 * dark))
    rnd = random.Random(4)
    for i in range(6):  # ভাসা মেঘ
        cx = (rnd.random() * 1500 + t * (10 + i * 3)) % 1500 - 200; cy = 120 + rnd.random() * 520
        col = mix((255, 255, 255), (38, 44, 70), dark)
        c.push_group()
        for dx, dy, r in ((0, 0, 46), (48, -18, 56), (104, 2, 42), (52, 14, 50)): circle(c, cx + dx, cy + dy, r, col)
        c.pop_group_to_source(); c.paint_with_alpha(.5 + .4 * dark)
    for base, amp, col, ph in ((880, 70, far, 0), (975, 55, near, 2.3)):  # পাহাড়
        poly(c, [(x, base + amp * math.sin(x / 170 + ph) + 22 * math.sin(x / 61 + ph)) for x in range(-40, 1141, 30)] + [(1140, GY), (-40, GY)], col)
    rnd = random.Random(11)
    for i in range(14):  # দূরের গাছ ও ঘর
        x = i * 82 + rnd.randint(-20, 20); y = 1100 + rnd.randint(-30, 30); col = mix(near, (20, 24, 30), .22)
        if i % 3 == 1:
            rrect(c, x - 38, y - 50, 76, 70, 4, col); poly(c, [(x - 52, y - 48), (x, y - 92), (x + 52, y - 48)], mix(col, (150, 70, 60), .35))
            rrect(c, x - 10, y - 28, 20, 24, 3, mix(col, (255, 214, 120), .25 + .6 * dark))
        else:
            rrect(c, x - 6, y - 30, 12, 60, 4, col)
            for dx, dy, r in ((0, -70, 40), (-28, -44, 30), (28, -44, 30)): circle(c, x + dx + 3 * math.sin(t * 1.3 + i), y + dy, r, col)
    rrect(c, -20, 1130, W + 40, GY - 1130 + 60, 0, soil)  # মাটি
    rnd = random.Random(7)
    for _ in range(260):
        x, y = rnd.random() * W, 1140 + rnd.random() ** .7 * 300
        rrect(c, x, y, 10 + (y - 1140) * .12, 4, 2, mix(soil, (40, 22, 20), .35), a=.6)
    for i in range(150):  # দুলন্ত ঘাস
        x = rnd.random() * W; y = 1134 + rnd.random() * 46; h = 18 + rnd.random() * 26
        stroke(c, [(x, y), (x + 5 * math.sin(t * 2 + x / 90), y - h)], mix(soil, (255, 226, 130), .45 - .25 * dark), 4, 0)
    rrect(c, -20, 1520, W + 40, 420, 0, mix(soil, (34, 16, 22), .55)); rrect(c, -20, 1512, W + 40, 18, 0, mix(soil, (255, 230, 170), .45 - .2 * dark))
    rnd = random.Random(3)
    for i in range(13):  # শিকড় ও নুড়ি
        x, y = i * 90 + rnd.randint(-20, 30), 1530; pts = [(x, y)]
        for _ in range(rnd.randint(3, 6)): x += rnd.randint(-34, 34); y += rnd.randint(34, 70); pts.append((x, y))
        stroke(c, pts, mix(soil, (255, 210, 150), .12), 6, 0)
        c.save(); c.translate(rnd.random() * W, 1590 + rnd.random() * 300); c.scale(1.6, 1); circle(c, 0, 0, 8 + rnd.random() * 14, mix(soil, (255, 220, 180), .08)); c.restore()

def motes(c, t, dark):
    rnd = random.Random(9)
    for i in range(34):
        x = (rnd.random() * W + 22 * math.sin(t * .7 + i)) % W; y = (rnd.random() * 1400 - t * (14 + i % 5 * 6)) % 1400 + 100
        circle(c, x, y, 3 + i % 3 * 1.5, (255, 244, 200), a=(.55 + .35 * math.sin(t * 3 + i)) * (1 - dark))

def rain(c, t, k):
    if k <= 0: return
    for i in range(int(230 * k)):
        x = (i * 137 - t * 300) % (W + 200) - 40; y = (i * 251 + t * 1900) % 1600
        stroke(c, [(x, y), (x - 9, y + 56)], (168, 198, 238), 3, 0)
        if i % 4 == 0:
            q = (t * 3 + i * .37) % 1; yy = 1200 + (i * 83) % 300
            c.save(); c.translate((i * 191) % W, yy); c.scale(1, .3); c.new_path(); c.arc(0, 0, 5 + 26 * q, 0, 2 * math.pi); rgb(c, (190, 214, 245), .6 * (1 - q)); c.set_line_width(4); c.stroke(); c.restore()

def shadow(c, x, y, rx, a=.28):
    c.save(); c.translate(x, y); c.scale(1, .2); circle(c, 0, 0, rx, (20, 10, 20), a=a); c.restore()

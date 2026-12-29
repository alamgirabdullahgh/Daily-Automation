# ভিডিও ৩: দুই ভাই, একই বেতন। একটাই মঞ্চ: কাটা-খোলা দোতলা বাড়ি, সময়ের ক্রমে; যা ঘটে তার ফল পর্দায় থেকে যায়। ইঞ্জিন toon.py, শব্দ nature.py।
import math, os, subprocess, sys
import cairo
from PIL import Image
import nature
from toon import *

HERE = os.path.dirname(os.path.abspath(__file__))
TOTAL = 35.0  # দৃশ্যের ঘড়ি
# ধীর অংশ ছোট করা (yt-retention): (দৃশ্য-সময়ের শুরু, শেষ, পর্দায় কত সেকেন্ড)
WARP = [(0, 9.4, 9.4), (9.4, 13.6, 3.0), (13.6, 16.5, 2.9), (16.5, 18.6, 1.3), (18.6, 23.6, 4.6), (23.6, 27.0, 2.8), (27.0, TOTAL, TOTAL - 27.0)]
LENGTH = sum(d for _, _, d in WARP)
def scene_time(o):
    for a, b, d in WARP:
        if o < d: return a + o / d * (b - a)
        o -= d
    return TOTAL
def out_time(t):
    o = 0
    for a, b, d in WARP:
        if t <= b: return o + (t - a) / (b - a) * d
        o += d
    return LENGTH
RED, BLUE, GREEN = (228, 82, 60), (66, 138, 216), (112, 176, 110)
UF, LF = 1040, 1480          # ওপরতলা ও নিচতলার মেঝে (পা এখানে)
AX, SX, DX, JX = 350, 700, 300, 960   # আরমান, সামি (নিজ ঘরে), বাবা, সামির জার
AD, SD = 670, 825             # নিচতলায় দুই ভাই
BS, DS = .8, .8
PAYDAY = [1.0, 6.0] + [9.6 + i * .38 for i in range(10)]          # ১২ মাস
BUY = [(3.5, "phone"), (7.0, "tv"), (10.0, "shoes"), (10.8, "box"), (11.6, "phones"), (12.4, "box2")]
SPOT = {"phone": (105, UF), "tv": (185, UF - 92), "shoes": (235, UF), "box": (110, UF - 66), "phones": (205, UF - 186), "box2": (105, UF - 134)}
SAVE = [3.8, 4.2, 4.6, 7.0, 7.4, 7.8] + [9.75 + i * .2 for i in range(19)]
FLY = [24.0 + i * .11 for i in range(30)]  # জার থেকে চিকিৎসায়
STAIR0, STAIR1 = (505, LF), (770, 1062)    # সিঁড়ির নিচ ও ওপর

def coin(c, x, y, r=17):
    circle(c, x, y, r, (255, 204, 70), 4); circle(c, x, y, r * .55, (255, 226, 130))

def envelope(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -46, -30, 92, 60, 8, (120, 190, 120), 6)
    stroke(c, [(-40, -24), (0, 4), (40, -24)], (70, 130, 80), 5, 0)
    c.restore(); text(c, "$", x, y + 8 * s, max(1, int(36 * s)), fill=(255, 255, 255), width=4)

def item(c, kind, x, y):
    if kind in ("phone", "phones"):
        for i in range(1 if kind == "phone" else 2):
            rrect(c, x - 30 + i * 36, y - 90 + i * 14, 52, 92, 12, (40, 44, 62), 6); rrect(c, x - 22 + i * 36, y - 80 + i * 14, 36, 66, 4, (130, 216, 255))
    elif kind == "tv":
        rrect(c, x - 100, y - 135, 200, 125, 12, (44, 40, 56), 7); rrect(c, x - 86, y - 122, 172, 98, 4, (120, 190, 232))
        poly(c, [(x - 70, y - 32), (x - 20, y - 90), (x + 14, y - 56), (x + 38, y - 78), (x + 72, y - 32)], (96, 160, 110)); rrect(c, x - 40, y - 12, 80, 12, 4, (44, 40, 56), 5)
    elif kind == "shoes":
        for dx in (-34, 34): poly(c, [(x + dx - 32, y), (x + dx - 30, y - 40), (x + dx - 2, y - 40), (x + dx + 6, y - 22), (x + dx + 34, y - 16), (x + dx + 34, y)], (236, 90, 140), 6)
    else:
        col = (214, 168, 108) if kind == "box" else (150, 112, 190)
        rrect(c, x - 55, y - 90, 110, 90, 8, col, 6); rrect(c, x - 9, y - 90, 18, 90, 0, (240, 220, 120))

def jar(c, x, y, n, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt)
    rrect(c, -82, -262, 164, 262, 34, (214, 240, 255), a=.28)
    for i in range(n):
        coin(c, -48 + (i % 4) * 32 + (8 if (i // 4) % 2 else -4), -22 - (i // 4) * 30, 19)
    rrect(c, -82, -262, 164, 262, 34, (214, 240, 255), 8, a=.0)
    c.new_path()
    rrect(c, -82, -262, 164, 262, 34, (255, 255, 255), a=.08)
    for dx, a in ((-62, .75), (-46, .4)): stroke(c, [(dx, -228), (dx, -50)], (255, 255, 255), 6 * a, 0)
    stroke(c, [(-82, -228), (-82, -34), (-50, 0), (50, 0), (82, -34), (82, -228)], (236, 248, 255), 8, 7)
    rrect(c, -68, -296, 136, 40, 10, (176, 112, 72), 7)
    c.restore()

def meter(c, k, filled, t):
    if k <= 0: return
    x, y, w = W / 2, 420, 560; z = back(k)
    c.save(); c.translate(x, y); c.scale(z, z)
    rrect(c, -w / 2 - 24, -112, w + 48, 214, 34, (38, 30, 48), 8, a=.92)
    rrect(c, -w / 2, 4, w, 66, 33, (80, 66, 92), 6)
    if filled > 0: rrect(c, -w / 2 + 6, 10, max(54, (w - 12) * filled), 54, 27, mix((255, 186, 60), GREEN, ease(seg(filled, .8, 1))))
    c.restore()
    text(c, "HOSPITAL BILL  $2,000" if filled < 1 else "BILL PAID", x, y - 52 * z, 54, k)

def arm_up(p, k, dx=62, dy=-300): return blend(p, pose(p, h0=(dx - 26, dy), h1=(dx, dy)), k)
HOLD = dict(h0=(30, -250), h1=(66, -250))

def go(t, a, b, x0, x1, y):
    # হেঁটে x0 থেকে x1
    x = lerp(x0, x1, seg(t, a, b)); return x, y, (1 if x1 >= x0 else -1), walk(abs(x - x0) / BS)

def down(t, a, b, end):
    # সিঁড়ি বেয়ে নামা, তারপর মেঝেতে নিজের জায়গায় যাওয়া
    mid = a + (b - a) * .7
    if t < mid:
        k = seg(t, a, mid); return lerp(STAIR1[0], STAIR0[0], k), lerp(STAIR1[1], STAIR0[1], k), -1, walk(k * 480)
    return go(t, mid, b, STAIR0[0], end, LF)

def arman(t):
    if t < 1.0: x, y, f, p = go(t, 0, 1.0, 110, AX, UF); return x, y, f, pose(p, **HOLD)
    if 16.0 <= t < 16.7: return go(t, 16.0, 16.7, AX, STAIR1[0], UF)
    if 16.7 <= t < 18.6: return down(t, 16.7, 18.6, AD)
    x, y, face, p = AX, UF, 1, pose()
    if t >= 18.6: x, y, face = AD, LF, -1
    for at in PAYDAY[:2]:  # বেতনের খাম হাতে
        k = ease(seg(t, at - .3, at)) - ease(seg(t, at + 1.4, at + 1.8)); p = blend(p, pose(**HOLD), k)
    if 3.0 < t < 5.6 or 6.7 < t < 7.7: face = -1; p = blend(p, pose(h0=(40, -230), h1=(80, -240), neck=(14, -296), head=(20, -358)), ease(seg(t, 3.1, 3.5)))
    if 7.9 <= t < 9.4:  # সামিকে দেখে হাসি
        b = abs(math.sin(t * 16)) * 12; face = 1; p = pose(neck=(-16, -296 - b), head=(-28, -356 - b), h0=(-20, -200), h1=(120, -268))
    if 9.4 <= t < 13.6: face = -1; q = abs(math.sin(t * 8)); p = pose(h0=(30, -210 - 90 * q), h1=(70, -300 + 90 * q), head=(8, -362 - 8 * q))
    if 15.4 <= t < 16.0: p = pose(neck=(16, -292), head=(30, -338), h0=(0, -190), h1=(70, -200))  # নিচে তাকানো
    if 18.6 <= t < 21.0:  # খালি মানিব্যাগ
        q = 10 * math.sin(t * 22); p = pose(neck=(14, -292), head=(22, -350), h0=(80, -262 + q), h1=(118, -262 + q))
    if 21.0 <= t < 23.6:  # ফোনে ব্যালান্স দেখা
        p = arm_up(pose(head=(10, -360)), ease(seg(t, 21.0, 21.4)) - ease(seg(t, 22.9, 23.5)), 76, -398)
    if t >= 23.6:
        p = pose(neck=(20, -286), head=(40, -334), h0=(6, -176), h1=(34, -174))
        if t >= 30.6:  # নিজের ছোট জারে প্রথম কয়েন
            k = ease(seg(t, 30.8, 31.6))
            p = blend(p, pose(hip=(0, -150), neck=(36, -262), head=(58, -318), h0=(20, -170), h1=(128, -168), f0=(-36, 0), f1=(40, 0)), k)
    return x, y, face, p

def sami(t):
    if t < 1.0: x, y, f, p = go(t, 0, 1.0, 970, SX, UF); return x, y, f, pose(p, **HOLD)
    carry = dict(h0=(52, -170), h1=(92, -170))
    if 16.0 <= t < 16.5: return go(t, 16.0, 16.5, SX, JX - 90, UF)
    if 16.5 <= t < 17.1: x, y, f, p = go(t, 16.5, 17.1, JX - 90, STAIR1[0], UF); return x, y, f, pose(p, **carry)
    if 17.1 <= t < 19.6: x, y, f, p = down(t, 17.1, 19.6, SD); return x, y, f, pose(p, **carry)
    x, y, face, p = SX, UF, -1, pose()
    for at in PAYDAY[:2]:
        k = ease(seg(t, at - .3, at)) - ease(seg(t, at + 1.0, at + 1.4)); p = blend(p, pose(**HOLD), k)
    if 3.4 < t < 5.2 or 6.8 < t < 8.2 or 9.6 < t < 13.6:  # জারে রাখা
        face = 1; q = ease((math.sin((t - 3.8) * 2 * math.pi / (.4 if t < 9.4 else .2)) + 1) / 2)
        p = pose(neck=(24, -292), head=(40, -352), h1=(118, -255 - 45 * q), h0=(10, -180))
    if 15.4 <= t < 16.0: p = pose(neck=(16, -296), head=(28, -348), h1=(60, -280))
    if t >= 19.6:
        x, y, face = SD, LF, -1; p = pose(**carry)
        if t >= 22.6:  # জার নামিয়ে ঢালা
            face = 1; p = pose(hip=(-8, -164), neck=(26, -286), head=(40, -346), h0=(96, -176), h1=(128, -200), f0=(-52, 0), f1=(30, 0))
        if t >= 27.6: face, p = -1, pose()
        if t >= 29.2: p = blend(pose(), pose(neck=(20, -294), head=(32, -354), h0=(92, -262), h1=(128, -236)), ease(seg(t, 29.2, 29.9)))
    return x, y, face, p

LIE = dict(hip=(-6, -34), neck=(-128, -48), head=(-192, -58), h0=(-66, -12), h1=(-30, -44), f0=(150, -12), f1=(160, -30))
def dad(t):
    p = pose(neck=(10, -292), head=(18, -354), h1=(78, -176), h0=(-34, -180)); cane = True
    if t < 2.4: w = math.sin(t * 7) * 18; p = pose(p, h0=(-96 - w, -318))
    cough = max(0, math.sin((t - 14.2) * 14)) if 14.2 < t < 15.0 else 0
    if cough: p = blend(p, pose(p, neck=(46, -270), head=(72, -314), h0=(52, -288)), cough)
    fall = seg(t, 15.0, 15.55)
    if fall > 0: p = blend(p, LIE, fall ** 2); cane = False
    rise = back(seg(t, 28.0, 29.0))
    if t >= 28.0:
        p = blend(LIE, pose(h0=(-92, -250), h1=(120, -250)), rise)
        if t > 29.3: p = blend(p, pose(h0=(-60, -200), h1=(98, -262), head=(18, -360)), ease(seg(t, 29.3, 30.0)))
    return p, cane, fall

def house(c, t, dark):
    # কাটা-খোলা দোতলা বাড়ি: সামনের দেয়াল নেই, সবাই ছাদের নিচে
    night = lambda col: mix(col, mix(col, (30, 26, 60), .55), dark)
    poly(c, [(0, 655), (540, 510), (1080, 655)], night((178, 82, 66)), 9)
    rrect(c, 30, 645, 1020, LF + 26 - 645, 10, night((150, 102, 72)), 9)
    for x0, x1, y0, y1, col in ((52, 534, 665, UF, (244, 196, 170)), (546, 1028, 665, UF, (176, 206, 232)), (52, 1028, UF + 34, LF, (236, 214, 168))):
        rrect(c, x0, y0, x1 - x0, y1 - y0, 4, night(col), 5)
        rrect(c, x0, y1 - 22, x1 - x0, 22, 2, night((184, 130, 90)))
    for x, y in ((390, 715), (590, 715), (70, 1125)):  # জানালা
        rrect(c, x, y, 108, 100, 8, mix((150, 204, 236), (32, 38, 74), dark), 8)
        stroke(c, [(x + 54, y + 6), (x + 54, y + 94)], (112, 78, 60), 7, 0); stroke(c, [(x + 6, y + 50), (x + 102, y + 50)], (112, 78, 60), 7, 0)
    for x in range(88, 1010, 46):  # ওপরতলার দেয়ালের ডোরা
        if abs(x - 540) > 16: rrect(c, x - 6, 670, 12, UF - 697, 4, (255, 255, 255), a=.16 - .08 * dark)
    for row, y in enumerate(range(UF + 60, LF - 30, 42)):  # নিচতলার ইটের নকশা
        stroke(c, [(60, y), (1020, y)], night((206, 176, 128)), 3, 0)
        for x in range(90 + 45 * (row % 2), 1010, 90): stroke(c, [(x, y - 42 if row else y - 26), (x, y)], night((206, 176, 128)), 3, 0)
    for x, floor in ((130, UF), (950, UF), (330, LF)):  # বাতির আলো
        top = 735 if floor == UF else UF + 100
        poly(c, [(x - 34, top), (x + 34, top), (x + 120, floor - 22), (x - 120, floor - 22)], (255, 214, 140), a=.14 + .1 * dark)
    stroke(c, [(330, UF + 36), (330, UF + 70)], OUT, 4, 0); poly(c, [(306, UF + 70), (354, UF + 70), (372, UF + 100), (288, UF + 100)], (244, 180, 90), 6)
    for x in (130, 950):  # ঘরের বাতি
        circle(c, x, 750, 90, (255, 204, 120), a=.14 * dark)
        stroke(c, [(x, 668), (x, 705)], OUT, 4, 0); poly(c, [(x - 24, 705), (x + 24, 705), (x + 42, 735), (x - 42, 735)], (244, 180, 90), 6)
    for i in range(11):  # সিঁড়ি
        x = lerp(STAIR0[0], STAIR1[0], i / 11); y = lerp(LF, STAIR1[1], (i + 1) / 11)
        rrect(c, x - 14, y, 56, 18, 4, night((170, 118, 82)), 4)
    stroke(c, [(STAIR0[0] + 10, LF - 120), (STAIR1[0] + 10, STAIR1[1] - 4)], night((120, 80, 58)), 8, 5)
    rrect(c, 930, 1130, 94, LF - 1130, 10, night((140, 92, 66)), 7); circle(c, 948, 1320, 9, (255, 214, 90), 4)  # সদর দরজা
    rrect(c, DX - 200, LF - 34, 370, 34, 10, night((150, 84, 92)), 5); rrect(c, DX - 215, LF - 76, 90, 46, 20, (238, 232, 214), 5)  # বিছানা

def doctor(c, t):
    a = ease(seg(t, 16.6, 17.0)) - ease(seg(t, 29.5, 30.0))
    if a <= 0: return
    k = seg(t, 16.6, 18.4); x = lerp(975, 455, k)
    p = walk(k * 600) if k < 1 else pose(neck=(18, -290), head=(30, -350), h1=(112, -190))
    c.push_group()
    P = man(c, x, LF, p, -1, (70, 178, 170), DS, t, 3.0)
    nx, ny = lerp(P["neck"][0], P["hip"][0], .45), lerp(P["neck"][1], P["hip"][1], .45)
    rrect(c, nx - 6, ny - 18, 12, 36, 2, (230, 66, 66)); rrect(c, nx - 18, ny - 6, 36, 12, 2, (230, 66, 66))
    hx, hy = P["h1"]; rrect(c, hx - 30, hy, 60, 46, 10, (58, 48, 62), 6); rrect(c, hx - 5, hy + 10, 10, 26, 2, (240, 240, 244)); rrect(c, hx - 13, hy + 18, 26, 10, 2, (240, 240, 244))
    c.pop_group_to_source(); c.paint_with_alpha(clamp(a))

def scene(c, t):
    dark = ease(seg(t, 13.6, 15.0)) - ease(seg(t, 27.4, 29.4))
    pal = sky_at([(0, "morning"), (8.5, "morning"), (12.6, "gold"), (13.6, "gold"), (15.0, "storm"), (27.4, "storm"), (29.6, "dawn")], t)
    z = 1 + .03 * (ease(seg(t, 14.6, 18.0)) - ease(seg(t, 29.6, 31.6)))
    shake = 9 * math.sin(t * 90) * (1 - seg(t, 15.55, 15.95)) if t >= 15.55 else 0
    c.save(); c.translate(W / 2, 1150 + shake); c.scale(z, z); c.translate(-W / 2, -1150)
    background(c, t, pal, dark)
    house(c, t, dark)

    p, cane, fall = dad(t)
    shadow(c, DX, LF, 100)
    if cane: stroke(c, [(DX + 76, LF - 168), (DX + 100, LF)], (150, 100, 66), 14)
    elif t < 28: stroke(c, [(DX + 110, LF - 4), (DX + 250, LF - 2)], (150, 100, 66), 14)
    man(c, DX, LF, p, 1, (150, 140, 160), DS, t, 2.0, shawl=True)
    if fall > 0 and t < 28: rrect(c, DX - 120, LF - 60, 250, 60, 30, (92, 130, 100), 5, a=ease(seg(t, 15.6, 16.2)))
    doctor(c, t)

    # আরমানের কেনা জিনিস: নিজের ঘরের দরজার দিক থেকে ঢোকে
    for at, kind in BUY:
        if t >= at:
            x, y = SPOT[kind]; k = ease(seg(t, at, at + .35))
            c.save(); c.translate(lerp(60, x, k), y); c.scale(.74, .74); item(c, kind, 0, 0); c.restore()

    ax, ay, af, ap = arman(t); sx, sy, sf, sp = sami(t)
    shadow(c, ax, ay, 70); A = man(c, ax, ay, ap, af, RED, BS, t, 0)
    shadow(c, sx, sy, 70); S = man(c, sx, sy, sp, sf, BLUE, BS, t, 1.4)

    # সামির জার: ঘরে, তারপর হাতে করে নিচে, তারপর মেঝেতে রেখে ঢালা
    n = sum(t >= s + .2 for s in SAVE); n = max(0, n - sum(t >= f for f in FLY))
    tilt = -.75 * (ease(seg(t, 23.6, 24.0)) - ease(seg(t, 27.4, 27.9)))
    if t < 16.5: jx, jy = JX - 30, UF
    elif t < 22.6: jx, jy = S["h1"][0] - sf * 12, S["h1"][1] + 105
    else: jx, jy = SD + 135, LF
    c.save(); c.translate(jx, jy); c.scale(.66, .66); jar(c, 0, 0, n, tilt); c.restore()

    for i, at in enumerate(PAYDAY):  # বেতনের খাম
        on = t < at + 1.4 if i == 0 else at - .1 <= t < at + (.26 if i > 1 else 1.2)
        if on:
            for P in (A, S): envelope(c, P["h1"][0], P["h1"][1] - 24, .9)
    for s in SAVE:  # কয়েন হাত থেকে জারে
        if s <= t < s + .2:
            k = seg(t, s, s + .2); hx, hy = S["h1"]
            coin(c, lerp(hx, JX - 30, k), lerp(hy, UF - 200, k) - 40 * math.sin(math.pi * k), 14)
    if 18.6 <= t < 21.0:
        hx, hy = A["h1"]; poly(c, [(hx + 30, hy - 8), (hx - 46, hy - 26), (hx - 56, hy + 26), (hx + 18, hy + 42)], (124, 80, 56), 6)
        for i in range(3):  # শুধু ধুলো পড়ে
            q = (t * 1.4 + i / 3) % 1; circle(c, hx - 14 + 18 * math.sin(i * 3 + q * 5), hy + 40 + 120 * q, 9 - 6 * q, (150, 130, 110), a=1 - q)
    if 21.0 <= t < 23.5:
        hx, hy = A["h1"]; rrect(c, hx - 22, hy - 58, 42, 68, 10, (40, 44, 62), 6); rrect(c, hx - 15, hy - 50, 28, 48, 4, (130, 216, 255))
    meter(c, seg(t, 17.8, 18.3) - seg(t, 29.4, 29.8), sum(t >= f + .7 for f in FLY) / len(FLY), t)
    for f in FLY:
        if f <= t < f + .7:
            k = ease(seg(t, f, f + .7)); x1 = 290 + 500 * (f - FLY[0]) / (FLY[-1] - FLY[0])
            coin(c, lerp(SD + 40, x1, k), lerp(LF - 150, 460, k) - 120 * math.sin(math.pi * k), 21)
    if t >= 30.4:  # আরমানের নতুন ছোট জার
        jx2 = AD - 125; k = back(seg(t, 30.4, 30.9)); c.save(); c.translate(jx2, LF); c.scale(.45 * k, .45 * k); jar(c, 0, 0, 1 if t >= 32.1 else 0); c.restore()
        if 31.5 <= t < 32.1:
            q = seg(t, 31.5, 32.1); hx, hy = A["h1"]; coin(c, lerp(hx, jx2, q), lerp(hy, LF - 40, q * q), 18)
    if t >= 29.4:  # ভালোবাসা
        for i in range(5):
            q = seg(t, 29.4 + i * .35, 31.4 + i * .35)
            if 0 < q < 1:
                x, y, r = 380 + 50 * math.sin(q * 6 + i), 1270 - 250 * q, 17
                c.save(); c.translate(x, y)
                circle(c, -r * .8, 0, r, (240, 92, 112), a=1 - q); circle(c, r * .8, 0, r, (240, 92, 112), a=1 - q)
                poly(c, [(-r * 1.65, r * .35), (r * 1.65, r * .35), (0, r * 2)], (240, 92, 112), a=1 - q); c.restore()
    motes(c, t, dark)

    m = sum(t >= a for a in PAYDAY)
    if 3.0 <= t < 15.4:  # কে কী করে, আর হাতে কত জমল
        for label, x, col in (("SPENDS  $0", AX - 40, (190, 60, 50)), (f"SAVES  ${200 * m:,}", SX + 70, (50, 140, 80))):
            rrect(c, x - 125, 684, 250, 58, 20, col, 6); text(c, label, x, 713, 38, width=4)
    for name, x, y, col in (("ARMAN", ax, ay, RED), ("SAMI", sx, sy, BLUE)):
        rrect(c, x - 66, y + 4, 132, 46, 14, col, 5); text(c, name, x, y + 27, 32, width=4)
    if 17.0 <= t < 18.8: text(c, "DOCTOR", lerp(975, 455, seg(t, 16.6, 18.4)), LF - 385, 44, seg(t, 17.0, 17.3))
    if .9 <= t < 2.9: text(c, "DAD", DX, LF - 375, 52, seg(t, .9, 1.2))
    if 7.9 <= t < 9.4: text(c, "HA HA!", AX + 40, 625, 70, seg(t, 7.9, 8.2), fill=(255, 220, 90))
    if 18.9 <= t < 21.0: text(c, "EMPTY!", AD - 30, 1085, 70, seg(t, 18.9, 19.2), fill=(255, 130, 110))
    if 21.6 <= t < 23.4: text(c, "NOT ENOUGH", AD - 50, 1085, 58, seg(t, 21.6, 21.9), fill=(255, 130, 110))
    if 32.1 <= t: text(c, "DAY ONE", AD - 110, 1095, 56, seg(t, 32.1, 32.4), fill=(160, 236, 150))
    c.restore()

    # ওপরের শিরোনাম (ক্যামেরার বাইরে)
    if t < 3.0:  # হুক (yt-script-এর স্কোরারে বাছা)
        for i, (line, col) in enumerate((("SAME PAY.", (255, 255, 255)), ("1 YEAR LATER, ONLY 1", (255, 224, 120)), ("CAN SAVE DAD. WHY?", (255, 224, 120)))):
            text(c, line, W / 2, 230 + i * 112, 82, seg(t, i * .2, i * .2 + .25) + (.4 if i == 0 else 0), fill=col)
    m = sum(t >= a for a in PAYDAY)
    if 3.0 <= t < 13.8 and m: text(c, f"MONTH {m}", W / 2, 320, 92, seg(t, PAYDAY[m - 1], PAYDAY[m - 1] + .2) + .5, fill=(255, 224, 120))
    if 15.6 <= t < 18.4: text(c, "DAD IS SICK", W / 2, 250, 96, seg(t, 15.6, 15.9), fill=(255, 150, 130))
    if t >= 32.3:
        text(c, "SAME SALARY", W / 2, 300, 100, seg(t, 32.3, 32.6))
        text(c, "DIFFERENT HABIT", W / 2, 440, 100, seg(t, 32.7, 33.0), fill=(255, 224, 120))
    if t >= 33.3: text(c, "WHICH ONE ARE YOU?", W / 2, 580, 76, seg(t, 33.3, 33.6), fill=(160, 236, 150))  # একটাই ডাক; শুরুতে ফিরে যায়

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); scene(c, t); s.flush()
    return s

def image(t): return Image.frombuffer("RGBA", (W, H), bytes(frame(t).get_data()), "raw", "BGRA", 0, 1).convert("RGB")

def soundtrack(path):
    # সব শব্দ পর্দার ঘটনার মুহূর্তে (একই সময়সূচি থেকে)
    cues = [(at, "bag", .5) for at in PAYDAY]
    cues += [(at + .33, "cane", .3) for at, _ in BUY]
    cues += [(s + .18, "coin", .45 if s < 9 else .22) for s in SAVE]
    cues += [(3.55, "paper2", .4), (7.95, "laugh", .6), (14.2, "cough1", .6), (14.65, "cough2", .7), (15.55, "cane", 1.0), (15.57, "bag", .7),
             (16.4, "gasp", .55), (18.7, "wallet", .8), (19.6, "wallet", .6), (21.1, "paper1", .3), (16.05, "foot1", .4), (16.35, "foot2", .4), (16.8, "foot1", .45), (17.15, "foot2", .45), (17.5, "foot1", .45), (17.85, "foot2", .4), (18.2, "foot1", .4), (18.55, "foot2", .4), (18.9, "foot1", .35), (19.25, "foot2", .35), (22.65, "bag", .35),
             (23.9, "coins", .8), (25.3, "coins", .7), (26.6, "coins", .6), (28.1, "breath", .7), (30.45, "bag", .4), (32.08, "coin", .8)]
    cues += [(f + .68, "coin", .2) for f in FLY[::3]]
    beds = [(0, 13.6, "room", .006), (13.6, 27.8, "room", .012), (27.6, TOTAL, "room", .006)]
    nature.mix(path, LENGTH, [(out_time(a), out_time(b), n, v) for a, b, n, v in beds], [(out_time(at), n, v) for at, n, v in cues])

if __name__ == "__main__":
    folder = os.path.join(HERE, "videos", "003-brothers"); os.makedirs("out", exist_ok=True)
    if "--sheet" not in sys.argv:
        soundtrack("out/a.wav")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", "out/a.wav", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-af", "volume=10dB,alimiter=limit=0.85:level=false", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/video.mp4"], stdin=subprocess.PIPE)
        for k in range(round(LENGTH * FPS)): ff.stdin.write(bytes(frame(scene_time(k / FPS)).get_data()))
        ff.stdin.close(); assert ff.wait() == 0
        if not os.path.exists(os.path.join(folder, "thumb.jpg")):
            th = image(24.6).crop((0, 932, 1080, 1540)).resize((1280, 720))
            s = text_surface("SAME SALARY?", 120, fill=(255, 224, 120))
            d = Image.frombuffer("RGBa", s[2], bytes(s[1]), "raw", "BGRa", 0, 1).convert("RGBA")
            th.paste(d, ((1280 - d.width) // 2, 30), d); th.save(os.path.join(folder, "thumb.jpg"), quality=90)
    times = [1.5, 33.9, 4.0, 8.3, 12.8, 15.8, 17.6, 19.8, 22.0, 25.5, 29.6, 31.8, 33.5]
    sheet = Image.new("RGB", (7 * 360, 2 * 640))
    for i, t in enumerate(times): sheet.paste(image(t).resize((360, 640)), (i % 7 * 360, i // 7 * 640))
    sheet.save("out/sheet.jpg", quality=88)

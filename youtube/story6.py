# ভিডিও ৬: One Plank A Day (অজুহাত বনাম অভ্যাস)। চালানো: python3 youtube/story6.py [--sheet|--thumb]
import math, os, random, subprocess, sys
import cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nature
W, H, FPS, T = 1080, 1920, 30, 31.0
TOP, BOT, L, R = 800, 1500, 330, 810          # লেনের মেঝে ও ফাঁকের দুই ধার
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lerp(a, b, t): return a + (b - a) * t
def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def key(t, ks):
    if t <= ks[0][0]: return ks[0][1:]
    for (a, *p), (b, *q) in zip(ks, ks[1:]):
        if t <= b: return [lerp(u, v, seg(t, a, b)) for u, v in zip(p, q)]
    return ks[-1][1:]
def col(c, h, a=1.0): c.set_source_rgba(*rgb(h), a)
def line(c, pts, w, h, a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(w); col(c, h, a)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()
def disc(c, x, y, r, h, a=1.0): col(c, h, a); c.arc(x, y, r, 0, 7); c.fill()
def glow(c, x, y, r, h, a=.5):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *rgb(h), a); g.add_color_stop_rgba(1, *rgb(h), 0)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()
def box(c, x, y, w, h, color, r=6):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -1.57), (x + w - r, y + h - r, 0), (x + r, y + h - r, 1.57), (x + r, y + r, 3.14)):
        c.arc(cx, cy, r, a, a + 1.57)
    c.close_path(); col(c, color); c.fill_preserve(); col(c, "05070f", .8); c.set_line_width(3); c.stroke()
def text(c, s, x, y, size, color="ffffff", outline=8):
    c.select_font_face("DejaVu Sans", 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(x - e.width / 2 - e.x_bearing, y); c.text_path(s)
    col(c, "05070f"); c.set_line_width(outline); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); col(c, color); c.fill()

def joint(a, b, l1, l2, side):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - .1))
    ang = math.atan2(dy, dx); x = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    k = (a[0] + l1 * math.cos(ang + side * x), a[1] + l1 * math.sin(ang + side * x))
    return k, (a[0] + d * math.cos(ang), a[1] + d * math.sin(ang))
def limb(c, a, k, b, w, fill):
    line(c, [a, k, b], w + 10, "05070f"); line(c, [a, k, b], w, fill); disc(c, *b, w * .62, fill)
def man(c, x, y, kind, face=1, mood="calm", hip=92, lean=.05, feet=None, hands=None, s=1.0):
    """x,y = পায়ের নিচের মাটি। feet/hands: নিতম্ব-কেন্দ্র x ও মাটি y থেকে (সামনে, ওপরে)"""
    c.save(); c.translate(x, y); c.scale(face * s, s)
    body, dark = ("f4f6ff", "b9c0d8") if kind == "habit" else ("aeb6c9", "7d859b")
    hp = (0, -hip); sh = (hp[0] + math.sin(lean) * 82, hp[1] - math.cos(lean) * 82); hd = (sh[0] + math.sin(lean) * 45, sh[1] - math.cos(lean) * 45)
    feet = feet or ((24, 0), (-24, 0)); hands = hands or ((34, 78), (-30, 78))
    for i, col_ in ((1, dark), (0, body)):
        fx, fy = feet[i]; k, e = joint(hp, (fx, -fy), 50, 50, -1); limb(c, hp, k, e, 20, col_)
        hx, hy = hands[i]; k, e = joint(sh, (hx, -hy), 45, 45, 1); limb(c, sh, k, e, 17, col_)
        if i == 1: line(c, [hp, sh], 40, "05070f"); line(c, [hp, sh], 30, body)
    disc(c, *hd, 45, "05070f"); disc(c, *hd, 40, body)
    ex, ey = hd[0] + 10, hd[1] - 2
    for dx in (0, 21):
        if mood == "sleep": line(c, [(ex + dx - 6, ey), (ex + dx + 6, ey)], 4, "10142a")
        else: disc(c, ex + dx, ey, 8 if mood == "fear" else 5.5, "10142a")
    my = hd[1] + 18
    if mood == "fear": disc(c, ex + 9, my + 2, 8, "10142a")
    elif mood in ("happy", "smug"): c.set_line_width(4); col(c, "10142a"); c.arc(ex + 9, my - 7, 12, .5, 2.6); c.stroke()
    elif mood == "sad": c.set_line_width(4); col(c, "10142a"); c.arc(ex + 9, my + 9, 11, 3.7, 5.7); c.stroke()
    else: line(c, [(ex + 1, my), (ex + 17, my)], 4, "10142a")
    if mood == "strain":
        line(c, [(ex - 8, ey - 17), (ex + 5, ey - 11)], 4, "10142a"); line(c, [(ex + 29, ey - 17), (ex + 16, ey - 11)], 4, "10142a")
    if kind == "habit":
        line(c, [(hd[0] - 39, hd[1] - 16), (hd[0] + 39, hd[1] - 20)], 13, "e8364f")
        line(c, [(hd[0] - 38, hd[1] - 16), (hd[0] - 72, hd[1] - 8 + 6 * math.sin(c_time * 7))], 9, "e8364f")
    else:
        c.arc(hd[0], hd[1] - 8, 41, math.pi, 2 * math.pi); col(c, "3f7ad6"); c.fill(); line(c, [(hd[0], hd[1] - 12), (hd[0] + 60, hd[1] - 12)], 11, "3f7ad6")
    c.restore()

def plank(c, x, y, ang=0.0, w=74):
    c.save(); c.translate(x, y); c.rotate(ang); box(c, -w / 2, 0, w, 22, "c98a4b", 5); line(c, [(-w / 3, 9), (w / 3, 11)], 2, "7a4a22"); c.restore()
def cliff(c, x0, x1, y, depth):
    box(c, x0, y, x1 - x0, depth, "2b3352", 8)
    for row in range(int(depth // 46)):
        for bx in range(int(x0) - 90, int(x1), 118):
            a, b = max(x0 + 4, bx + (row % 2) * 59), min(x1 - 4, bx + (row % 2) * 59 + 108)
            if b - a > 14: box(c, a, y + 18 + row * 46, b - a, 36, "333d61" if (row + bx) % 3 else "2f3859", 4)
    box(c, x0 - 4, y - 6, x1 - x0 + 8, 20, "55628f", 8)

PLACE = [4.6, 6.6, 9.9, 12.0, 14.0, 15.9]     # তক্তা বসার মুহূর্ত
SLOT = [L + 40 + 80 * i for i in range(6)]
def habit(t):
    """অভ্যাসী: অবস্থান ও ভঙ্গি, আর হাতে তক্তা আছে কিনা"""
    k = dict(x=235, y=BOT, face=1, mood="calm", lean=.05); carry = False
    walk = lambda p, a=26: (((a * math.sin(p), max(0, 16 * math.cos(p))), (-a * math.sin(p), max(0, -16 * math.cos(p)))))
    if t < 3.0:                                   # প্রথম পা, তক্তা ভাঙে, পিছিয়ে আসে
        k["x"] = key(t, [(0, 250), (.7, 355), (1.15, 355), (1.5, 225), (3, 205)])[0]
        k.update(mood="fear" if .7 < t < 2.0 else "calm", lean=-.35 if .9 < t < 1.5 else .05, feet=walk(t * 9) if t < .7 else None)
        if .9 < t < 1.6: k["hands"] = ((60, 190), (-55, 180))
        return k, carry
    start = 3.0
    for n, at in enumerate(PLACE):
        if t < at + .5:
            stack, goal = 150, SLOT[n] - 70
            u = clamp((t - start) / (at - start))
            if u < .3:                            # তক্তার স্তূপে ফেরা
                k["x"] = lerp(235 if n == 0 else SLOT[n - 1] - 70, stack + 60, ease(u / .3)); k.update(face=-1, feet=walk(t * 13))
            elif u < .42: k.update(x=stack + 60, face=-1, hip=62, lean=.6, hands=((64, 20), (50, 20)))
            elif t < at - .3:
                k["x"] = lerp(stack + 60, goal, seg(u, .42, .88)); carry = True; k.update(mood="strain", lean=.18, feet=walk(t * 11, 20), hands=((52, 118), (34, 110)))
            else:
                k.update(x=goal, hip=56, lean=.75, mood="strain", hands=((88, 8), (64, 8))); carry = t < at
                if t >= at: k.update(mood="happy")
            if 8.2 < t < 9.1 and n == 2: k.update(lean=-.5, mood="fear", hip=40, hands=((70, 150), (-60, 140))); carry = False   # বৃষ্টিতে পিছলে তক্তা হারায়
            return k, carry
        start = at + .5
    if t < 20.4:                                  # সেতু পার
        x = key(t, [(16.4, SLOT[5] - 70), (17.0, 260), (19.4, 930), (20.4, 930)])[0]
        carry = True; k.update(x=x, mood="happy" if t > 19.4 else "calm", face=1 if t < 19.6 else -1, feet=walk(t * 12) if 16.4 < t < 19.4 and t > 17 else None)
        return k, carry
    k.update(x=900, face=-1, mood="strain")
    if t < 21.4: k.update(hip=60, lean=.6, hands=((60, 22), (44, 22)))               # দড়ি তোলে
    elif t < 22.2: k.update(lean=-.2 + .6 * seg(t, 21.8, 22.2), hands=((-30, 215) if t < 21.9 else (90, 160), (30, 90)))
    elif t < 25.4: k.update(x=900 + 55 * seg(t, 22.8, 25.0), hip=72, lean=-.45, feet=((48, 0), (-8, 0)), hands=((74, 100), (50, 96)))
    else:
        k.update(x=935, mood="happy")
        if t > 27.0: k.update(hands=((88, 108), (-30, 78))); carry = t < 28.0
    return k, carry

def excuse(t):
    """অজুহাতকারী: ওপরের লেন"""
    k = dict(x=235, y=TOP, face=1, mood="calm")
    if t < 3.0:
        k["x"] = key(t, [(0, 250), (.7, 355), (1.15, 355), (1.5, 225), (3, 215)])[0]
        k.update(mood="fear" if .7 < t < 2.0 else "calm", lean=-.35 if .9 < t < 1.5 else .05)
        if .9 < t < 1.6: k["hands"] = ((60, 190), (-55, 180))
    elif t < 5.2: k.update(hands=((58, 140), (-58, 140)), mood="smug", lean=-.08)                                   # কাঁধ ঝাঁকানো
    elif t < 8.0: k.update(hip=26, lean=-.55, mood="sleep", feet=((88, 8), (70, 4)), hands=((28, 40), (-55, 4)))     # ঘুম
    elif t < 11.4: k.update(x=190, hip=34, lean=.25, mood="sad", feet=((72, 0), (50, 0)), hands=((40, 42), (20, 46)))  # ছাউনিতে বৃষ্টি এড়ানো
    elif t < 14.4: k.update(x=250, mood="sad", hands=((88, 128 + 14 * math.sin(t * 9)), (-30, 78)), lean=.1)          # অন্যকে দোষ
    elif t < 16.6: k.update(x=215, hip=28, lean=-.3, mood="smug", feet=((88, 6), (66, 2)), hands=((30, 150), (-20, 148)))
    elif t < 22.2:
        k.update(x=key(t, [(16.6, 215), (17.4, 170), (22.2, 215)])[0], mood="fear", hands=((50, 165 + 25 * math.sin(t * 13)), (-45, 160 - 25 * math.sin(t * 13))), lean=-.1)
    elif t < 22.8: k.update(x=260, mood="strain", hands=((80, 150), (64, 140)), lean=.2)                              # দড়ি ধরে
    elif t < 25.4:                               # দড়িতে ঝুলে পার
        u = seg(t, 22.8, 25.0); k.update(x=lerp(270, 860, u), y=TOP + 250 * math.sin(math.pi * u), mood="fear", hip=80, lean=.3, hands=((34, 225), (12, 222)), feet=((-6, -4), (-40, 10)))
    else:
        k.update(x=858, face=1, mood="sad" if t < 27 else "calm", hip=52 if t < 26.4 else 92, lean=.5 if t < 26.4 else .08, hands=((60, 24), (40, 20)) if t < 26.4 else None)
        if t > 28.6: k.update(hands=((56, 112), (36, 108)), mood="happy" if t > 29 else "calm")
    return k, t > 28.6

def camera(t):
    """(কেন্দ্র x, কেন্দ্র y, জুম)"""
    return key(t, [(0, 440, 1150, 1.0), (.9, 440, 1150, 1.08), (2.6, 540, 1060, 1.0), (4.2, 430, 1270, 1.16), (6.4, 520, 1100, 1.02),
                   (7.6, 450, 800, 1.18), (9.0, 500, 1300, 1.2), (10.8, 540, 1080, 1.0), (14.4, 540, 1080, 1.0), (15.9, 570, 1380, 1.12),
                   (17.4, 420, 900, 1.12), (19.4, 540, 1180, 1.0), (21.0, 545, 1050, 1.0), (23.8, 560, 950, 1.05), (25.8, 720, 1080, 1.1), (30, 760, 1080, 1.18), (31, 760, 1080, 1.18)])

rng = random.Random(6)
RAIN = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.7, 1.3)) for _ in range(260)]
c_time = 0.0
def frame(c, t):
    global c_time; c_time = t
    storm = seg(t, 7.8, 8.6) * (1 - seg(t, 11.2, 12.0)) + seg(t, 16.2, 17.0) * (1 - seg(t, 24.6, 26.0))
    dawn = seg(t, 25.0, 28.0)
    g = cairo.LinearGradient(0, 0, 0, H)
    for stop, a, b in ((0, "070a1c", "3a2450"), (.55, "141a3a", "e8875a"), (1, "0a0d1f", "2a1c38")):
        g.add_color_stop_rgb(stop, *[lerp(u, v, dawn) for u, v in zip(rgb(a), rgb(b))])
    c.set_source(g); c.paint()
    cx, cy, z = camera(t); shake = 7 * storm * math.sin(t * 31) if t > 16 else 0
    c.save(); c.translate(W / 2 + shake, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    glow(c, 180, 440, 190, "ffd9a0" if dawn else "9fb4ff", .35); disc(c, 180, 440, 52, "ffe6bd" if dawn > .3 else "dfe6ff")
    for base, amp, color in ((1120, 190, "121835"), (1270, 140, "0f142c")):
        c.move_to(-200, 2100)
        for i in range(-2, 13): c.line_to(i * 130, base - amp * (i % 2) - 40 * ((i * 7) % 3))
        c.line_to(1500, 2100); col(c, color, 1 - .45 * dawn); c.fill()
    # ঘর: দুই লেনের ওপারে আশ্রয়
    box(c, 940, TOP - 190, 190, 190, "6b4a63"); c.move_to(915, TOP - 185); c.line_to(1035, TOP - 285); c.line_to(1155, TOP - 185); col(c, "a0465a"); c.fill()
    glow(c, 1000, TOP - 80, 120, "ffc25e", .55); box(c, 975, TOP - 125, 52, 125, "ffd27a")
    water = key(t, [(0, 1780), (8, 1780), (11.5, 1730), (16.4, 1720), (21, 1600), (31, 1600)])[0]
    # ওপরের বাঁ ধার: শুরু থেকেই ফাটল, ঝড়ে ভাঙে
    broke = seg(t, 17.0, 17.5) + seg(t, 19.6, 20.1)
    cliff(c, -200, L - 62 * broke, TOP, 190); cliff(c, R, 1300, TOP, 190)
    line(c, [(205, TOP + 8), (228, TOP + 55), (212, TOP + 92), (236, TOP + 150)], 5, "05070f") if broke < 1 else None
    for i, (a, x) in enumerate(((17.0, 310), (19.6, 248))):
        if a < t < a + 1.2: box(c, x, TOP + 600 * (t - a) ** 2, 60, 150, "333d61")
    cliff(c, -200, L, BOT, 600); cliff(c, R, 1300, BOT, 600)
    # ভাঙা পুরোনো সেতুর দড়ি ও খুঁটি
    for y in (TOP, BOT):
        for x in (L - 6, R + 6): line(c, [(x, y), (x, y - 78)], 14, "7a4a22")
        line(c, [(L - 6, y - 70), (480, y + 70)], 5, "b08a5a"); line(c, [(R + 6, y - 70), (690, y + 55)], 5, "b08a5a")
        if t < .75: plank(c, L + 40, y)
        elif t < 2.2: plank(c, L + 40, y + 900 * (t - .75) ** 2, (t - .75) * 5)
    for x, at in zip(SLOT, PLACE):
        if t >= at: plank(c, x, BOT - 4, 0, 82)
    if 8.4 < t < 9.8: plank(c, SLOT[2] - 10, BOT - 90 + 700 * (t - 8.4) ** 2, (t - 8.4) * 7)
    # অভ্যাসীর তক্তার স্তূপ ও দড়ি; অজুহাতকারীর অব্যবহৃত তক্তা
    for i in range(max(0, 8 - sum(t > a - 1.0 for a in PLACE) - (t > 8.2))): plank(c, 100, BOT - 28 - 24 * i, 0, 90)
    if t < 21.0:
        for r in (30, 21, 12): c.set_line_width(7); col(c, "d8b27a"); c.arc(1010, BOT - 16 if t < 19 else TOP - 16, r, 0, 7); c.stroke()
    if t < 10.0 or t >= 11.8:
        for i in range(4): plank(c, 100, TOP - 28 - 24 * i, 0, 90)
    else:                                        # তক্তা দিয়ে সেতু নয়, ছাউনি বানায়
        for px in (135, 255): line(c, [(px, TOP - 6), (px, TOP - 195)], 16, "c98a4b")
        plank(c, 195, TOP - 215, -.08, 190)
    a, ha = excuse(t); b, hb = habit(t)
    for k, kind in ((a, "excuse"), (b, "habit")):
        x, y = k.pop("x"), k.pop("y"); k["_p"] = (x, y)
        glow(c, x, y - 110, 130, "ffffff" if kind == "habit" else "7fa0ff", .10); man(c, x, y, kind, s=1.3, **{n: v for n, v in k.items() if n != "_p" and v is not None})
    (ax, ay), (bx, by) = a["_p"], b["_p"]
    if hb: plank(c, bx + 52 * b["face"], by - (168 if t < 20 else 150), 0, 110) if not (b.get("hip") == 56) else plank(c, bx + 100, by - 30, 0, 82)
    if 20.4 <= t < 27.0: plank(c, 1070, BOT - 28, 0, 100)
    if 28.0 <= t < 28.6:                          # শেষ তক্তাটি ওপরে ছুড়ে দেয়
        u = (t - 28.0) / .6; plank(c, lerp(bx - 60, ax + 62, u), lerp(by - 150, ay - 150, u) - 260 * math.sin(math.pi * u), 6.28 * u, 110)
    if t >= 28.6: plank(c, ax + 62, ay - 150, 0, 110)
    if 21.0 <= t < 25.2:                          # দড়ি
        hand = (bx - 90, by - 130); post = (R + 6, TOP - 150)
        line(c, [(R + 6, TOP), post], 14, "7a4a22")
        u = seg(t, 21.9, 22.3); end = (lerp(hand[0], ax + 60, u), lerp(hand[1], ay - 140, u)) if t < 22.8 else (ax + 25, ay - 222)
        end = (lerp(hand[0], ax + 70, u), lerp(hand[1], ay - 190, u)) if t < 22.8 else (ax + 32, ay - 290)
        if t > 21.6: line(c, [hand, post, end], 8, "d8b27a")
    if 5.4 < t < 8.0:
        for i in range(3):
            p = (t * .8 + i / 3) % 1; text(c, "z", ax + 40 + 60 * p, TOP - 130 - 120 * p, 34 + 30 * p, "cdd8ff", 5)
    if 11.6 < t < 14.4: text(c, "!?", ax + 80, TOP - 260, 66, "ffd166")
    # পানি
    c.move_to(-300, 2300)
    for i in range(-10, 56): c.line_to(i * 30, water + 14 * math.sin(i * .7 + t * (3 + 3 * storm)) * (1 + storm))
    c.line_to(1700, 2300); col(c, "2a6fb0", .82); c.fill()
    text(c, "EXCUSES", ax, ay - (345 if a.get("hip", 92) > 60 else 265), 46)
    text(c, "ONE A DAY", bx, by - 345 if b.get("hip", 92) > 60 else by - 265, 46, "ffd166")
    c.restore()
    if storm > 0:
        for x, y, s in RAIN:
            yy = (y + t * 1500 * s) % H; xx = (x - t * 260) % W; line(c, [(xx, yy), (xx - 8, yy + 42 * s)], 2.5, "bcd4ff", .45 * storm)
    n = 1 + sum(t > a for a in PLACE[:-1])        # দিন গোনা
    if 3.0 < t < 16.4: text(c, "DAY %d" % [1, 4, 9, 15, 22, 30][n - 1], W / 2, 250, 96)
    if t > 29.2: text(c, "DAY 1", W / 2, 860, 130 * (1 + .25 * (1 - seg(t, 29.2, 29.6))), "ffd166", 14)

def render(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); frame(cairo.Context(s), t); s.flush(); return s

def soundtrack(path):
    beds = [(0, 31, "water", .025), (0, 8, "wind", .03), (7.8, 11.8, "rain", .09), (16.2, 25.5, "rain", .1), (16.2, 25.5, "wind", .07), (25.5, 31, "wind", .025)]
    cues = [(.75, "foot1", .9), (.95, "gasp", .5), (8.25, "gasp", .6), (9.6, "drops", .6), (17.0, "bag", .9), (19.6, "bag", .9), (17.2, "gasp", .5),
            (21.9, "breath", .5), (22.8, "gasp", .5), (25.1, "foot2", .8), (26.0, "breath", .5), (29.2, "step", .7)]
    cues += [(a, "step", .9) for a in PLACE] + [(a, "foot2", .35) for a in (17.3, 17.8, 18.3, 18.8, 19.3)] + [(t, "breath", .18) for t in (5.8, 7.0)]
    nature.mix(path, T, beds, cues)

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if "--sheet" in sys.argv:
        for part in range(2):
            s = cairo.ImageSurface(cairo.FORMAT_RGB24, 270 * 8, 480 * 2); c = cairo.Context(s)
            for i in range(16):
                tm = part * 16 + i + .3
                if tm > T: break
                c.save(); c.translate(270 * (i % 8), 480 * (i // 8)); c.scale(.25, .25); c.set_source_surface(render(tm)); c.rectangle(0, 0, W, H); c.fill(); c.restore()
            s.write_to_png(f"out/sheet{part}.png")
        sys.exit()
    soundtrack("out/a.wav")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "out/a.wav", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "out/video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)): p.stdin.write(bytes(render(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())

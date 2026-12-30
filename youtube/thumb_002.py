# ভিডিও ২-এর থাম্বনেইল: মাটির কাটা দৃশ্য, ১০টি অগভীর গর্ত বনাম পানিতে পৌঁছানো ১টি গভীর গর্ত।
import math, os
import cairo
from PIL import Image
from toon import *

W2, H2, G = 1280, 720, 400
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W2, H2); c = cairo.Context(s)
rrect(c, 0, 0, 640, G, 0, (250, 176, 100)); rrect(c, 640, 0, 640, G, 0, (110, 186, 240))
circle(c, 90, 250, 55, (255, 232, 150), 6)
rrect(c, -10, G, W2 + 20, H2 - G + 10, 0, (150, 96, 62), 8)
rrect(c, 0, 640, W2, 80, 0, (40, 140, 214))  # পানির স্তর
for x in range(20, W2, 110): stroke(c, [(x, 668), (x + 26, 658), (x + 52, 668)], (170, 222, 255), 7, 0)
for i in range(10):  # ১০টি শুকনো গর্ত
    x = 45 + i * 57
    rrect(c, x - 19, G - 6, 38, 62 + (i % 3) * 16, 14, (62, 38, 30), 5)
rrect(c, 915, G - 8, 110, 262, 20, (62, 38, 30), 7)  # গভীর গর্ত
rrect(c, 923, 560, 94, 100, 8, (70, 170, 240))
stroke(c, [(970, 600), (970, 250)], (70, 170, 240), 46, 9)
for dx, dy, r in ((-80, 250, 24), (-120, 310, 17), (80, 255, 22), (125, 320, 16), (0, 222, 34), (-45, 215, 22), (48, 212, 22)):
    circle(c, 970 + dx, dy, r, (120, 200, 255), 5)
def face(x, y, f, happy):
    for dx in (4, 26): circle(c, x + f * dx, y - 8, 6, OUT)
    c.new_path(); c.arc(x + f * 15, y + (6 if happy else 30), 15, *((.1 * math.pi, .9 * math.pi) if happy else (1.2 * math.pi, 1.8 * math.pi)))
    rgb(c, OUT); c.set_line_width(6); c.stroke()
a = man(c, 560, G, pose(neck=(18, -280), head=(32, -334), h0=(-20, -170), h1=(56, -172)), -1, (228, 82, 60), .62)
face(*a["head"], -1, False)
b = man(c, 1150, G, pose(h0=(-70, -360), h1=(80, -360)), -1, (60, 170, 100), .62)
face(*b["head"], -1, True)
text(c, "10 HOLES", 310, 90, 104, fill=(255, 255, 255), width=12)
text(c, "1 HOLE", 970, 90, 104, fill=(255, 232, 110), width=12)
text(c, "VS", 640, 92, 66, fill=(255, 130, 110), width=10)
s.flush()
Image.frombuffer("RGBA", (W2, H2), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos", "002-water", "thumb.jpg"), quality=92)

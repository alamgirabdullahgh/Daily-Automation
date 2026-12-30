# ভিডিও ২-এর থাম্বনেইল (খাড়া 9:16; লেখা ও চরিত্র মাঝের 4:5 অংশে): মাটির কাটা দৃশ্য, ১০টি অগভীর গর্ত বনাম পানিতে পৌঁছানো ১টি গভীর গর্ত।
import math, os
import cairo
from PIL import Image
from toon import *

W2, H2 = 1080, 1920
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W2, H2); c = cairo.Context(s)
G1, G2 = 760, 1490  # উপরের ও নিচের দৃশ্যের মাটি
rrect(c, 0, 0, W2, 960, 0, (250, 176, 100)); rrect(c, 0, 960, W2, 960, 0, (110, 186, 240))
circle(c, 130, 540, 70, (255, 232, 150), 7)
rrect(c, -10, G1, W2 + 20, 960 - G1, 0, (150, 96, 62), 9)
rrect(c, -10, G2, W2 + 20, H2 - G2 + 10, 0, (150, 96, 62), 9)
rrect(c, 0, 1610, W2, H2 - 1610, 0, (40, 140, 214))  # পানির স্তর
for x in range(20, W2, 110): stroke(c, [(x, 1645), (x + 26, 1635), (x + 52, 1645)], (170, 222, 255), 7, 0)
for i in range(10):  # ১০টি শুকনো গর্ত
    x = 75 + i * 103
    rrect(c, x - 34, G1 - 6, 68, 100 + (i % 3) * 24, 22, (62, 38, 30), 6)
rrect(c, 365, G2 - 8, 170, 185, 26, (62, 38, 30), 8)  # গভীর গর্ত
rrect(c, 378, 1590, 144, 60, 8, (70, 170, 240))
stroke(c, [(450, 1610), (450, 1320)], (70, 170, 240), 70, 10)
for dx, dy, r in ((-120, 1290, 34), (-180, 1385, 24), (120, 1297, 31), (188, 1390, 22), (0, 1250, 50), (-68, 1238, 32), (72, 1234, 32)):
    circle(c, 450 + dx, dy + 50, r, (120, 200, 255), 6)
def face(x, y, f, happy):
    for dx in (4, 26): circle(c, x + f * dx, y - 8, 6, OUT)
    c.new_path(); c.arc(x + f * 15, y + (6 if happy else 30), 15, *((.1 * math.pi, .9 * math.pi) if happy else (1.2 * math.pi, 1.8 * math.pi)))
    rgb(c, OUT); c.set_line_width(6); c.stroke()
a = man(c, 640, G1, pose(neck=(18, -280), head=(32, -334), h0=(-20, -170), h1=(56, -172)), -1, (228, 82, 60), .74)
face(*a["head"], -1, False)
b = man(c, 850, G2, pose(h0=(-70, -360), h1=(80, -360)), -1, (60, 170, 100), .74)
face(*b["head"], -1, True)
text(c, "10 HOLES", 540, 365, 160, fill=(255, 255, 255), width=18)
text(c, "1 HOLE", 540, 1120, 160, fill=(255, 232, 110), width=18)
circle(c, 540, 960, 82, (35, 30, 45)); text(c, "VS", 540, 962, 90, fill=(255, 130, 110), width=10)
s.flush()
Image.frombuffer("RGBA", (W2, H2), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos", "002-water", "thumb.jpg"), quality=92)

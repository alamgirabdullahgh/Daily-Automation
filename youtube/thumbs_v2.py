# নতুন থাম্বনেইল (9:16): বড় মুখ, কম লেখা, উজ্জ্বল বিপরীত রং। চালানো: python3 youtube/thumbs_v2.py
import io, math, os, random
import cairo
from PIL import Image
from story6 import man, plank, box, disc, line, glow, text, col, W, H, rgb

def bg(c, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *rgb(top)); g.add_color_stop_rgb(1, *rgb(bottom)); c.set_source(g); c.paint()
def rays(c, x, y, color):
    for i in range(14):
        a = i * math.tau / 14; c.move_to(x, y); c.line_to(x + 1600 * math.cos(a), y + 1600 * math.sin(a)); c.line_to(x + 1600 * math.cos(a + .2), y + 1600 * math.sin(a + .2)); col(c, color, .13); c.fill()
def rain(c, n=170):
    r = random.Random(3)
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(0, H); line(c, [(x, y), (x - 14, y + 70)], 4, "cfe0ff", .5)
def bread(c, x, y):
    c.save(); c.translate(x, y); c.scale(1.5, 1); disc(c, 0, 0, 62, "05070f"); disc(c, 0, 0, 54, "f0a94a"); c.restore()
    for dx in (-35, 5, 45): line(c, [(x + dx - 12, y - 28), (x + dx + 8, y + 2)], 10, "b96f24")

def dad(c):
    bg(c, "0d1230", "3a2a52"); rays(c, 780, 1100, "ffc25e"); glow(c, 780, 1150, 520, "ffc25e", .55); rain(c)
    box(c, -20, 1600, 1120, 340, "2b3352")
    man(c, 300, 1600, "excuse", 1, "happy", s=3.6, lean=.16, hands=((95, 108), (55, 96)))       # বাবা: নিজে ভেজে, রুটি এগিয়ে দেয়
    man(c, 830, 1600, "habit", -1, "happy", s=2.4, hands=((75, 100), (45, 90)))
    bread(c, 615, 1220)
    text(c, "DAD LIED.", W / 2, 470, 160, "ffffff", 30); text(c, "\u201cI\u2019M NOT HUNGRY\u201d", W / 2, 590, 70, "ffd166", 18)
def holes(c):
    bg(c, "ffb45a", "ff7a45")
    c.save(); c.translate(0, 170)
    box(c, -20, 900, 1120, 60, "8a5636"); box(c, -20, 940, 1120, 1000, "6e4128")
    for i in range(5): box(c, 40 + i * 118, 900, 82, 130 + 30 * (i % 2), "2b170f", 26)
    box(c, 720, 900, 250, 700, "2b170f", 40)
    glow(c, 845, 900, 420, "7fd4ff", .9)
    line(c, [(845, 1580), (845, 760)], 130, "05070f"); line(c, [(845, 1580), (845, 760)], 104, "38a8f0")
    for dx, dy, r in ((-150, 760, 52), (130, 735, 60), (-70, 645, 70), (65, 610, 56), (0, 700, 90), (-205, 880, 34), (190, 870, 38)):
        disc(c, 845 + dx, dy, r + 9, "05070f"); disc(c, 845 + dx, dy, r, "7fd4ff")
    man(c, 290, 900, "excuse", 1, "sad", s=2.6, lean=.4, hands=((60, 60), (20, 50)))
    man(c, 640, 900, "habit", 1, "happy", s=2.6, hands=((45, 215), (-60, 205)))
    c.restore()
    text(c, "10 HOLES", 330, 1420, 100, "ffffff", 22); text(c, "0 WATER", 330, 1540, 100, "ffd166", 22)
    text(c, "DIG DEEPER", W / 2, 340, 140, "ffffff", 28)
def flood(c):
    bg(c, "101a40", "31285c"); rays(c, 760, 720, "ffd166"); rain(c)
    c.save(); c.translate(0, 110)
    box(c, -20, 1010, 520, 90, "55628f"); box(c, -20, 1090, 480, 900, "2b3352")
    man(c, 260, 1010, "excuse", 1, "fear", s=2.5, hands=((60, 165), (-55, 160)))
    for i in range(5): plank(c, 130 + 205 * i, 1530, 0, 200)
    man(c, 690, 1530, "habit", 1, "happy", s=2.6, hands=((52, 130), (34, 122))); plank(c, 850, 1125, -.08, 290)
    c.move_to(-20, H)
    for i in range(0, 40): c.line_to(i * 30 - 20, 1640 + 30 * math.sin(i * .8))
    c.line_to(1120, H); col(c, "2a86d0", .95); c.fill()
    c.restore()
    text(c, "30 DAYS", W / 2, 420, 200, "ffd166", 32); text(c, "THEN IT FLOODED", W / 2, 1780, 86, "ffffff", 22)

def save(draw, folder):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); draw(cairo.Context(s)); b = io.BytesIO(); s.write_to_png(b)
    Image.open(b).convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos", folder, "thumb.jpg"), quality=92)

if __name__ == "__main__":
    save(dad, "001-dad"); save(holes, "002-water"); save(flood, "006-bridge")

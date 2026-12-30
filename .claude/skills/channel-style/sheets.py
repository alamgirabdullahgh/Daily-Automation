# ফ্রেমের ZIP (প্রতি সেকেন্ডে একটি ছবি) থেকে দেখার জন্য কনট্যাক্ট শিট বানায়।
# চালানো: python3 -I sheets.py frames.zip আউটপুট_ফোল্ডার
import io, os, re, sys, zipfile
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
z = zipfile.ZipFile(src)
names = sorted((n for n in z.namelist() if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))), key=lambda n: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", n)])
for s in range(0, len(names), 20):
    sheet = Image.new("RGB", (5 * 240, 4 * 430), "black"); d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names[s:s + 20]):
        im = Image.open(io.BytesIO(z.read(n))).convert("RGB"); im.thumbnail((240, 430))
        x, y = i % 5 * 240, i // 5 * 430; sheet.paste(im, (x, y)); d.text((x + 4, y + 4), str(s + i + 1), fill="red")
    p = os.path.join(out, f"sheet-{s // 20 + 1:02d}.jpg"); sheet.save(p, quality=85); print(p)

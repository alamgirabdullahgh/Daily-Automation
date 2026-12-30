# নমুনা বানানো (GitHub Actions-এ): বাংলা কণ্ঠ (Gemini TTS) -> CharAI অভিনয় (স্বচ্ছ ফ্রেম) -> দৃশ্যপট + জার + ইংরেজি লেখা -> out/video.mp4
# চালানো: python3 youtube/story/make.py <CharAI ফোল্ডার>  | --chars <ফোল্ডার> শুধু .char লেখে (যাচাইয়ের জন্য)
import base64, glob, json, math, os, subprocess, sys, time, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bg, nature
FPS, W, H = 24, 1920, 1080
BOYS = "actor Arman = skin stickcool at {a}{af}\nactor Sami = skin stickman at {s}{sf}\n"
# (দৃশ্যপট, বাংলা কণ্ঠ, ইংরেজি লেখা, .char অংশ, ক্যামেরা (শুরু zoom,x,y) -> (শেষ), শব্দ [(সময়ের ভগ্নাংশ, নাম, জোর)])
SHOTS = [
 ("street", "একই সকালে দুই ভাইয়ের চাকরি চলে গেল।", "Two brothers lost their jobs on the same morning.",
  BOYS.format(a=330, af="", s=190, sf="") + "prop box as b1\nprop box as b2\n0.0 Arman: hold(prop=b1, how=front, weight=1, quick=1), mood(sad, 1)\n0.0 Sami: hold(prop=b2, how=front, weight=1, quick=1)\n0.2 Arman: walk(to=930, gait=carry, speed=0.8)\n0.5 Sami: walk(to=640, gait=carry, speed=0.9)\n",
  (1.0, 640, 360), (1.12, 640, 380), [(f, "foot1" if i % 2 else "foot2", .25) for i, f in enumerate(np.linspace(.1, .8, 9))]),
 ("night", "সেই রাতে একজন শান্তিতে ঘুমাল। আরেকজন চোখের পাতা এক করতে পারল না।", "That night, one slept well. The other could not sleep at all.",
  "actor Arman = skin stickcool at 330\n0.0 Arman: sit(), mood(sad, 1)\n1.0 Arman: facepalm()\n+0.4 Arman: sigh()\n",
  (1.0, 640, 360), (1.08, 640, 390), [(.25, "breath", .5), (.7, "breath", .4)]),
 ("pay", "অথচ পাঁচ বছর আগে দুজনের বেতন ছিল একদম সমান। মাসে দুই হাজার ডলার।", "Five years earlier, they earned the same: two thousand dollars a month.",
  BOYS.format(a=-120, af="", s=1400, sf=" facing left") + "0.0 Arman: walk(to=400, speed=1.3), mood(happy)\n0.0 Sami: walk(to=880, speed=1.3), mood(happy)\n+0.1 Arman: cheer()\n+0.4 Sami: thumbsup()\n",
  (1.08, 640, 380), (1.0, 640, 360), [(.05, "foot1", .3), (.15, "foot2", .3), (.25, "foot1", .3), (.6, "paper1", .7), (.68, "paper2", .7)]),
 ("shop", "বেতন হাতে পেয়েই আরমান ছুটল দোকানে। নতুন ফোন চাই!", "On payday, Arman ran straight to the shop.",
  "actor Arman = skin stickcool at -100\n0.0 Arman: run(to=520, speed=1.0), mood(happy)\n+0 Arman: point(at=right, for=1.0)\n+0.1 Arman: jumpjoy()\n+0 Arman: dance(for=4)\n",
  (1.0, 640, 360), (1.2, 680, 390), [(f, "step", .35) for f in (.03, .1, .17, .24)] + [(.6, "bag", .7), (.75, "laugh", .4)]),
 ("home", "আর সামি? কিছু খরচ করার আগেই তিনশো ডলার রেখে দিল একটা কাচের জারে।", "Sami put three hundred dollars in a jar before spending anything.",
  "actor Sami = skin stickman at 140\n0.0 Sami: walk(to=600, speed=0.8), mood(happy)\n+0.2 Sami: reach(at=right, for=1.6)\n+0.4 Sami: thumbsup()\n",
  (1.0, 640, 360), (1.3, 760, 420), [(.1, "foot1", .3), (.22, "foot2", .3)] + [(.52 + i * .07, "coin", .7) for i in range(4)]),
]

def char_file(i, shot, dur):
    body = shot[3]
    return f'film "s{i}" {dur:.2f}s\nstage width=1280 ground=610 scale=80\n' + body

def sleeper(charai, films):
    # CharAI-তে মানুষের শোয়া নেই: সামনে-ফেরা একটা ফ্রেম নিয়ে চোখ বুজিয়ে কাত করা হয়
    path = f"{films}/z.char"; open(path, "w").write('film "z" 2s\nstage width=1280 ground=610 scale=80\nactor Sami = skin stickman at 640\n0.0 Sami: turn(to=front), mood(happy)\n')
    subprocess.run(["node", "tools/export.cjs", path, "films/story/z", "--format=png", "--fps=8"], cwd=charai, check=True)
    im = Image.open(f"{films}/z/frame_00008.png").convert("RGBA"); k = im.width / 1280; d = ImageDraw.Draw(im)
    for x in (616.5, 663):
        d.ellipse([(x - 18) * k, 240 * k, (x + 18) * k, 284 * k], fill=(255, 255, 255, 255))
        d.arc([(x - 14) * k, 246 * k, (x + 14) * k, 272 * k], 20, 160, fill=(28, 26, 34, 255), width=int(5 * k))
    box = im.getbbox(); man = im.crop(box).rotate(90, expand=True, resample=Image.BICUBIC)
    head = (277 * k - box[1], box[3] - box[1])  # ঘোরানোর পর মাথার কেন্দ্র: (উপর থেকে দূরত্ব, প্রস্থ)
    f = .85 * 1.5 / k; man = man.resize((int(man.width * f), int(man.height * f)), Image.LANCZOS)
    man = man.crop((0, 0, int(head[0] * f) + 95, man.height))  # ঘাড়ের নিচের সব কম্বলের ভেতরে
    return man, int(head[0] * f), man.height // 2

def asleep(im, sl, t):
    man, hx, hy = sl; S = lambda *v: [x * 1.5 for x in v]
    breathe = 3 * math.sin(t * 1.9)
    im.alpha_composite(man, (int(805 * 1.5) - hx, int(482 * 1.5) - hy))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle(S(852, 468 - breathe, 1078, 588), 46 * 1.5, fill=(120, 90, 160), outline=(45, 35, 50), width=5)
    d.rounded_rectangle(S(852, 474 - breathe, 882, 584), 14 * 1.5, fill=(236, 232, 246), outline=(45, 35, 50), width=4)
    for i in range(3):
        p = (t * .45 + i / 3) % 1; x, y, r = 850 + 70 * p, 420 - 110 * p, 8 + 12 * p
        d.line(S(x - r, y - r, x + r, y - r, x - r, y + r, x + r, y + r), fill=(235, 240, 255, int(255 * (1 - p))), width=7, joint="curve")

def shadows(im, fr):
    # পায়ের নিচে ছায়া: মেঝের কাছের অস্বচ্ছ পিক্সেল থেকে
    a = np.asarray(fr)[int(560 * 1.5):int(618 * 1.5), :, 3] > 128
    cols = np.where(a.any(axis=0))[0]
    if not len(cols): return
    lay = Image.new("RGBA", (W // 3, H // 3), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for g in np.split(cols, np.where(np.diff(cols) > 90)[0] + 1):
        d.ellipse([(g[0] - 20) / 3, 600 * .5, (g[-1] + 20) / 3, 622 * .5], fill=(20, 10, 30, 90))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR))

USED = set()  # কোন TTS মডেল কাজ করল
# বলার ধরনের নির্দেশ text-এর সাথে জুড়বে না: মডেল সেটাও পড়ে ফেলে
def tts(text, path):
    key = os.environ["GEMINI_API_KEY"]; base = "https://generativelanguage.googleapis.com/v1beta/"
    def get(u, data=None):
        with urllib.request.urlopen(urllib.request.Request(u, data, {"x-goog-api-key": key, "Content-Type": "application/json"}), timeout=180) as r: return json.load(r)
    models = sorted((m["name"] for m in get(base + "models?pageSize=200")["models"] if "tts" in m["name"]), key=lambda n: ("flash" not in n, -float("".join(c for c in n.split("-")[1] if c.isdigit() or c == ".") or 0)))
    body = json.dumps({"contents": [{"parts": [{"text": text}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}}}).encode()
    last = ""
    for attempt in range(8):
        m = models[attempt % len(models)]
        try:
            d = get(f"{base}{m}:generateContent", body)["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            with wave.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(base64.b64decode(d))
            USED.add(m); return
        except Exception as e:
            last = f"{m} {e}"; print(last, file=sys.stderr); time.sleep(25)
    sys.exit("কণ্ঠ তৈরি হয়নি: " + last)

def jar(d, t, dur):
    # সামির টেবিলে জার; সে হাত বাড়ানোর পর কয়েন পড়ে (স্থানাঙ্ক ১২৮০x৭২০, স্কেল ১.৫)
    k = 1.5; S = lambda *v: [x * k for x in v]
    d.rounded_rectangle(S(745, 386, 815, 478), 16 * k, fill=(220, 244, 255, 150), outline=(45, 35, 50), width=5)
    d.rounded_rectangle(S(752, 372, 808, 388), 5 * k, fill=(190, 120, 80), outline=(45, 35, 50), width=4)
    for i in range(4):
        p = (t / dur - (.46 + i * .07)) / .07
        if p <= 0: continue
        x, y = 766 + (i % 2) * 28, 464 - (i // 2) * 20
        if p < 1: x, y = 690 + (x - 690) * p, 400 + (y - 400) * p * p - 50 * math.sin(math.pi * p)
        d.ellipse(S(x - 13, y - 9, x + 13, y + 9), fill=(255, 200, 60), outline=(45, 35, 50), width=4)

def main():
    charai = os.path.abspath(sys.argv[-1]); films = os.path.join(charai, "films", "story"); os.makedirs(films, exist_ok=True)
    if "--chars" in sys.argv:
        for i, s in enumerate(SHOTS): open(f"{films}/s{i}.char", "w").write(char_file(i, s, 7))
        return
    os.makedirs("out", exist_ok=True)
    sl = sleeper(charai, films)
    font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 46)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "out/silent.mp4"], stdin=subprocess.PIPE)
    voice, cues, start = [], [], 0.0
    for i, (scene, bn, en, _, c0, c1, sfx) in enumerate(SHOTS):
        if os.environ.get("NO_TTS"):  # ছবি যাচাই: নীরব কণ্ঠ
            with wave.open(f"out/v{i}.wav", "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(bytes(48000 * 5))
        else: tts(bn, f"out/v{i}.wav")
        with wave.open(f"out/v{i}.wav") as f: vlen = f.getnframes() / f.getframerate()
        n = round(max(5.0, vlen + 1.4) * FPS); dur = n / FPS
        path = f"{films}/s{i}.char"; open(path, "w").write(char_file(i, SHOTS[i], dur))
        subprocess.run(["node", "tools/export.cjs", path, f"films/story/f{i}", "--format=png", f"--fps={FPS}"], cwd=charai, check=True)
        frames = sorted(glob.glob(f"{films}/f{i}/*.png")); back = bg.scene(scene).resize((W, H), Image.LANCZOS)
        rows, probe = [""], ImageDraw.Draw(back)
        for w in en.split():
            t_ = (rows[-1] + " " + w).strip()
            if probe.textlength(t_, font=font) > 1600: rows.append(w)
            else: rows[-1] = t_
        for k in range(n):
            t = k / FPS; im = back.copy()
            if scene == "home": jar(ImageDraw.Draw(im, "RGBA"), t, dur)
            fr = Image.open(frames[min(k, len(frames) - 1)]).convert("RGBA").resize((W, H), Image.LANCZOS)
            if scene != "night": shadows(im, fr)
            im.alpha_composite(fr)
            if scene == "night": asleep(im, sl, t)
            e = k / (n - 1); e = e * e * (3 - 2 * e)
            z, cx, cy = (a + (b - a) * e for a, b in zip(c0, c1))
            vw, vh = W / z, H / z; x = min(max(cx * 1.5 - vw / 2, 0), W - vw); y = min(max(cy * 1.5 - vh / 2, 0), H - vh)
            im = im.resize((W, H), Image.BICUBIC, box=(x, y, x + vw, y + vh)); d = ImageDraw.Draw(im, "RGBA")
            top = H - 40 - len(rows) * 62
            d.rounded_rectangle([110, top - 14, W - 110, H - 24], 18, fill=(15, 12, 24, 185))
            for j, r in enumerate(rows): d.text((W / 2, top + j * 62 + 26), r, font=font, fill=(255, 255, 255), anchor="mm")
            if k < 6 and i: im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, (k + 1) / 7)
            ff.stdin.write(im.convert("RGB").tobytes())
        voice.append((start + .5, f"out/v{i}.wav")); cues += [(start + f * dur, name, lvl) for f, name, lvl in sfx]; start += dur
        print(f"দৃশ্য {i}: {dur:.1f}s", flush=True)
    ff.stdin.close(); assert ff.wait() == 0
    nature.mix("out/sfx.wav", start, [(0, start, "room", .006)], cues)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", "out/silent.mp4", "-i", "out/sfx.wav"]
    for _, p in voice: cmd += ["-i", p]
    flt = "".join(f"[{i + 2}]aresample=44100,adelay={int(at * 1000)}:all=1,volume=1.8[v{i}];" for i, (at, _) in enumerate(voice))
    flt += "[1]volume=0.6[s];[s]" + "".join(f"[v{i}]" for i in range(len(voice))) + f"amix=inputs={len(voice) + 1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]"
    subprocess.run(cmd + ["-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", "-metadata", "comment=tts: " + ", ".join(sorted(USED)) + " / Charon", "out/video.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/video.mp4", "-vf", f"fps=15/{start},scale=480:-2,tile=3x5", "-frames:v", "1", "out/sheet.jpg"], check=True)

main()

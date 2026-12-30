# নমুনা বানানো (GitHub Actions-এ): বাংলা কণ্ঠ (Gemini TTS) -> CharAI অভিনয় (স্বচ্ছ ফ্রেম) -> দৃশ্যপট + জার + ইংরেজি লেখা -> out/video.mp4
# চালানো: python3 youtube/story/make.py <CharAI ফোল্ডার>  | --chars <ফোল্ডার> শুধু .char লেখে (যাচাইয়ের জন্য)
import base64, glob, json, math, os, subprocess, sys, time, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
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
  BOYS.format(a=330, af="", s=960, sf=" facing left") + "0.0 Arman: sit(), mood(sad, 1)\n1.0 Arman: facepalm()\n+0.4 Arman: sigh()\n0.0 Sami: mood(happy)\n0.3 Sami: yawn()\n+0.3 Sami: sit(), face(happy)\n",
  (1.0, 640, 360), (1.18, 420, 420), [(.25, "breath", .5), (.7, "breath", .4)]),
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

def tts(text, path):
    key = os.environ["GEMINI_API_KEY"]; base = "https://generativelanguage.googleapis.com/v1beta/"
    def get(u, data=None):
        with urllib.request.urlopen(urllib.request.Request(u, data, {"x-goog-api-key": key, "Content-Type": "application/json"}), timeout=180) as r: return json.load(r)
    models = sorted((m["name"] for m in get(base + "models?pageSize=200")["models"] if "tts" in m["name"]), key=lambda n: ("flash" not in n, -float("".join(c for c in n.split("-")[1] if c.isdigit() or c == ".") or 0)))
    body = json.dumps({"contents": [{"parts": [{"text": "গল্প বলার উষ্ণ, স্পষ্ট বাংলা কণ্ঠে, স্বাভাবিক গতিতে পড়ুন: " + text}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}}}).encode()
    last = ""
    for attempt in range(8):
        m = models[attempt % len(models)]
        try:
            d = get(f"{base}{m}:generateContent", body)["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            with wave.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(base64.b64decode(d))
            return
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
    font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 46)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "out/silent.mp4"], stdin=subprocess.PIPE)
    voice, cues, start = [], [], 0.0
    for i, (scene, bn, en, _, c0, c1, sfx) in enumerate(SHOTS):
        tts(bn, f"out/v{i}.wav")
        with wave.open(f"out/v{i}.wav") as f: vlen = f.getnframes() / f.getframerate()
        n = round(max(5.0, vlen + 1.4) * FPS); dur = n / FPS
        path = f"{films}/s{i}.char"; open(path, "w").write(char_file(i, SHOTS[i], dur))
        subprocess.run(["node", "tools/export.cjs", path, f"films/story/f{i}", "--format=png", f"--fps={FPS}"], cwd=charai, check=True)
        frames = sorted(glob.glob(f"{films}/f{i}/*.png")); back = bg.SCENES[scene]().resize((W, H), Image.LANCZOS)
        rows, probe = [""], ImageDraw.Draw(back)
        for w in en.split():
            t_ = (rows[-1] + " " + w).strip()
            if probe.textlength(t_, font=font) > 1600: rows.append(w)
            else: rows[-1] = t_
        for k in range(n):
            t = k / FPS; im = back.copy()
            if scene == "home": jar(ImageDraw.Draw(im, "RGBA"), t, dur)
            im.alpha_composite(Image.open(frames[min(k, len(frames) - 1)]).convert("RGBA").resize((W, H), Image.LANCZOS))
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
    subprocess.run(cmd + ["-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", "out/video.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/video.mp4", "-vf", f"fps=15/{start},scale=480:-2,tile=3x5", "-frames:v", "1", "out/sheet.jpg"], check=True)

main()

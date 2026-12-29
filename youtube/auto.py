# স্বয়ংক্রিয় Shorts: গল্প (Gemini) -> ছবি -> কণ্ঠ (edge-tts) -> ভিডিও (ffmpeg) -> YouTube
import asyncio, base64, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
import edge_tts

W = "out"; os.makedirs(W, exist_ok=True)
KEY = os.environ["GEMINI_API_KEY"]
G = "https://generativelanguage.googleapis.com/v1beta/"
HIST = "history.json"

def http(url, data=None, h={}, method=None, raw=False):
    with urllib.request.urlopen(urllib.request.Request(url, data, {"User-Agent": "yt-auto", **h}, method=method), timeout=300) as r:
        b = r.read()
        return b if raw else (json.loads(b or b"{}"), r.headers)

def models():
    m = http(G + "models?pageSize=200", h={"x-goog-api-key": KEY})[0]["models"]
    n = [x["name"].split("/")[1] for x in m]
    ver = lambda s: float(re.search(r"gemini-([\d.]+)", s).group(1))
    return sorted([s for s in n if re.fullmatch(r"gemini-[\d.]+-flash", s)], key=ver, reverse=True)

def ask(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}).encode()
    err = None
    for m in models()[:3]:
        for _ in range(2):
            try:
                r = http(G + f"models/{m}:generateContent", body, {"x-goog-api-key": KEY, "Content-Type": "application/json"})[0]
                return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
            except Exception as e:
                err = e; time.sleep(20)
    raise SystemExit(f"Gemini ব্যর্থ: {err}")

def story(old):
    s = ask(f"""বাংলাদেশের দর্শকের জন্য YouTube Shorts-এর একটি সম্পূর্ণ মৌলিক শিক্ষণীয় গল্প লেখো (৬০-১০০ সেকেন্ড, ৮-১০টি দৃশ্য, চলিত বাংলা)।
প্রথম লাইনেই কৌতূহল জাগাবে, শেষে স্পষ্ট শিক্ষা। কাল্পনিক সাধারণ মানুষ/প্রাণী। কুরআন, হাদিস, নবী, সাহাবি, বাস্তব ব্যক্তি, রাজনীতি, সহিংসতা, প্রেম, হারাম কিছু নয়।
আগের এই শিরোনামগুলোর মতো গল্প নয়: {old[-60:]}
JSON: {{"title": "৭০ অক্ষরের কম", "description": "২-৩ বাক্য", "tags": ["..."], "character": "English: fixed look of main characters", "scenes": [{{"text": "এক-দুই বাক্য", "image": "English scene description, modest clothing, no text"}}]}}""")
    ok = ask("এই গল্পে ভাষার ভুল ঠিক করো। হারাম, আপত্তিকর, ক্ষতিকর বা ধর্মীয় দাবি থাকলে ok=false। JSON: {\"ok\": bool, \"scenes\": [\"প্রতিটি দৃশ্যের সংশোধিত text\"]}\n" + json.dumps(s, ensure_ascii=False))
    if not ok.get("ok") or len(ok["scenes"]) != len(s["scenes"]):
        raise SystemExit("যাচাইয়ে গল্প বাতিল")
    for sc, t in zip(s["scenes"], ok["scenes"]):
        sc["text"] = t
    return s

def image(prompt, path, seed):
    u = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:900]) + f"?width=1080&height=1920&nologo=true&safe=true&seed={seed}"
    for i in range(5):
        try:
            b = http(u, raw=True)
            if len(b) > 10000:
                open(path, "wb").write(b); return
        except Exception as e:
            print("image:", e)
        time.sleep(15 * (i + 1))
    raise SystemExit("ছবি বানানো গেল না")

def run(*a):
    subprocess.run(a, check=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def stamp(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def build(s):
    parts, subs, t = [], [], 0.0
    for n, sc in enumerate(s["scenes"]):
        a, i, v = f"{W}/{n}.mp3", f"{W}/{n}.jpg", f"{W}/{n}.mp4"
        asyncio.run(edge_tts.Communicate(sc["text"], "bn-BD-PradeepNeural", rate="+5%").save(a))
        image(f"soft 3D cartoon storybook illustration, {s['character']}, {sc['image']}", i, 1000 + n)
        d = dur(a) + 0.25
        f = int(d * 30) + 1
        run("ffmpeg", "-y", "-loglevel", "error", "-i", i, "-i", a, "-filter_complex",
            f"[0:v]scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,zoompan=z='1+0.12*on/{f}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s=1080x1920:fps=30[v];[1:a]apad[a]",
            "-map", "[v]", "-map", "[a]", "-t", f"{d:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", v)
        words = sc["text"].split()
        chunks = [" ".join(words[k:k + 6]) for k in range(0, len(words), 6)]
        x = t
        for c in chunks:
            e = x + (d - 0.25) * len(c) / sum(map(len, chunks))
            subs.append(f"Dialogue: 0,{stamp(x)},{stamp(e)},D,,0,0,0,,{c}"); x = e
        t += dur(v); parts.append(f"file '{n}.mp4'")
    open(f"{W}/list.txt", "w").write("\n".join(parts))
    open(f"{W}/s.ass", "w").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\n"
        "Style: D,Noto Sans Bengali,68,&H00FFFFFF,&H00000000,&H80000000,1,1,6,2,2,80,80,480\n[Events]\n"
        "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(subs))
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-vf", f"ass={W}/s.ass",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", f"{W}/video.mp4")
    if dur(f"{W}/video.mp4") > 178:
        raise SystemExit("ভিডিও ৩ মিনিটের বেশি")

def token():
    return http("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
        "client_id": os.environ["YOUTUBE_CLIENT_ID"], "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
        "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())[0]["access_token"]

def upload(s):
    h = {"Authorization": "Bearer " + token()}
    data = open(f"{W}/video.mp4", "rb").read()
    meta = {"snippet": {"title": s["title"][:90] + " #shorts", "categoryId": "27", "defaultLanguage": "bn", "defaultAudioLanguage": "bn",
                        "description": s["description"] + "\n\nকাল্পনিক শিক্ষণীয় গল্প। ছবি ও কণ্ঠ AI দিয়ে বানানো।\n#shorts #শিক্ষণীয়গল্প", "tags": s["tags"][:15]},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    _, rh = http("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
                 {**h, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
    vid = http(rh["Location"], data, {**h, "Content-Type": "video/mp4"}, method="PUT")[0]["id"]
    time.sleep(90)
    st = http("https://www.googleapis.com/youtube/v3/videos?part=status&id=" + vid, h=h)[0]["items"][0]["status"]
    return vid, st

old = json.load(open(HIST)) if os.path.exists(HIST) else []
if "--upload-only" in sys.argv:
    s = json.load(open("story.json"))
    os.replace("video.mp4", f"{W}/video.mp4")
else:
    s = story([o["title"] for o in old])
    build(s)
    json.dump(s, open(f"{W}/story.json", "w"), ensure_ascii=False, indent=1)
if os.environ.get("UPLOAD") == "1":
    vid, st = upload(s)
    old.append({"id": vid, "title": s["title"], "status": st["privacyStatus"]})
    json.dump(old, open(HIST, "w"), ensure_ascii=False, indent=1)
    print(f"::notice::VIDEO {vid} {st}")

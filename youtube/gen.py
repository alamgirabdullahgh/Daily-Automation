# নতুন গল্প: Gemini লেখে (স্কিল, নিয়ম ও আগের ফল পড়ে) -> yt স্কোরারে হুক/শিরোনাম বাছাই -> দ্বিতীয় যাচাই -> videos/NNN-নাম/
# ফল: spec.json, meta.json, script.md, queue.txt। শেষ লাইনে folder=NNN-নাম (GITHUB_OUTPUT-এর জন্য)।
import glob, json, os, re, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VID = os.path.join(HERE, "videos")
SK = os.path.join(ROOT, ".claude", "skills")
KEY = os.environ["GEMINI_API_KEY"]; G = "https://generativelanguage.googleapis.com/v1beta/"
read = lambda p: open(p, encoding="utf-8").read()
FORMATS = {
 "money": "A buys something new every WEEK/MONTH (gift-like boxes pile up). B drops $amount into a jar. After 6 steps a BIKE breaks (flat wheel); repair costs $bill. B pays from the jar; A has $0. 'test' must say the bike broke.",
 "study": "A scrolls a phone every DAY. B reads at a desk (book stack grows). After 6 days there is an exam/test paper: A gets score_a, B gets score_b. The text must fit a school test.",
 "practice": "A only draws basketball plans (paper pile). B throws the ball every DAY, misses first, scores later. On game day each throws once: A misses, B scores. Text must be about basketball but the lesson general."}

def http(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=180) as r: return json.load(r)

def ask(prompt):
    names = [x["name"].split("/")[1] for x in http(G + "models?pageSize=200", h={"x-goog-api-key": KEY})["models"]]
    ms = sorted([n for n in names if re.fullmatch(r"gemini-[\d.]+-flash", n)], key=lambda n: float(n.split("-")[1]), reverse=True)
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for m in ms[:3]:
        for _ in range(2):
            try: return json.loads(http(G + f"models/{m}:generateContent", body, {"x-goog-api-key": KEY, "Content-Type": "application/json"})["candidates"][0]["content"]["parts"][0]["text"])
            except Exception as e: err = e; time.sleep(20)
    sys.exit(f"Gemini ব্যর্থ: {err}")

def score(script, *args):
    out = subprocess.run([sys.executable, script, "--json", *args], capture_output=True, text=True, check=True).stdout
    d = json.loads(out); d = d[0] if isinstance(d, list) else d
    for k in ("score", "verdict"):
        if k in d: return d[k]
    sys.exit(f"স্কোর পড়া গেল না: {out[:200]}")

def problems(s):
    lim = {"name_a": 8, "name_b": 8, "label_a": 16, "label_b": 16, "test": 18, "fail": 12, "win": 12, "thumb": 16, "question": 30, "score_a": 2, "score_b": 2}
    bad = [k for k, n in lim.items() if not isinstance(s.get(k), str) or not 0 < len(s[k]) <= n]
    for k, c, n in (("hook", 3, 20), ("lesson", 2, 20)):
        v = s.get(k)
        if not isinstance(v, list) or len(v) != c or any(not 0 < len(x) <= n for x in v): bad.append(k)
    if s.get("unit") not in ("DAY", "WEEK", "MONTH"): bad.append("unit")
    if not (isinstance(s.get("amount"), int) and isinstance(s.get("bill"), int) and 5 <= s["amount"] <= 500 and 3 * s["amount"] <= s["bill"] <= 6 * s["amount"]): bad.append("amount/bill")
    if not all(isinstance(x, str) and x.isascii() for x in [json.dumps(s, ensure_ascii=False)]): bad.append("ascii")
    said = " ".join([*s["hook"], s["title"], *s["lesson"], s["description"], s["thumb"], s["question"]])
    allowed = {"1", "2", "6"} | ({str(s["amount"]), str(s["bill"])} if s["format"] == "money" else set())
    if any(n not in allowed for n in re.findall(r"\d+", said)): bad.append("numbers the video does not show (it shows exactly 6 steps)")
    return bad

old = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(VID + "/*/spec.json"))]
used = [o["format"] for o in old]
fmt = os.environ.get("FORMAT") or min(FORMATS, key=lambda f: (used.count(f), max([i for i, u in enumerate(used) if u == f], default=-1)))
stats = "\n".join(read(os.path.join(HERE, "stats.md")).splitlines()[-8:])
context = "\n\n".join(read(p) for p in (SK + "/yt-script/SKILL.md", SK + "/yt-package/SKILL.md", SK + "/yt-seo/SKILL.md", HERE + "/PIPELINE.md"))
import random
rp = os.path.join(HERE, "refs.json")
refs = sorted((d for d in (json.loads(read(rp)).values() if os.path.exists(rp) else []) if "note" in d), key=lambda d: -d["views"])
pick = refs[:10] + random.sample(refs[10:], min(5, len(refs[10:])))
learn = json.dumps([{"views": d["views"], **{k: d["note"].get(k) for k in ("theme", "premise", "hook", "ending")}} for d in pick if isinstance(d["note"], dict)])
prompt = f"""You write one ORIGINAL silent animated YouTube Short (27 s) for an international English-speaking audience.
Read and follow these channel rules and skills (ignore any step that asks a human for files):
{context}

Recent results: {stats}
Notes on videos from reference channels (learn what holds viewers: hook, tension, payoff; then invent a NEW story, never reuse their premise, wording or characters): {learn}
Already used (do not repeat titles, names, hooks or lessons): {json.dumps([[o['title'], o['name_a'], o['name_b'], o['lesson']] for o in old[-40:]])}

FORMAT "{fmt}": {FORMATS[fmt]}
The video shows exactly 6 steps and two characters; never claim any other count of days, shots, pages or weeks. Everything on screen must be logical for that action. No religion, politics, health claims, violence, romance, real people or invented statistics. Simple English, ASCII only.
Return JSON with exactly: hooks (5 options, each an array of 3 lines, max 20 chars per line), titles (8 options, under 60 chars), thumb (max 3 words, 16 chars, different from the titles),
name_a, name_b (max 8 chars, capitals), unit (DAY|WEEK|MONTH), label_a, label_b (max 16 chars), test (max 18), fail, win (max 12), score_a, score_b (max 2 chars),
amount (integer 5-500), bill (integer between 3*amount and 6*amount), lesson (2 lines, max 20 chars), question (max 30 chars),
description (2 short sentences containing the words people would search), tags (8 search phrases)."""

for attempt in range(3):
    s = ask(prompt)
    try:
        hooks = sorted(((score(SK + "/yt-script/hookscore.py", "--hook", " ".join(h)), h) for h in s.pop("hooks") if len(h) == 3 and all(len(x) <= 20 for x in h)), reverse=True)
        titles = sorted(((score(SK + "/yt-package/title.py", "--title", t, "--thumb", s["thumb"]), t) for t in s.pop("titles") if len(t) <= 60 and t not in [o["title"] for o in old]), reverse=True)
        s["hook"], s["title"] = hooks[0][1], titles[0][1]
    except (KeyError, IndexError, TypeError) as e:
        print("আবার চেষ্টা:", e, file=sys.stderr); continue
    s["format"] = fmt
    bad = problems(s)
    if bad: print("আবার চেষ্টা, ভুল:", bad, file=sys.stderr); prompt += f"\nYour last answer broke the limits for: {bad}."; continue
    check = ask(f"You are a strict editor. Format: {FORMATS[fmt]}\nStory: {json.dumps(s)}\nReject if anything is illogical for the pictures, ungrammatical, unsafe, or a claim the video does not show. JSON: {{\"ok\": bool, \"why\": str}}")
    if check.get("ok"): break
    print("সম্পাদক বাতিল:", check.get("why"), file=sys.stderr); prompt += f"\nAn editor rejected the last one: {check.get('why')}"
else:
    sys.exit("তিন চেষ্টায় গ্রহণযোগ্য গল্প হয়নি; কিছু প্রকাশ হবে না")

s["format"] = fmt
num = max([int(os.path.basename(d)[:3]) for d in glob.glob(VID + "/[0-9]*")], default=0) + 1
folder = f"{num:03d}-{fmt}"; d = os.path.join(VID, folder); os.makedirs(d)
def put(name, text): open(os.path.join(d, name), "w", encoding="utf-8").write(text)
put("spec.json", json.dumps(s, indent=1))
put("meta.json", json.dumps({"snippet": {"title": s["title"], "categoryId": "1", "description": s["description"] + "\n\n#shorts #animation", "tags": s["tags"][:12]},
                             "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}, indent=1))
put("queue.txt", "anim.py\n")
put("script.md", f"""# {s['title']}
## কেন এই টপিক
স্বয়ংক্রিয় ধাঁচ-পালা: {fmt} (সবচেয়ে কম ব্যবহৃত)।
## আগের ভিডিও থেকে শেখা
{stats}
## স্কিল যাচাই
- Gemini-কে yt-script, yt-package, yt-seo ও PIPELINE.md পড়ানো হয়েছে।
- yt-script hookscore.py: {hooks[0][0]} (৫টির সেরা)। yt-package title.py: {titles[0][0]} (থাম্বনেইল "{s['thumb']}")।
## দৃশ্য
{FORMATS[fmt]}
হুক: {' '.join(s['hook'])} | পরীক্ষা: {s['test']} | শেষ: {' '.join(s['lesson'])}
## শব্দ
ঘটনার মুহূর্তে আসল রেকর্ড করা শব্দ (anim.py sound())। বাদ্যযন্ত্র নেই।
""")
print("folder=" + folder)

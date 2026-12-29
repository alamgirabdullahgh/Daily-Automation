# একটি চ্যানেলের সেরা ভিডিওগুলোর নড়াচড়া, ব্যাকগ্রাউন্ড ও শব্দ গভীরভাবে দেখা (ধরন শেখার জন্য, নকল নয়)। ফল যায় রানের লগে।
import base64, json, os, time, urllib.parse, urllib.request
E = os.environ
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=600) as r: return json.load(r)
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
def yt(path, **q): return get(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q), h={"Authorization": "Bearer " + tok})
ch = yt("channels", part="contentDetails", forHandle=E["IDS"])["items"][0]
ids = [i["contentDetails"]["videoId"] for i in yt("playlistItems", part="contentDetails", playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50)["items"]]
vs = sorted(yt("videos", part="snippet,statistics", id=",".join(ids))["items"], key=lambda v: -int(v["statistics"].get("viewCount", 0)))
PROMPT = """এই Shorts ভিডিওটি একজন অ্যানিমেটর হিসেবে ফ্রেম ধরে দেখো, যাতে একই মানের নিজস্ব অ্যানিমেশন কোড দিয়ে বানানো যায়। বাংলায় বিস্তারিত লেখো:
১) সময় ধরে শট-তালিকা (সেকেন্ড): কী ঘটে, ক্যামেরা কী করে।
২) চরিত্রের গঠন: মাথা/শরীরের অনুপাত, রেখার পুরুত্ব, রং, বাহ্যরেখা, ছায়া, চোখ-মুখ আছে কিনা, কী দিয়ে চরিত্র আলাদা চেনা যায়।
৩) নড়াচড়া: হাঁটা, বসা, পড়া, টানা, ধাক্কা; প্রস্তুতি-ভঙ্গি, গতি বাড়া-কমা, দুলুনি, পিছলে যাওয়া, অবিরাম ছোট নড়াচড়া।
৪) ব্যাকগ্রাউন্ড: স্তর, রং, আলো, চলমান জিনিস, কণা।
৫) প্রতিটি শব্দ কোন সেকেন্ডে কোন ঘটনায়; সংগীত আছে কিনা।
৬) কথা ছাড়া গল্প কীভাবে বোঝা যায়; পর্দার লেখা কোথায়, কখন; প্রথম ২ সেকেন্ডের হুক; শেষ।
পর্দার লেখা বা শিরোনাম হুবহু উদ্ধৃত করবে না।"""
for v in vs[:int(E.get("ANALYZE", "3"))]:
    i = v["id"]
    print(f"=== VIDEO {i} | {v['statistics'].get('viewCount')} views", flush=True)
    for name in ("oar2", "maxresdefault", "hqdefault"):
        try:
            with urllib.request.urlopen(f"https://i.ytimg.com/vi/{i}/{name}.jpg", timeout=60) as r: print(f"IMG {i} {base64.b64encode(r.read()).decode()}")
            break
        except Exception: pass
    q = {"contents": [{"parts": [{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + i}, "video_metadata": {"fps": 5}}, {"text": PROMPT}]}]}
    for t, m in enumerate(("gemini-2.5-pro", "gemini-2.5-flash", "gemini-flash-latest", "gemini-flash-latest")):
        try:
            r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", json.dumps(q).encode(), {"x-goog-api-key": E["GEMINI_API_KEY"], "Content-Type": "application/json"})
            print(f"MODEL {m}\n" + "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]), flush=True); break
        except Exception as e:
            print(f"FAIL {m}: {e}", flush=True); time.sleep(20)

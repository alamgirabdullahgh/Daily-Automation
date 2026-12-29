# উদাহরণ ভিডিওগুলোর পুরো চ্যানেল বিশ্লেষণ (ধরন বোঝার জন্য, নকল নয়)।
import json, os, re, time, urllib.parse, urllib.request
E = os.environ
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=300) as r: return json.load(r)
def note(s): print("::notice::" + s.replace("%", "%25").replace("\r", "").replace("\n", "%0A"))
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
def yt(path, **q): return get(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q), h={"Authorization": "Bearer " + tok})
def secs(d): return sum(int(n) * {"H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([HMS])", d))
for seed in E["IDS"].split(","):
    cid = yt("channels", part="id", forHandle=seed)["items"][0]["id"] if seed.startswith("@") else yt("videos", part="snippet", id=seed)["items"][0]["snippet"]["channelId"]
    c = yt("channels", part="snippet,statistics,contentDetails", id=cid)["items"][0]
    ids, page = [], ""
    while len(ids) < 100:
        r = yt("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50, pageToken=page)
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]; page = r.get("nextPageToken")
        if not page: break
    vs = []
    for i in range(0, len(ids), 50):
        for v in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]:
            vs.append((v["snippet"]["publishedAt"][:16], int(v["statistics"].get("viewCount", 0)), secs(v["contentDetails"]["duration"]), v["snippet"]["title"][:60], v["id"]))
    vs.sort()
    views = sorted(v[1] for v in vs)
    head = f"CHANNEL {c['snippet']['title']} | খোলা {c['snippet']['publishedAt'][:10]} | {json.dumps(c['statistics'])} | আনা {len(vs)} | মধ্যক ভিউ {views[len(views)//2]} | মধ্যক দৈর্ঘ্য {sorted(v[2] for v in vs)[len(vs)//2]}s"
    row = lambda v: f"{v[0]} | {v[1]} ভিউ | {v[2]}s | {v[3]} | {v[4]}"
    top = sorted(vs, key=lambda v: -v[1])[:6]
    out = [head, "প্রথম ৮টি:"] + [row(v) for v in vs[:8]] + ["সেরা ৬টি:"] + [row(v) for v in top]
    for v in top[:int(E.get("ANALYZE", "4"))]:
        q = {"contents": [{"parts": [{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + v[4]}},
             {"text": "বাংলায় ৩০০ শব্দে: ব্যাকগ্রাউন্ডে কী কী থাকে ও কতটা বিস্তারিত, চরিত্র দেখতে কেমন, চরিত্র ও ক্যামেরা কীভাবে নড়ে (হাঁটা, হাত, মুখভঙ্গি, জুম, ট্রানজিশন), কোন ঘটনায় কোন শব্দ, গল্প কীভাবে কথা ছাড়া বোঝানো হয়, ০-৩ সেকেন্ডে কী দেখা যায়, দৃশ্য কত সেকেন্ড পরপর বদলায়, আঁকার ধরন, ব্যাকগ্রাউন্ড, পর্দার লেখা, শব্দ (বাদ্যযন্ত্র/কণ্ঠ/শুধু ইফেক্ট), শেষ কীভাবে, সাবস্ক্রাইবের ডাক আছে কি। লেখা হুবহু উদ্ধৃত করবে না।"}]}]}
        for t in range(4):
            try:
                r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{'gemini-2.5-flash' if t < 2 else 'gemini-flash-latest'}:generateContent", json.dumps(q).encode(), {"x-goog-api-key": E["GEMINI_API_KEY"], "Content-Type": "application/json"})
                out.append(f"বিশ্লেষণ {v[4]}: " + r["candidates"][0]["content"]["parts"][0]["text"]); break
            except Exception as e:
                if t == 3: out.append(f"বিশ্লেষণ {v[4]} হয়নি: {e}")
                time.sleep(30)
    note("\n".join(out))

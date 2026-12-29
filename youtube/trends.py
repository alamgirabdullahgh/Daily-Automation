# বাংলাদেশের ট্রেন্ডিং ও সাম্প্রতিক বাংলা ভিডিও: কত ঘণ্টায় কত ভিউ। ফল youtube/trends.json-এ।
import datetime as dt, json, os, re, urllib.parse, urllib.request

def call(url, data=None, headers={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=60) as r:
        return json.load(r)

t = call("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YOUTUBE_CLIENT_ID"], "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
    "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())
H = {"Authorization": "Bearer " + t["access_token"]}
def api(path, **q):
    return call("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q), headers=H)

now = dt.datetime.now(dt.timezone.utc)
def rows(items):
    subs = {}
    ch = list({i["snippet"]["channelId"] for i in items})
    for k in range(0, len(ch), 50):
        for c in api("channels", part="statistics", id=",".join(ch[k:k+50])).get("items", []):
            subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
    out = []
    for i in items:
        s = i["snippet"]
        hrs = max((now - dt.datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 3600, 1)
        v = int(i["statistics"].get("viewCount", 0))
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", i["contentDetails"].get("duration", ""))
        sec = sum(int(x or 0) * f for x, f in zip(m.groups(), (3600, 60, 1))) if m else 0
        out.append({"title": s["title"], "channel": s["channelTitle"], "subs": subs.get(s["channelId"], 0),
                    "views": v, "hours": round(hrs), "per_hour": round(v / hrs), "seconds": sec,
                    "cat": s.get("categoryId"), "id": i["id"]})
    return sorted(out, key=lambda r: -r["per_hour"])

P = "snippet,statistics,contentDetails"
res = {"at": now.isoformat(), "trending": rows(api("videos", part=P, chart="mostPopular", regionCode="BD", maxResults=50)["items"]), "search": {}}
after = (now - dt.timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%SZ")
for q in ["মোটিভেশন", "স্কিল শেখা", "অনলাইন ইনকাম", "AI টুল বাংলা", "পড়াশোনার টিপস", "চাকরির প্রস্তুতি", "ব্যবসা আইডিয়া", "মোবাইল টিপস", "স্বাস্থ্য টিপস", "অজানা তথ্য"]:
    ids = [i["id"]["videoId"] for i in api("search", part="id", q=q, type="video", order="viewCount", regionCode="BD",
                                           relevanceLanguage="bn", publishedAfter=after, maxResults=25)["items"]]
    items = api("videos", part=P, id=",".join(ids))["items"] if ids else []
    res["search"][q] = [r for r in rows(items) if re.search("[\u0980-\u09ff]", r["title"] + r["channel"])][:8]
json.dump(res, open("youtube/trends.json", "w"), ensure_ascii=False, indent=1)

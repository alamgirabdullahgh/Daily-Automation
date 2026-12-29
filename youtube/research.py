# কম সময়ে বেশি ভিউ/সাবস্ক্রাইবার পাওয়া ভিডিও ও চ্যানেল (BD/বাংলা)। শুধু পাবলিক তথ্য লেখে।
import json, os, re, datetime as dt, urllib.parse, urllib.request

def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=60) as r:
        return json.load(r)

tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YOUTUBE_CLIENT_ID"], "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
    "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]

def api(path, **p):
    return get("https://www.googleapis.com/youtube/v3/%s?%s" % (path, urllib.parse.urlencode(p)), h={"Authorization": "Bearer " + tok})

now = dt.datetime.now(dt.timezone.utc)
ts = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
src = {}
for i in api("videos", part="id", chart="mostPopular", regionCode="BD", maxResults=50)["items"]:
    src[i["id"]] = "trending"
for q in ["মোটিভেশন", "স্কিল শেখা", "অনলাইন ইনকাম", "AI টিউটোরিয়াল বাংলা", "অজানা তথ্য", "শিক্ষণীয় গল্প", "পড়াশোনা টিপস", "মোবাইল টিপস", "ব্যবসার আইডিয়া", "ইসলামিক ভিডিও"]:
    for days in (7, 30):
        r = api("search", part="id", q=q, type="video", order="viewCount", regionCode="BD", relevanceLanguage="bn",
                publishedAfter=(now - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"), maxResults=25)
        for i in r["items"]:
            src.setdefault(i["id"]["videoId"], q)

def chunks(l):
    for n in range(0, len(l), 50):
        yield ",".join(l[n:n + 50])

vids = [v for c in chunks(list(src)) for v in api("videos", part="snippet,statistics,contentDetails", id=c)["items"]]
chs = {c["id"]: c for g in chunks(sorted({v["snippet"]["channelId"] for v in vids}))
       for c in api("channels", part="snippet,statistics", id=g)["items"]}
rows = []
for v in vids:
    s, c = v["snippet"], chs.get(v["snippet"]["channelId"])
    if not c:
        continue
    age = max((now - ts(s["publishedAt"])).total_seconds() / 86400, 0.25)
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"].get("duration", ""))
    sec = sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
    views = int(v["statistics"].get("viewCount", 0))
    cst = c["statistics"]
    cage = max((now - ts(c["snippet"]["publishedAt"])).days, 1)
    subs = int(cst.get("subscriberCount", 0))
    rows.append(dict(id=v["id"], q=src[v["id"]], title=s["title"], channel=s["channelTitle"], cid=s["channelId"],
        lang=s.get("defaultAudioLanguage", ""), cat=s.get("categoryId"), days=round(age, 1), views=views, vpd=int(views / age),
        sec=sec, subs=subs, cage=cage, cvids=int(cst.get("videoCount", 0)), spd=round(subs / cage, 1),
        country=c["snippet"].get("country", "")))
json.dump({"at": now.isoformat(), "videos": rows}, open("research.json", "w"), ensure_ascii=False)
print(len(rows), "videos,", len(chs), "channels")

# চ্যানেলের আগের ভিডিওর বিস্তারিত বিশ্লেষণ (শুধু পড়ে)। youtube-channel ওয়ার্কফ্লো: script=analyze.py, ids=ভিডিও আইডি (কমা)
import datetime, json, os, urllib.parse, urllib.request
E = os.environ
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=60) as r: return json.load(r)
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
h = {"Authorization": "Bearer " + tok}
def rep(**q):
    q = {"ids": "channel==MINE", "startDate": "2026-12-28", "endDate": f"{datetime.date.today():%Y-%m-%d}", **q}
    try: return get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), h=h).get("rows")
    except Exception as e: return str(e)
print("CHANNEL", get("https://www.googleapis.com/youtube/v3/channels?part=statistics&mine=true", h=h)["items"][0]["statistics"])
for v in get("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id=" + E["IDS"], h=h)["items"]:
    i = v["id"]; f = "video==" + i
    print("VIDEO", i, v["snippet"]["title"], v["snippet"]["publishedAt"], v["contentDetails"]["duration"], v["statistics"])
    for m in ("views,averageViewDuration,averageViewPercentage,subscribersGained,shares", "engagedViews,views"):
        print("  ", m, rep(metrics=m, filters=f))
    print("   traffic", rep(metrics="views", dimensions="insightTrafficSourceType", filters=f))
    r = rep(metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio", filters=f)
    print("   retention", r[::5] if isinstance(r, list) else r)

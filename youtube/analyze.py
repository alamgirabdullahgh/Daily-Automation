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
def note(t): print("::notice::" + t.replace("%", "%25").replace("\n", "%0A"))
note("CHANNEL " + str(get("https://www.googleapis.com/youtube/v3/channels?part=statistics&mine=true", h=h)["items"][0]["statistics"]))
for v in get("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id=" + E["IDS"], h=h)["items"]:
    i = v["id"]; f = "video==" + i; st = v["statistics"]
    out = [f"{i} | {v['snippet']['title']} | {v['snippet']['publishedAt']} | {v['contentDetails']['duration']} | views {st.get('viewCount')} likes {st.get('likeCount')}"]
    out.append(f"views,avgSec,avgPct,subs,shares {rep(metrics='views,averageViewDuration,averageViewPercentage,subscribersGained,shares', filters=f)}")
    out.append(f"engaged,views {rep(metrics='engagedViews,views', filters=f)}")
    out.append(f"traffic {rep(metrics='views', dimensions='insightTrafficSourceType', filters=f)}")
    r = rep(metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio", filters=f)
    out.append(f"retention {[(a, round(b, 2)) for a, b in r[::5]] if isinstance(r, list) else r}")
    note("\n".join(out))
# সাবস্ক্রাইবার কেন বাড়ছে না: চ্যানেল পাতা, দর্শকের ধরন ও দিনওয়ারি সাব
c = get("https://www.googleapis.com/youtube/v3/channels?part=snippet,brandingSettings&mine=true", h=h)["items"][0]
s, b = c["snippet"], c.get("brandingSettings", {})
note("PAGE " + json.dumps({"name": s["title"], "handle": s.get("customUrl"), "desc": s.get("description", "")[:300], "icon": s["thumbnails"]["default"]["url"], "banner": bool(b.get("image")), "trailer": b.get("channel", {}).get("unsubscribedTrailer")}, ensure_ascii=False))
note(f"SUBSTATUS views,avgPct {rep(metrics='views,averageViewPercentage', dimensions='subscribedStatus')}")
note(f"DAILY day,views,subsGained,subsLost {rep(metrics='views,subscribersGained,subscribersLost', dimensions='day')}")
note(f"COUNTRY {rep(metrics='views,subscribersGained', dimensions='country', sort='-views', maxResults='8')}")
note(f"SUBSRC page {rep(metrics='subscribersGained', dimensions='video', sort='-subscribersGained', maxResults='10')}")

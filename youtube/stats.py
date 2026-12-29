# ধাপ ৮: সব প্রকাশিত ভিডিওর ফল youtube/stats.md-তে যোগ করা।
import datetime, glob, json, os, urllib.parse, urllib.request
E = os.environ
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=60) as r: return json.load(r)
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
h = {"Authorization": "Bearer " + tok}
ids = [open(f).read().strip() for f in sorted(glob.glob("youtube/videos/*/published.txt"))]
now = datetime.datetime.now(datetime.timezone.utc)
out = [f"\n## {now:%Y-%m-%d %H:%M} UTC"]
for v in get("https://www.googleapis.com/youtube/v3/videos?part=statistics&id=" + ",".join(ids), h=h)["items"]:
    s = v["statistics"]; line = f"- {v['id']}: ভিউ {s.get('viewCount')}, লাইক {s.get('likeCount')}, মন্তব্য {s.get('commentCount')}"
    try:
        a = get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode({"ids": "channel==MINE", "startDate": "2026-12-29", "endDate": f"{now:%Y-%m-%d}",
                "metrics": "averageViewDuration,averageViewPercentage,subscribersGained", "filters": "video==" + v["id"]}), h=h)
        r = a.get("rows")
        line += f"; গড় দেখা {r[0][0]} সে. ({r[0][1]}%), নতুন সাব {r[0][2]}" if r else "; গড় দেখার তথ্য এখনো আসেনি"
    except Exception as e:
        why = e.read().decode()[:300].replace("\n", " ") if hasattr(e, "read") else ""
        line += f"; বিশ্লেষণ পাওয়া যায়নি ({e}) {why}"
    out.append(line); print("::notice::" + line.replace("%", "%25"))
open("youtube/stats.md", "a", encoding="utf-8").write("\n".join(out) + "\n")

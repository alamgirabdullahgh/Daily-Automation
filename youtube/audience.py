# দর্শক কোন দেশের (Analytics)। youtube-channel ওয়ার্কফ্লো, script=audience.py, ids=all
import datetime, json, os, urllib.parse, urllib.request
E = os.environ
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=60) as r: return json.load(r)
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
end = f"{datetime.date.today():%Y-%m-%d}"
def report(name, **q):
    try:
        r = get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode({"ids": "channel==MINE", "startDate": "2026-12-01", "endDate": end, **q}), h={"Authorization": "Bearer " + tok})
        print("::notice::" + name + " " + json.dumps(r.get("rows") or "no data"))
    except urllib.error.HTTPError as e:
        print("::warning::" + name + " " + e.read().decode()[:300].replace("\n", " "))
report("TOTAL", metrics="views")
report("DAYS", metrics="views", dimensions="day")
report("COUNTRY", metrics="views,estimatedMinutesWatched,subscribersGained", dimensions="country", sort="-views", maxResults="10")

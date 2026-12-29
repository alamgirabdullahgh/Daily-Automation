# প্রকাশিত ভিডিওতে থাম্বনেইল বসানো। IDS = videos/ ফোল্ডারের নাম (published.txt ও thumb.jpg লাগে)।
import json, os, urllib.parse, urllib.request
E = os.environ; d = "youtube/videos/" + E["IDS"]
vid = open(d + "/published.txt").read().strip()
def http(url, data, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=120) as r: return json.load(r)
tok = http("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
try:
    http("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + vid, open(d + "/thumb.jpg", "rb").read(), {"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"})
    print("::notice::THUMB OK " + vid)
except urllib.error.HTTPError as e:
    print("::error::" + e.read().decode()[:300].replace("\n", " ")); raise SystemExit(1)

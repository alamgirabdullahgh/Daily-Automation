# পাইপলাইনের দরজা: script.md, meta.json, thumb.jpg না থাকলে বা আগে প্রকাশিত হলে আপলোড হবে না।
# চালানো: python3 youtube/publish.py youtube/videos/NNN-নাম [--check]
import json, os, sys, urllib.parse, urllib.request
d = sys.argv[1]; p = lambda f: os.path.join(d, f)
if os.path.exists(p("published.txt")): sys.exit("থামানো হলো: এই ভিডিও আগে প্রকাশিত, নতুন গল্প লাগবে")
miss = [f for f in ("script.md", "meta.json", "thumb.jpg") if not os.path.exists(p(f))]
if not os.path.exists("out/video.mp4"): miss.append("out/video.mp4")
if miss: sys.exit("থামানো হলো, বাকি ধাপ: " + ", ".join(miss))
script = open(p("script.md"), encoding="utf-8").read()
for h in ("## কেন এই টপিক", "## আগের ভিডিও থেকে শেখা", "## ট্রেন্ড যাচাই", "## স্কিল যাচাই", "## দৃশ্য", "## শব্দ"):
    if h not in script: sys.exit("থামানো হলো, script.md-তে নেই: " + h)
import re
learn = script.split("## আগের ভিডিও থেকে শেখা")[1].split("\n## ")[0]
ids = [open(f).read().strip() for f in __import__("glob").glob(os.path.join(os.path.dirname(os.path.abspath(d)), "*", "published.txt"))]
if ids and not any(i in learn for i in ids): sys.exit("থামানো হলো: 'আগের ভিডিও থেকে শেখা'-তে কোনো প্রকাশিত ভিডিওর আইডি ও ফল নেই")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "yt-script"))
import hookscore
hook = json.load(open(p("variety.json"), encoding="utf-8")).get("hook", "") if os.path.exists(p("variety.json")) else ""
if not hook or hookscore.score(hook)[1] < 55: sys.exit("থামানো হলো: variety.json-এর hook নেই বা দুর্বল (hookscore ৫৫-এর কম)")
import variety
bad = variety.check(d)
if bad: sys.exit("থামানো হলো, একই ছাঁচ: " + "; ".join(bad))
meta = json.load(open(p("meta.json"), encoding="utf-8"))
meta["snippet"].setdefault("defaultLanguage", "en"); meta["snippet"].setdefault("defaultAudioLanguage", "en")
if "--check" in sys.argv: sys.exit(0)
E = os.environ
def http(url, data=None, h={}, method=None):
    with urllib.request.urlopen(urllib.request.Request(url, data, h, method=method), timeout=300) as r:
        return json.loads(r.read() or b"{}"), r.headers
tok = http("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())[0]["access_token"]
h = {"Authorization": "Bearer " + tok}
data = open("out/video.mp4", "rb").read()
_, rh = http("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
             {**h, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
vid = http(rh["Location"], data, {**h, "Content-Type": "video/mp4"}, "PUT")[0]["id"]
open(p("published.txt"), "w").write(vid + "\n")
print("::notice::VIDEO " + vid)
try:
    http("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + vid, open(p("thumb.jpg"), "rb").read(), {**h, "Content-Type": "image/jpeg"})
except Exception as e:
    print(f"::warning::থাম্বনেইল বসেনি: {e}")

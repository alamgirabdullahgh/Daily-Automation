# চাবি কী কী করতে পারে ও বাংলাদেশের ট্রেন্ডিং তালিকা। কোনো টোকেন ছাপে না।
import atexit, builtins, json, os, urllib.parse, urllib.request, urllib.error

OUT = []
def print(*a):
    OUT.append(" ".join(str(x) for x in a))
    builtins.print(*a)
# লগ না নামিয়েও ফল পড়ার জন্য annotation
atexit.register(lambda: builtins.print("::notice::" + "%0A".join(OUT).replace("\r", "")))

def call(url, data=None, headers={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        b = json.loads(e.read() or b"{}")
        err = b.get("error")
        msg = err.get("message") if isinstance(err, dict) else err
        return {"_error": f"{e.code} {msg}"}

t = call("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YOUTUBE_CLIENT_ID"],
    "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
    "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
    "grant_type": "refresh_token"}).encode())
if "access_token" not in t:
    print("TOKEN ERROR:", t.get("_error"))
    raise SystemExit(1)
print("SCOPES:", t.get("scope"))
h = {"Authorization": "Bearer " + t["access_token"]}
api = "https://www.googleapis.com/youtube/v3/"

c = call(api + "channels?part=snippet,statistics&mine=true", headers=h)
for i in c.get("items", []):
    s = i["statistics"]
    print("CHANNEL:", i["snippet"]["title"], "| subs", s.get("subscriberCount"), "| videos", s.get("videoCount"), "| views", s.get("viewCount"))
if "_error" in c: print("CHANNEL ERROR:", c["_error"])

v = call(api + "videos?part=snippet,statistics&chart=mostPopular&regionCode=BD&maxResults=15", headers=h)
if "_error" in v: print("TRENDING ERROR:", v["_error"])
for n, i in enumerate(v.get("items", []), 1):
    print(f"TREND {n}: {i['snippet']['title']} | {i['statistics'].get('viewCount')}")

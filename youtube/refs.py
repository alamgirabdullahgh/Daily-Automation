# নমুনা চ্যানেলের সব ভিডিও Gemini দিয়ে দেখে গল্পের গঠন youtube/refs.json-এ জমায় (নকল নয়, ধরন শেখা)।
# আগে দেখা ভিডিও বাদ; সময় বা কোটা শেষ হলে পরের বার বাকিগুলো।
import json, os, re, time, urllib.parse, urllib.request
E = os.environ; HERE = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(HERE, "refs.json")
CHANNELS = ["@simply_mindset", "@unbentanimated", "@innermindanimation"]
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=300) as r: return json.load(r)
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
def yt(path, **q): return get(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q), h={"Authorization": "Bearer " + tok})
db = json.load(open(DB, encoding="utf-8")) if os.path.exists(DB) else {}
for handle in CHANNELS:
    up = yt("channels", part="contentDetails", forHandle=handle)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], ""
    while True:
        r = yt("playlistItems", part="contentDetails", playlistId=up, maxResults=50, pageToken=page)
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]; page = r.get("nextPageToken")
        if not page: break
    for i in range(0, len(ids), 50):
        for v in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]:
            d = db.setdefault(v["id"], {})
            d.update(channel=handle, title=v["snippet"]["title"], views=int(v["statistics"].get("viewCount", 0)),
                     secs=sum(int(n) * {"H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([HMS])", v["contentDetails"]["duration"])))
ASK = ("Watch this video. Answer in your own words, never quote its text. JSON: {\"theme\": str, \"premise\": str, \"beats\": [str], "
       "\"hook\": str (what makes the first 3 seconds hold), \"ending\": str, \"objects_and_actions\": [str]}")
def models():
    names = [x["name"].split("/")[1] for x in get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", h={"x-goog-api-key": E["GEMINI_API_KEY"]})["models"]]
    return sorted([n for n in names if re.fullmatch(r"gemini-[\d.]+-flash(-lite)?", n)], key=lambda n: (-float(n.split("-")[1]), len(n)))
MS = models(); start = time.time(); fails = 0
todo = sorted([k for k, d in db.items() if "note" not in d and d["secs"] <= 600 and d.get("tries", 0) < 3], key=lambda k: -db[k]["views"])
while todo and MS:
    vid = todo[0]
    if time.time() - start > 1500 or fails >= 6: break
    body = json.dumps({"contents": [{"parts": [{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + vid}}, {"text": ASK}]}], "generationConfig": {"responseMimeType": "application/json"}}).encode()
    try:
        r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{MS[0]}:generateContent", body, {"x-goog-api-key": E["GEMINI_API_KEY"], "Content-Type": "application/json"})
        db[vid]["note"] = json.loads(r["candidates"][0]["content"]["parts"][0]["text"]); fails = 0; todo.pop(0); time.sleep(5)
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:300].replace("\n", " "); print(f"::warning::{MS[0]} {vid} {e.code} {msg}")
        if e.code in (404, 429): MS.pop(0); time.sleep(20)   # পরের মডেল
        else: fails += 1; todo.pop(0)
    except Exception as e:
        db[vid]["tries"] = db[vid].get("tries", 0) + 1; fails += 1; todo.pop(0); print(f"::warning::{vid} {e}")
    json.dump(db, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(db, open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
done = sum("note" in d for d in db.values())
for h in CHANNELS:
    x = [d for d in db.values() if d["channel"] == h]
    print(f"::notice::{h}: মোট {len(x)}, দেখা {sum('note' in d for d in x)}")

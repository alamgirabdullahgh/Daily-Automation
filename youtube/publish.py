# stick.py-র ভিডিও YouTube-এ public আপলোড, তারপর আসল অবস্থা দেখা।
import json, os, time, urllib.parse, urllib.request
E = os.environ
def http(url, data=None, h={}, method=None):
    with urllib.request.urlopen(urllib.request.Request(url, data, h, method=method), timeout=300) as r:
        return json.loads(r.read() or b"{}"), r.headers
tok = http("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())[0]["access_token"]
h = {"Authorization": "Bearer " + tok}
data = open("out/video.mp4", "rb").read()
meta = {"snippet": {"title": "He said he wasn't hungry… Dad lied a lot 💔 #shorts", "categoryId": "1",
        "description": "A short story about a father's quiet love.\nCall your dad today.\n\n#shorts #dad #family #motivation #stickman", "tags": ["dad", "father", "family", "stickman animation", "emotional story", "shorts"]},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
_, rh = http("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
             {**h, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
vid = http(rh["Location"], data, {**h, "Content-Type": "video/mp4"}, "PUT")[0]["id"]
time.sleep(120)
st = http("https://www.googleapis.com/youtube/v3/videos?part=status,processingDetails&id=" + vid, h=h)[0]["items"][0]
print(f"::notice::VIDEO {vid} {json.dumps(st['status'])}")

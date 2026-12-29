# চ্যানেলের সেরা ভিডিওগুলোর পুরো সময়ের ছবি (প্রতি সেকেন্ডে ১টি) গ্রিড করে রানের লগে দেয় (ধরন শেখার জন্য)।
import base64, glob, json, os, subprocess, urllib.parse, urllib.request
E = os.environ
def get(url, data=None, h={}):
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=300) as r: return json.load(r)
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
def yt(path, **q): return get(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q), h={"Authorization": "Bearer " + tok})
ch = yt("channels", part="contentDetails", forHandle=E["IDS"])["items"][0]
ids = [i["contentDetails"]["videoId"] for i in yt("playlistItems", part="contentDetails", playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50)["items"]]
vs = sorted(yt("videos", part="statistics,contentDetails", id=",".join(ids))["items"], key=lambda v: -int(v["statistics"].get("viewCount", 0)))
subprocess.run("pip install -q -U 'yt-dlp[default]'", shell=True)
done = 0
for v in vs[:10]:
    i = v["id"]; print("=== VIDEO", i, v["statistics"].get("viewCount"), v["contentDetails"]["duration"], flush=True)
    for client in ("default", "tv", "web_safari", "android_vr", "ios"):
        r = subprocess.run(["yt-dlp", "-q", "--js-runtimes", "node", "--extractor-args", "youtube:player_client=" + client, "-f", "bv*[height<=854]/b", "-o", i + ".%(ext)s", "https://www.youtube.com/watch?v=" + i], capture_output=True, text=True)
        f = [x for x in glob.glob(i + ".*") if not x.endswith((".part", ".jpg"))]
        if r.returncode == 0 and f: break
        print("FAIL", client, r.stderr[-200:], flush=True)
    else: continue
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f[0], "-vf", "fps=1,scale=240:-2,tile=6x3", "-q:v", "5", i + "_%02d.jpg"])
    done += 1
    if done == 3: break
print("DONE", done)
open("cert.pem", "wb").write(base64.b64decode(E["CERT"]))
subprocess.run("tar czf f.tgz *_*.jpg 2>/dev/null; ls *_*.jpg > names.txt; python3 youtube/frames_push.py", shell=True, check=True)

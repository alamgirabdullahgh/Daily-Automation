# চ্যানেলের সেটিং দেখা ও ঠিক করা (API)। IDS = show | apply। নাম ও ছবি ছোঁয়া হয় না।
import json, os, urllib.parse, urllib.request
E = os.environ
def http(url, data=None, h={}, method=None):
    with urllib.request.urlopen(urllib.request.Request(url, data, h, method=method), timeout=60) as r: return json.load(r)
tok = http("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
H = {"Authorization": "Bearer " + tok, "Content-Type": "application/json"}
API = "https://www.googleapis.com/youtube/v3/channels"
def read(): return http(API + "?part=brandingSettings,status&mine=true", h=H)["items"][0]
def show(tag, c):
    print("::notice::" + tag + " " + json.dumps({"channel": c["brandingSettings"].get("channel"), "status": c.get("status")}, ensure_ascii=False).replace("%", "%25"))
c = read(); show("BEFORE", c)
if E.get("IDS") == "apply":
    ch = dict(c["brandingSettings"].get("channel", {}))
    if not ch.get("description"):
        ch["description"] = "Short animated stories about money, study and daily habits. Two people, same start, different choices. Which one are you?\n\nA new story every day."
    ch.setdefault("keywords", '"animated stories" "life lessons" "saving money" "good habits" "study motivation" stickman shorts')
    ch.setdefault("defaultLanguage", "en")
    http(API + "?part=brandingSettings", json.dumps({"id": c["id"], "brandingSettings": {"channel": ch}}).encode(), H, "PUT")
    try: http(API + "?part=status", json.dumps({"id": c["id"], "status": {"selfDeclaredMadeForKids": False}}).encode(), H, "PUT")
    except urllib.error.HTTPError as e: print("::warning::madeForKids: " + e.read().decode()[:200].replace("\n", " "))
    show("AFTER", read())

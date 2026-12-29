# মালিকের দেওয়া উদাহরণ ভিডিওর তথ্য ও ধরন (নকল নয়, ধরন বোঝার জন্য)।
import json, os, urllib.parse, urllib.request, urllib.error
def get(url, data=None, h={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_error": f"{e.code} {e.read()[:300]!r}"}
def note(s): print("::notice::" + s.replace("%", "%25").replace("\r", "").replace("\n", "%0A"))
E = os.environ
tok = get("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": E["YOUTUBE_CLIENT_ID"], "client_secret": E["YOUTUBE_CLIENT_SECRET"], "refresh_token": E["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
for vid in E["IDS"].split(","):
    v = get("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id=" + vid, h={"Authorization": "Bearer " + tok})["items"][0]
    s = v["snippet"]
    c = get("https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id=" + s["channelId"], h={"Authorization": "Bearer " + tok})["items"][0]
    note(json.dumps({"id": vid, "title": s["title"], "desc": s["description"][:300], "at": s["publishedAt"], "dur": v["contentDetails"]["duration"], "stats": v["statistics"], "channel": s["channelTitle"], "ch_at": c["snippet"]["publishedAt"], "ch": c["statistics"]}, ensure_ascii=False))
    q = {"contents": [{"parts": [{"file_data": {"file_uri": "https://www.youtube.com/watch?v=" + vid}},
         {"text": "বাংলায় সংক্ষেপে (১৫০ শব্দে) বলো: ভিডিওর ধরন, ছবি/অ্যানিমেশনের স্টাইল, কণ্ঠ, সাবটাইটেল, সংগীত, গল্প বা বক্তব্যের কাঠামো, প্রথম ৩ সেকেন্ডের হুক। এটা কি অন্যের ক্লিপ পুনঃব্যবহার বলে মনে হয়? কথাগুলো হুবহু লিখবে না।"}]}]}
    for m in ("gemini-2.5-flash", "gemini-flash-latest"):
        r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", json.dumps(q).encode(), {"x-goog-api-key": E["GEMINI_API_KEY"], "Content-Type": "application/json"})
        if "_error" not in r: break
    note(vid + " " + (r.get("_error") or r["candidates"][0]["content"]["parts"][0]["text"]))

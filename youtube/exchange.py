# কোড থেকে refresh token নেয়। token কেবল দেওয়া public key দিয়ে তালাবদ্ধ করে ছাপে।
import base64, json, os, urllib.parse, urllib.request, urllib.error
from nacl.public import PublicKey, SealedBox
e = os.environ
try:
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
        "client_id": e["YOUTUBE_CLIENT_ID"].strip(), "client_secret": e["YOUTUBE_CLIENT_SECRET"].strip(),
        "code": e["CODE"].strip(), "grant_type": "authorization_code",
        "redirect_uri": "https://developers.google.com/oauthplayground"}).encode(), timeout=60) as r:
        t = json.load(r)
except urllib.error.HTTPError as x:
    print("::notice::ERROR " + str(json.loads(x.read() or b"{}").get("error")))
    raise SystemExit(1)
box = SealedBox(PublicKey(base64.b64decode(e["PUBKEY"])))
print("::notice::SEALED " + base64.b64encode(box.encrypt(t["refresh_token"].encode())).decode())

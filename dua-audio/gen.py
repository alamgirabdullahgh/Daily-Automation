import os, sys, json, urllib.request, urllib.error
import builtins
_log=open("dua-audio/result.txt","w")
_p=builtins.print
def print(*a, **k):
    _p(*a, **k)
    _p(*a, file=_log, flush=True)


TEXT = "এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ।"
TEXT_PAUSE = "এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো... খাদেম জিন সহ... জ্বালিয়ে, পুড়িয়ে... ছাই বানিয়ে দাও, আল্লাহ!"

NAMES = ['ELEVENLABS_API_KEY', 'ELEVENLABS_API_KEY_2', 'ELEVENLABS_API_KEY_3', 'ELEVENLABS_API_KEY_4', 'ALAMGIRABDULLAHOFFICIAL_EL', 'RAQIALAMGIRABDULLAH_EL', 'RUQYAHMEDICALCENTER_EL', 'TALABAH2022_EL', 'ABRAR2001FAHAD_EL', 'NOORFASHIONKNITWEAR_EL', 'NOORFASHIONKNITWEARMAIL_EL']
keys = [os.environ.get(n, "") for n in NAMES]
keys = [k.strip() for k in keys if k.strip()]
print("কী সংখ্যা:", len(keys))

voices = {"brian": "nPczCjzI2devNBz1zQrb", "adam": "pNInz6obpgDQGcFmaJgB", "daniel": "onwK4e9ZLuTAKqWW03F9"}
variants = [
    ("v3_angry", "eleven_v3", "[angry] " + TEXT_PAUSE, {"stability": 0.3, "similarity_boost": 0.8, "style": 0.6, "use_speaker_boost": True}),
    ("v3_natural", "eleven_v3", TEXT_PAUSE, {"stability": 0.5, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}),
    ("v2_angry", "eleven_multilingual_v2", TEXT_PAUSE, {"stability": 0.35, "similarity_boost": 0.75, "style": 0.55, "use_speaker_boost": True}),
]

def call(key, vid, model, text, vs):
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": model, "voice_settings": vs}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode("utf8", "ignore")
        for k in keys:
            body = body.replace(k, "***")
        return e.code, body
    except Exception as e:
        return 0, str(e)[:200]

ok = 0
dead = set()
for vname, vid in voices.items():
    for vlabel, model, text, vs in variants:
        done = False
        for i, key in enumerate(keys):
            if i in dead:
                continue
            code, data = call(key, vid, model, text, vs)
            print(f"{vname}/{vlabel} কী#{i+1}: HTTP {code}" + ("" if code == 200 else f" {data}"))
            if code == 200:
                open(f"dua-audio/dua_{vname}_{vlabel}.mp3", "wb").write(data)
                ok += 1; done = True; break
            if code in (401, 402, 429) or "quota" in str(data).lower():
                dead.add(i)
                continue
            break  # অন্য ত্রুটি: কী বদলে লাভ নেই
print("সফল ফাইল:", ok)
sys.exit(0 if ok else 1)

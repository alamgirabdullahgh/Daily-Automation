import os, json, urllib.request, urllib.error
KEY = os.environ['K'].strip()
log = open('dua-bd3/result.txt','w')
def P(*a):
    s=' '.join(str(x) for x in a).replace(KEY,'***'); print(s); log.write(s+'\n'); log.flush()
def req(method, url, body=None, binary=False):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={'xi-api-key': KEY, 'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=120) as x:
            d = x.read(); return x.status, (d if binary else json.loads(d or b'{}'))
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300].decode('utf8','ignore')
    except Exception as e:
        return 0, str(e)[:200]
VOICES = [('Huzaifa','weckp3he1bDk1N4Oy6I0','216c4132a8b15df702d98faeaaedeb88103a7da08da77ba3ee82c73e7e28b77b'),
          ('Ahasan','vk91MhJE73Z3oZlv7LCD','a62b1612058de6622d6d68654b5ca6df537a780854cf15698bd71affa2ca4289')]
TEXT = "[angry][shouting] এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো, খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ!"
for name, vid, owner in VOICES:
    c, r = req('POST', f'https://api.elevenlabs.io/v1/voices/add/{owner}/{vid}', {'new_name': 'bd_'+name})
    P('add', name, c, '' if c==200 else r)
    if c != 200:
        if c in (401, 402, 403): P('থামলাম: অনুমতি/প্ল্যান সমস্যা'); break
        continue
    nv = r.get('voice_id', vid)
    c, a = req('POST', f'https://api.elevenlabs.io/v1/text-to-speech/{nv}?output_format=mp3_44100_128',
        {'text': TEXT, 'model_id':'eleven_v3', 'voice_settings': {'stability':0.0,'similarity_boost':0.8,'style':1.0,'use_speaker_boost':True}}, binary=True)
    P('tts', name, c, '' if c==200 else a)
    if c == 200: open(f'dua-bd3/dua_{name}.mp3','wb').write(a)

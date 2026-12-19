import os, json, urllib.request, urllib.error, urllib.parse
NAMES = ['ALAMGIRABDULLAHOFFICIAL_EL','RAQIALAMGIRABDULLAH_EL','RUQYAHMEDICALCENTER_EL','TALABAH2022_EL','ABRAR2001FAHAD_EL','NOORFASHIONKNITWEAR_EL','NOORFASHIONKNITWEARMAIL_EL','ELEVENLABS_API_KEY']
keys = [(n, os.environ.get(n,'').strip()) for n in NAMES]
keys = [(n,k) for n,k in keys if k]
log = open('dua-bd/result.txt','w')
def P(*a):
    s=' '.join(str(x) for x in a)
    for _,k in keys: s=s.replace(k,'***')
    print(s); log.write(s+'\n'); log.flush()
def req(method, url, key, body=None, binary=False):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={'xi-api-key': key, 'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=120) as x:
            d = x.read(); return x.status, (d if binary else json.loads(d or b'{}'))
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300].decode('utf8','ignore')
    except Exception as e:
        return 0, str(e)[:200]
TEXT = "[angry][shouting] এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো, খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ!"
TEXT2 = "এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো, খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ!"
for kn, key in keys:
    P('কী', kn)
    q = urllib.parse.urlencode({'language':'bn','gender':'male','page_size':50,'sort':'usage_character_count_7d'})
    code, d = req('GET', 'https://api.elevenlabs.io/v1/shared-voices?'+q, key)
    if code != 200:
        P('shared-voices', code, d)
        c2, d2 = req('GET','https://api.elevenlabs.io/v1/voices', key)
        P('my voices', c2, (d2 if c2!=200 else [(v.get('name'),v.get('voice_id'),v.get('category')) for v in d2.get('voices',[])][:30]))
        continue
    vs = d.get('voices', [])
    P('বাংলা পুরুষ কণ্ঠ পাওয়া গেছে:', len(vs))
    bd = [v for v in vs if 'bd' in (v.get('locale') or '').lower() or 'bangladesh' in (v.get('accent') or '').lower() or 'bangladesh' in (v.get('description') or '').lower()]
    P('বাংলাদেশি চিহ্নিত:', len(bd))
    for v in (bd or vs)[:10]:
        P(' -', v.get('name'), v.get('voice_id'), v.get('accent'), v.get('locale'), v.get('descriptive'), v.get('age'), v.get('use_case'))
    picks = (bd or vs)[:2]
    made = 0
    for v in picks:
        c, r = req('POST', f"https://api.elevenlabs.io/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}", key, {'new_name': 'bd_'+v['name'][:20]})
        P('add voice', v['name'], c, '' if c==200 else r)
        vid = r.get('voice_id', v['voice_id']) if c==200 else v['voice_id']
        for label, model, text, vs_ in [('v3', 'eleven_v3', TEXT, {'stability':0.0,'similarity_boost':0.8,'style':1.0,'use_speaker_boost':True})]:
            c, a = req('POST', f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128", key,
                       {'text': text, 'model_id': model, 'voice_settings': vs_}, binary=True)
            P('tts', v['name'], label, c, '' if c==200 else a)
            if c == 200:
                fn = f"dua-bd/dua_{made+1}_{''.join(ch for ch in v['name'] if ch.isalnum())[:15]}_{label}.mp3"
                open(fn,'wb').write(a); made += 1
    if made: break
ck = os.environ.get('CARTESIA','').strip()
if ck:
    keys.append(('CARTESIA', ck))
    try:
        r = urllib.request.Request('https://api.cartesia.ai/voices?language=bn&limit=50', headers={'X-API-Key': ck, 'Cartesia-Version':'2025-04-16'})
        j = json.loads(urllib.request.urlopen(r, timeout=60).read())
        items = j.get('data', j) if isinstance(j, dict) else j
        P('Cartesia বাংলা কণ্ঠ:', len(items))
        for v in items[:20]: P(' -', v.get('name'), v.get('id'), v.get('gender'), v.get('language'), (v.get('description') or '')[:80])
    except urllib.error.HTTPError as e:
        P('Cartesia', e.code, e.read()[:200].decode('utf8','ignore'))
    except Exception as e:
        P('Cartesia', str(e)[:200])
P('সফল ফাইল', len(os.listdir('dua-bd')))

import os, json, urllib.request, urllib.error, urllib.parse
log = open('dua-bd2/result.txt','w')
KEYS=[os.environ.get(n,'').strip() for n in ('ELEVENLABS_API_KEY','CARTESIA')]
def P(*a):
    s=' '.join(str(x) for x in a)
    for k in KEYS:
        if k: s=s.replace(k,'***')
    print(s); log.write(s+'\n'); log.flush()
el, ca = KEYS
for params in ({'language':'bn','sort':'usage_character_count_1y','page_size':100},):
    r = urllib.request.Request('https://api.elevenlabs.io/v1/shared-voices?'+urllib.parse.urlencode(params), headers={'xi-api-key': el})
    try:
        vs = json.loads(urllib.request.urlopen(r, timeout=60).read()).get('voices', [])
        P('ElevenLabs বাংলা কণ্ঠ:', len(vs))
        for v in vs:
            tag = 'BD' if ('bd' in (v.get('locale') or '').lower() or 'bangladesh' in ((v.get('accent') or '')+(v.get('description') or '')).lower()) else '  '
            P(tag, v.get('gender'), v.get('name'), v.get('voice_id'), v.get('public_owner_id'), v.get('accent'), v.get('locale'), v.get('descriptive'), v.get('free_users_allowed'))
    except urllib.error.HTTPError as e:
        P('shared-voices', e.code, e.read()[:200].decode('utf8','ignore'))
TEXT = "এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো, খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ!"
body = {"model_id":"sonic-3","transcript":TEXT,"voice":{"mode":"id","id":"cd983593-81f5-4b9d-abad-21791ee86363"},
        "output_format":{"container":"mp3","bit_rate":128000,"sample_rate":44100},"language":"bn",
        "generation_config":{"speed":1.2,"volume":1.6,"emotion":"angry"}}
r = urllib.request.Request('https://api.cartesia.ai/tts/bytes', data=json.dumps(body).encode(), method='POST',
    headers={'X-API-Key': ca,'Cartesia-Version':'2025-04-16','Content-Type':'application/json'})
try:
    a = urllib.request.urlopen(r, timeout=120).read()
    open('dua-bd2/dua_cartesia_arindam_angry.mp3','wb').write(a); P('Cartesia টেক সফল', len(a))
except urllib.error.HTTPError as e:
    P('Cartesia tts', e.code, e.read()[:300].decode('utf8','ignore'))

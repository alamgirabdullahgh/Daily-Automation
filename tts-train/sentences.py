# বাংলা উইকিপিডিয়া (CC BY-SA 4.0) থেকে ট্রেনিং বাক্য, সাথে কিছু আবেগি বাক্য
import json, re, random, urllib.request, urllib.parse
TITLES = ['বাংলাদেশ','সুন্দরবন','নদী','চাঁদ','সমুদ্র','মধু','বৃষ্টি','পাহাড়','ইতিহাস','বিজ্ঞান','শিক্ষা','পরিবার','কৃষি','মরুভূমি','আকাশ','পাখি','গ্রাম','ভাষা','স্বাস্থ্য','সূর্য','বই','ঢাকা','মক্কা','মদিনা','হাদিস']
EMO = """তুমি কি কখনো ভেবে দেখেছ, এই আকাশ কে সৃষ্টি করলেন?
আহা! কী চমৎকার একটি সকাল!
না, আমি কিছুতেই এটা মেনে নিতে পারি না।
তিনি ধীরে ধীরে বললেন, ভয় পেয়ো না, আমি তোমার পাশেই আছি।
হায়! সেই দিনগুলো আর কখনো ফিরে আসবে না।
শোনো, মন দিয়ে শোনো, আজ তোমাদের একটি গল্প বলব।
তারপর কী হলো জানো? দরজাটা হঠাৎ খুলে গেল!
সুবহানাল্লাহ, কী অপূর্ব তাঁর সৃষ্টি!""".split('\n')
pool = []
for t in TITLES:
    q = urllib.parse.urlencode({'action':'query','prop':'extracts','explaintext':1,'titles':t,'format':'json','redirects':1})
    r = urllib.request.Request('https://bn.wikipedia.org/w/api.php?'+q, headers={'User-Agent':'bn-tts-train/1.0'})
    try: d = json.load(urllib.request.urlopen(r, timeout=60))
    except Exception as e: print('বাদ', t, e); continue
    text = ''.join(p.get('extract','') for p in d['query']['pages'].values())
    ok = [s.strip() for s in re.split(r'(?<=[।?!])\s+', text.replace('\n', ' '))]
    ok = [s for s in ok if 30 <= len(s) <= 120 and re.fullmatch(r'[\u0980-\u09FF ,;:\-—’‘\'"।?!]+', s)]
    random.seed(1); random.shuffle(ok); pool += ok[:16]
pool = EMO + list(dict.fromkeys(pool))[:292]
assert len(pool) > 100, 'যথেষ্ট বাক্য পাওয়া যায়নি'
open('tts-train/sentences.txt','w',encoding='utf-8').write('\n'.join(pool)+'\n')
print(len(pool), 'বাক্য')

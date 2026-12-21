# বাংলা উইকিপিডিয়া (CC BY-SA 4.0) থেকে পরিষ্কার বাংলা বাক্য আনে
import json, re, sys, time, urllib.parse, urllib.request

N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
OUT = sys.argv[2] if len(sys.argv) > 2 else 'sentences.json'
API = 'https://bn.wikipedia.org/w/api.php'
UA = {'User-Agent': 'daily-automation-tts-research/1.0 (github.com/alamgirabdullahgh)'}
BN = re.compile(r'[\u0980-\u09FF]')
BAD = re.compile(r'[A-Za-z0-9০-৯\(\)\[\]{}<>=/\\|_*#@:;"“”‘’]')


def good(s):
    s = s.strip()
    if not (35 <= len(s) <= 140):
        return False
    if BAD.search(s):
        return False
    letters = [c for c in s if not c.isspace() and c not in ',-।?!']
    return len(letters) > 0 and sum(bool(BN.match(c)) for c in letters) / len(letters) > 0.97


seen, out = set(), []
tries = 0
while len(out) < N and tries < 60:
    tries += 1
    q = {'action': 'query', 'format': 'json', 'generator': 'random', 'grnnamespace': 0, 'grnlimit': 20,
         'prop': 'extracts', 'explaintext': 1, 'exlimit': 'max', 'exintro': 0}
    try:
        req = urllib.request.Request(API + '?' + urllib.parse.urlencode(q), headers=UA)
        d = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print('আনতে সমস্যা:', repr(e)[:120]); time.sleep(3); continue
    for p in d.get('query', {}).get('pages', {}).values():
        for s in re.split(r'(?<=।)\s*', p.get('extract', '') or ''):
            if good(s) and s not in seen and s.endswith('।'):
                seen.add(s); out.append(s)
                if len(out) >= N:
                    break
        if len(out) >= N:
            break
    print(f'চেষ্টা {tries}: {len(out)}/{N}', flush=True)
json.dump(out[:N], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('মোট বাক্য:', len(out[:N]))

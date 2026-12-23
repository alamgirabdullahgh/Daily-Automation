import json, urllib.request, urllib.parse
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'probe'}), timeout=60) as r: return r.read().decode('utf-8','replace')
    except Exception as e: return 'ERR %s' % e
seen=set()
for q in ['syspin','spicor','bengali tts','bangla tts','sust tts','bangla male','limmits','indic tts bengali']:
    t=get('https://huggingface.co/api/datasets?limit=40&full=true&search='+urllib.parse.quote(q))
    if t.startswith('ERR'): print(q,t); continue
    for d in json.loads(t):
        i=d['id']
        if i in seen: continue
        seen.add(i)
        f=[s['rfilename'] for s in d.get('siblings',[])]
        hit=[x for x in f if any(k in x.lower() for k in ('bn','beng','bangla','sust'))][:5]
        if hit or any(k in i.lower() for k in ('syspin','beng','bangla','sust','spicor')):
            print('DS',i,'gated=',d.get('gated'),'files=',len(f),hit or f[:5])
t=get('https://syspin.iisc.ac.in/datasets'); print('SITE',t[:600])
import re
for js in re.findall(r'src="([^"]+\.js)"',t):
    s=get(urllib.parse.urljoin('https://syspin.iisc.ac.in/',js))
    print('LINKS',sorted(set(re.findall(r'https?://[^"\'` )]+',s)))[:80])
    print('CTX',[s[max(0,m.start()-150):m.start()+200] for m in re.finditer(r'(?i)bengali_?male|bn_male|download',s)][:8])

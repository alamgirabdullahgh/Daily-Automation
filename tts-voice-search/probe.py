import json, urllib.request, urllib.parse, collections, re, time
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'probe'}), timeout=120) as r: return r.read().decode('utf-8','replace')
def J(u): return json.loads(get(u))
print('### ARCHIVE')
for q in ['(language:(ben) OR language:(Bengali) OR language:(bangla)) AND mediatype:audio AND collection:librivoxaudio',
          '(language:(ben) OR language:(Bengali) OR language:(bangla)) AND mediatype:audio AND licenseurl:*publicdomain*',
          '(language:(ben) OR language:(Bengali) OR language:(bangla)) AND mediatype:audio AND licenseurl:*licenses\\/by*']:
    try:
        d=J('https://archive.org/advancedsearch.php?'+urllib.parse.urlencode([('q',q),('rows','30'),('output','json'),('sort[]','item_size desc')]+[('fl[]',f) for f in ('identifier','title','creator','runtime','item_size','licenseurl')]))['response']
        print('Q',d['numFound'],q[-30:])
        for x in d['docs']: print(' ',x.get('identifier'),'|',str(x.get('title'))[:60],'|',str(x.get('creator'))[:40],'|',x.get('runtime'),'|',x.get('item_size',0)//10**6,'MB |',str(x.get('licenseurl'))[-25:])
    except Exception as e: print('arch ERR',e)
print('### OPENSLR')
for n,u in [('53','https://www.openslr.org/resources/53/utt_spk_text.tsv'),('37','https://www.openslr.org/resources/37/bn_bd/line_index.tsv'),('37b','https://www.openslr.org/resources/37/bn_bd.zip.txt')]:
    try:
        L=[l.split('\t') for l in get(u).splitlines() if l]
        c=collections.Counter((l[1] if n=='53' else '_'.join(l[0].split('_')[:2])) for l in L)
        print(n,'utts',len(L),'speakers',len(c),'top',c.most_common(12))
    except Exception as e: print(n,'ERR',e)
print('### HF')
seen={}
for q in ['bangla','bengali','bn_bd','bangladesh speech','bangla audiobook','bangla speech','bengali speech male','bangla emotion','bangla story','bangla podcast','bangla single speaker']:
    try:
        for d in J('https://huggingface.co/api/datasets?limit=100&sort=downloads&search='+urllib.parse.quote(q)): seen[d['id']]=d
    except Exception as e: print(q,e)
keys=re.compile(r'tts|voice|audiobook|male|story|podcast|emotion|speaker|natok',re.I)
C=[i for i,d in seen.items() if keys.search(i) and not d.get('gated')]
print('datasets',len(seen),'candidates',len(C))
for i in C:
    if re.search(r'part\d+$',i) and not i.endswith('part01'): continue
    try:
        inf=J('https://huggingface.co/api/datasets/'+i); card=get('https://huggingface.co/datasets/%s/raw/main/README.md'%i)
    except Exception as e: card=''; inf=inf if 'inf' in dir() else {}
    lic=[t.split(':')[1] for t in inf.get('tags',[]) if t.startswith('license:')]
    body=re.sub(r'^---.*?\n---','',card,flags=re.S)
    hit=[l.strip()[:150] for l in body.splitlines() if re.search(r'hour|speaker|male|source|youtube|audiobook|ঘণ্টা',l,re.I)][:4]
    num=re.search(r'num_examples: (\d+)',card); size=re.search(r'dataset_size: (\d+)',card)
    print('DS',i,lic,'n=',num and num[1],'GB=',size and round(int(size[1])/1e9,1),'dl=',inf.get('downloads'),hit)
    time.sleep(0.3)

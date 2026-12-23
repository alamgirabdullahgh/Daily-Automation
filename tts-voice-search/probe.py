import json, urllib.request, urllib.parse
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'probe'}), timeout=90) as r: return r.read().decode('utf-8','replace')
    except Exception as e: return 'ERR %s' % e
print('ORG', [d['id'] for d in json.loads(get('https://huggingface.co/api/datasets?author=SYSPIN&limit=50'))])
ids=[d['id'] for d in json.loads(get('https://huggingface.co/api/datasets?author=SYSPIN&limit=50'))]
for i in ids+['SPRINGLab/IndicTTS_Bengali','EsferSami/bangla-male-dataset']:
    info=json.loads(get('https://huggingface.co/api/datasets/'+i))
    print('\n=====',i,'gated',info.get('gated'),[t for t in info.get('tags',[]) if 'license' in t])
    print('FILES',[s['rfilename'] for s in info.get('siblings',[])][:25])
    print('README',get('https://huggingface.co/datasets/%s/raw/main/README.md'%i)[:1500])
    sp=get('https://datasets-server.huggingface.co/splits?dataset='+i); print('SPLITS',sp[:400])
    try:
        s=json.loads(sp)['splits'][0]
        fr=json.loads(get('https://datasets-server.huggingface.co/first-rows?'+urllib.parse.urlencode({'dataset':i,'config':s['config'],'split':s['split']})))
        for row in fr['rows'][:3]:
            print('ROW',{k:str(v)[:120] for k,v in row['row'].items()})
    except Exception as e: print('rows ERR',e)

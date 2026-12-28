# shop/pages/*.html ব্লগার পেজে তোলে (নতুন বা হালনাগাদ)। Actions থেকে চলে।
import os,time,json,urllib.request as u,urllib.parse as p
def call(url,d=None,h={},m=None):
    for n in range(5):
        try: r=json.load(u.urlopen(u.Request(url,data=d,headers=h,method=m),timeout=90)); time.sleep(2); return r
        except u.HTTPError as e:
            msg=e.read().decode()[:300].replace(chr(10),' ')
            if e.code in (403,429,500,503) and n<4: time.sleep(20*(n+1)); continue
            print(f'::error::{m or "GET"} {e.code} {msg}'); raise
rt=json.loads(os.environ['TOKEN_JSON'])['refresh_token']
t=call('https://oauth2.googleapis.com/token',p.urlencode(dict(client_id=os.environ['CID'],client_secret=os.environ['CSEC'],refresh_token=rt,grant_type='refresh_token')).encode())['access_token']
h={'Authorization':'Bearer '+t,'Content-Type':'application/json'}
base='https://www.googleapis.com/blogger/v3/blogs/6569286210554232706/pages'
TITLES={'home':'Noor Fashion Knitwear','about-us':'আমাদের সম্পর্কে','contact':'যোগাযোগ','services':'সার্ভিস','products':'প্রোডাক্ট',
 'privacy-policy':'প্রাইভেসি পলিসি','return-policy':'রিটার্ন পলিসি','terms':'শর্তাবলী','login':'লগইন','register':'রেজিস্ট্রেশন'}
have=call(base+'?fetchBodies=false&maxResults=100',h=h).get('items',[])
def path(x): return p.urlparse(x['url']).path
for slug,title in TITLES.items():
    want='/p/noor-fashion-knitwear.html' if slug=='home' else f'/p/{slug}.html'
    body=open(f'shop/pages/{slug}.html',encoding='utf-8').read()
    old=next((x for x in have if path(x)==want),None)
    if not old:   # ইংরেজি নামে বানালে ঠিকানাটা ওই নামে হয়, পরে বাংলা শিরোনাম বসে
        old=call(base,json.dumps({'title':slug,'content':body}).encode(),h,'POST')
    r=call(base+'/'+old['id'],json.dumps({'title':title,'content':body}).encode(),h,'PUT')
    print('::notice::'+slug,r['url'],'OK' if path(r)==want else 'PATH-DIFFERS')

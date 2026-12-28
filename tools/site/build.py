# shopbasebd-site-copy থেকে ব্লগারের পেজগুলো বানায়: python3 tools/site/build.py <কপির ফোল্ডার>
import sys,re
from urllib.parse import urljoin,urlparse
from bs4 import BeautifulSoup as B
src=sys.argv[1]+'/site/shopbasebd.com/'
CDN='https://cdn.jsdelivr.net/gh/alamgirabdullahgh/shopbasebd-site-copy@e9cf22c/site/shopbasebd.com/'
PAGES={'about-us':'store/about-us','contact':'store/contact','services':'store/services','products':'store/product-category',
 'privacy-policy':'privacy-policy','return-policy':'return-and-refund-policy','terms':'terms-and-condition','login':'store/login','register':'store/registration'}
MAP={'/'+v:'/p/%s.html'%k for k,v in PAGES.items()}; MAP.update({'/':'/','/index':'/'})
def link(h,base):
    if h.startswith(('#','tel:','mailto:','javascript:')): return h
    a=urlparse(urljoin('https://shopbasebd.com/'+base,h))
    if a.netloc!='shopbasebd.com': return a.geturl()
    return MAP.get(re.sub(r'\.html$','',a.path),a.geturl())
def fix(node,base):
    for t in node.find_all('script'): t.decompose()
    for t in node.find_all(href=True):
        if t.name=='a': t['href']=link(t['href'],base)
    for t in node.find_all(src=True):
        if not urlparse(t['src']).netloc: t['src']=urljoin(CDN+base,t['src'])
    return str(node)
home=B(open('shop/page.html',encoding='utf-8').read(),'html.parser')
home_html=fix(home,'index')
open('shop/pages/home.html','w',encoding='utf-8').write(home_html)
css=''.join(str(x) for x in home.find_all('link'))
head=str(home.find('header')); foot=''.join(str(x) for x in home.find_all('footer'))
for slug,f in PAGES.items():
    m=B(open(src+f+'.html',encoding='utf-8'),'lxml').find('main')
    if slug in ('login','register','contact'):
        for form in m.find_all('form'):
            if slug=='contact': form.decompose(); continue
            to='store/login' if slug=='login' else 'store/registration'
            text='লগইন করুন' if slug=='login' else 'রেজিস্ট্রেশন করুন'
            box=B(f'<div class="text-center"><p>{text}তে আমাদের মূল সাইটে যান।</p><a class="btn-cta primary_gradient_btn" href="https://shopbasebd.com/{to}">{text}</a></div>','html.parser')
            box.a['data-out']='1'; form.replace_with(box)
    out=fix(m,f)
    if slug in ('login','register'):   # মূল সাইটে যাওয়ার বোতাম যেন নিজের পেজে ফিরে না আসে
        out=out.replace('data-out="1" href="/p/%s.html"'%slug,'href="https://shopbasebd.com/%s"'%PAGES[slug]).replace('href="/p/%s.html" data-out="1"'%slug,'href="https://shopbasebd.com/%s"'%PAGES[slug])
    open(f'shop/pages/{slug}.html','w',encoding='utf-8').write(css+'<div class="nfk-shop">'+head+out+foot+'</div>')

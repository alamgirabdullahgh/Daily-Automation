import re,sys,xml.dom.minidom
s=open(sys.argv[1],encoding='utf-8').read()
s=re.sub(r"<iframe allow=[^>]*id='drq'[^>]*/>","",s)
s,n=re.subn(r"html,body\{margin:0!important;[^}]*overflow:hidden!important[^}]*\}","",s); assert n==1
s=s.replace("<html xmlns=","<html b:responsive='true' xmlns=",1)
js="""<div id='nfk-app'/><script type='text/javascript'>//<![CDATA[
(function(){var app=document.getElementById('nfk-app'),here=location.pathname;
if(here=='/')here='/p/noor-fashion-knitwear.html';
function show(html){app.innerHTML=html;var b=document.getElementById('hamburgerBtn'),n=document.getElementById('navMenu');
if(b&&n)b.onclick=function(){b.classList.toggle('active');n.classList.toggle('active')}}
fetch('/feeds/pages/default?alt=json&max-results=100').then(function(r){return r.json()}).then(function(d){
var e=(d.feed.entry||[]).filter(function(x){return x.link.some(function(l){return l.rel=='alternate'&&l.href.replace(/^https?:\/\/[^\/]+/,'')==here})})[0];
show(e&&e.content?e.content.$t:'<p style="padding:40px;text-align:center">পেজটি পাওয়া যায়নি। <a href="/">হোমে যান</a></p>')
}).catch(function(){show('<p style="padding:40px;text-align:center">লোড হয়নি, আবার চেষ্টা করুন।</p>')})})();
//]]></script></body>"""
assert s.count('</body>')==1; s=s.replace('</body>',js)
xml.dom.minidom.parseString(s.encode()); open(sys.argv[2],'w',encoding='utf-8').write(s)

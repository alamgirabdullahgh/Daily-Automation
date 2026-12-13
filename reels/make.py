import subprocess,os,pathlib
from playwright.sync_api import sync_playwright
D=pathlib.Path(__file__).parent.resolve()
F=''.join(f"@font-face{{font-family:H;font-weight:{w};src:url(node_modules/@fontsource/hind-siliguri/files/hind-siliguri-bengali-{w}-normal.woff2);unicode-range:U+0964-0965,U+0980-09FF,U+200C-200D}}@font-face{{font-family:H;font-weight:{w};src:url(node_modules/@fontsource/hind-siliguri/files/hind-siliguri-latin-{w}-normal.woff2);unicode-range:U+0000-00FF}}" for w in (500,700))
html='''<!doctype html><meta charset="utf-8"><style>'''+F+'''
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;font-family:H;color:#fff;background:radial-gradient(circle at 50% 30%,#123a5c,#06111f 70%)}
.s{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:200px 80px 320px;text-align:center}
.e{opacity:0}h1{font-size:104px;line-height:1.3}h2{font-size:72px;line-height:1.35;color:#f4d27a}p{font-size:52px;line-height:1.5}
.cov{width:640px;border-radius:24px;box-shadow:0 40px 90px #000b}
.it{width:100%;background:#ffffff14;border:2px solid #f4d27a66;border-radius:28px;padding:30px 36px;margin:16px 0;font-size:50px;font-weight:700;text-align:left}
.toc{height:640px;border-radius:14px;margin:0 10px;box-shadow:0 20px 50px #000a}
.pr{font-size:190px;font-weight:700;color:#f4d27a;line-height:1.2}.btn{background:#1faa59;border-radius:80px;padding:30px 70px;font-size:62px;font-weight:700;margin:30px 0}
#bar{position:absolute;left:0;top:0;height:12px;background:#f4d27a}
</style><div id="bar"></div>
<section class="s" data-a="0" data-b="3.6"><h2 class="e">রাকি ও মুদাব্বিরদের জন্য</h2><h1 class="e">রোগীর শরীরে<br>জ্বিন হাজির<br>হচ্ছে না?</h1></section>
<section class="s" data-a="3.6" data-b="7.4"><img class="cov e" src="jin-cover.jpg"><h1 class="e" style="margin-top:40px">জ্বিনের মোকাবেলা</h1><p class="e">মোদাব্বির: আব্দুল কাহ্‌হার</p></section>
<section class="s" data-a="7.4" data-b="13"><h2 class="e">বইয়ের ভেতরে যা আছে</h2><div class="it e">✦ রোগীর শরীরে জিন হাজির — পদ্ধতি ১-৫</div><div class="it e">✦ জিন হাজির হলে বুঝার উপায়</div><div class="it e">✦ যে জিন পালায় তাকে পেরেক মারা</div><div class="it e">✦ আয়না টেকনিক</div><div class="it e">✦ ৭টি গোপন টেকনিক</div></section>
<section class="s" data-a="13" data-b="16.4"><h2 class="e">সূচিপত্রে ৩০টি বিষয়</h2><div class="e" style="display:flex;margin-top:50px"><img class="toc" src="jin-1.jpg" style="width:465px;object-fit:contain;background:#fff"><img class="toc" src="jin-2.jpg" style="width:465px;object-fit:contain;background:#fff"></div></section>
<section class="s" data-a="16.4" data-b="22"><img class="cov e" src="jin-cover.jpg" style="width:380px"><div class="pr e">৫০০৳</div><div class="btn e">আজই অর্ডার করুন</div><p class="e">হোয়াটসঅ্যাপ: <b>01811809524</b></p><p class="e" style="font-size:38px;opacity:.8">modabbirabdulkahhar.blogspot.com</p></section>
<script>
const c=x=>Math.max(0,Math.min(1,x)),o=x=>1-Math.pow(1-c(x),3);
function seek(t){document.getElementById('bar').style.width=t/22*100+'%';
for(const s of document.querySelectorAll('.s')){const a=+s.dataset.a,b=+s.dataset.b,on=t>=a&&t<b;s.style.display=on?'flex':'none';if(!on)continue;
s.style.opacity=b<22?c((b-t)/.3):1;s.style.transform=`scale(${1+(t-a)*.008})`;
s.querySelectorAll('.e').forEach((e,i)=>{const k=o((t-a-i*(e.classList.contains('it')?.55:.3))/.55);e.style.opacity=k;e.style.transform=`translateY(${(1-k)*70}px)`})}}
</script>'''
(D/'r.html').write_text(html)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'part.mp4')],stdin=subprocess.PIPE)
import sys
with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1080,'height':1920}); g.goto((D/'r.html').as_uri()); g.evaluate('document.fonts.ready')
    if sys.argv[1:]==['frames']:
        for i,t in enumerate([3,6,12,15,21]): g.evaluate(f'seek({t})'); g.screenshot(path=str(D/f'f{i}.png'))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(D/'f%d.png'),'-vf','scale=360:640,tile=5x1',str(D/'sheet.png')])
    else:
        for n in range(22*30): g.evaluate(f'seek({n/30})'); ff.stdin.write(g.screenshot(type='jpeg',quality=92))
ff.stdin.close(); ff.wait()
if not sys.argv[1:]: os.rename(D/'part.mp4',D/'jinner-mokabela-reel.mp4')

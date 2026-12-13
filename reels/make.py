#!/usr/bin/env python3
"""ছয়টি বইয়ের রিল। চালানো: python3 make.py [frames] [key ...]
ছবি: modabbir-books-images রিপোর *.jpg এই ফোল্ডারে; কণ্ঠ: audio/<key><0-3>.mp3; ফন্ট: npm i @fontsource/hind-siliguri"""
import glob, pathlib, subprocess, sys
from playwright.sync_api import sync_playwright
from scenes import R
D=pathlib.Path(__file__).parent.resolve(); OUT=D/'out'; OUT.mkdir(exist_ok=True); FPS=25
F=''.join(f"@font-face{{font-family:H;font-weight:{w};src:url(node_modules/@fontsource/hind-siliguri/files/hind-siliguri-{n}-{w}-normal.woff2);unicode-range:{u}}}" for w in (500,700) for n,u in (('bengali','U+0964-0965,U+0980-09FF,U+200C-200D'),('latin','U+0000-00FF')))
CSS='''*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;font-family:H;color:#fff;background:radial-gradient(circle at 50% 30%,#123a5c,#06111f 70%)}
.s{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:200px 80px 320px;text-align:center}
.e{opacity:0}h1{font-size:96px;line-height:1.35}h2{font-size:68px;line-height:1.4;color:#f4d27a}p{font-size:50px;line-height:1.5}
.cov{height:760px;max-width:760px;object-fit:contain;border-radius:20px;filter:drop-shadow(0 30px 40px #000b)}
.it{width:100%;background:#ffffff14;border:2px solid #f4d27a66;border-radius:28px;padding:32px 36px;margin:18px 0;font-size:52px;font-weight:700;text-align:left}
.toc{height:780px;width:455px;object-fit:contain;background:#fff;border-radius:14px;margin:0 10px}
.pr{font-size:180px;font-weight:700;color:#f4d27a;line-height:1.25}.btn{background:#1faa59;border-radius:80px;padding:28px 70px;font-size:60px;font-weight:700;margin:30px 0}
#bar{position:absolute;left:0;top:0;height:12px;background:#f4d27a}'''
JS='''const c=x=>Math.max(0,Math.min(1,x)),o=x=>1-Math.pow(1-c(x),3);
function seek(t){document.getElementById('bar').style.width=t/TOTAL*100+'%';
for(const s of document.querySelectorAll('.s')){const a=+s.dataset.a,b=+s.dataset.b,on=t>=a&&t<b;s.style.display=on?'flex':'none';if(!on)continue;
s.style.opacity=b<TOTAL-.1?c((b-t)/.25):1;s.style.transform=`scale(${1+(t-a)*.006})`;
s.querySelectorAll('.e').forEach((e,i)=>{const k=o((t-a-i*(e.classList.contains('it')?.6:.25))/.5);e.style.opacity=k;e.style.transform=`translateY(${(1-k)*70}px)`})}}'''
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
def build(r,page,frames):
    key,name,price,hook,_,items,_,head,_,_=r
    au=[D/'audio'/f'{key}{i}.mp3' for i in range(4)]
    L=[round((dur(a)+(1.6 if i==3 else .45))*FPS)/FPS for i,a in enumerate(au)]; T=sum(L)
    cov=f'{key}-cover.jpg'; toc=[pathlib.Path(p).name for p in sorted(glob.glob(str(D/f'{key}-[0-9].jpg')))][:2]
    pics=''.join(f'<img class="toc" src="{p}">' for p in toc) or f'<img class="cov" src="{cov}">'
    body=[f'<h2 class="e">{name}</h2><h1 class="e" style="margin:30px 0 50px">{hook}</h1><img class="cov e" src="{cov}" style="height:620px">',
      '<h2 class="e" style="margin-bottom:30px">বইয়ে যা পাবেন</h2>'+''.join(f'<div class="it e">✦ {x}</div>' for x in items),
      f'<h2 class="e">{head}</h2><div class="e" style="display:flex;justify-content:center;margin-top:50px">{pics}</div>',
      f'<img class="cov e" src="{cov}" style="height:540px"><h2 class="e" style="color:#fff;margin-top:20px">{name}</h2><div class="pr e">{price}৳</div><div class="btn e">আজই অর্ডার করুন</div><p class="e">হোয়াটসঅ্যাপ: <b>01811809524</b></p><p class="e" style="font-size:36px;opacity:.8">modabbirabdulkahhar.blogspot.com</p>']
    a=0; sec=''
    for b,l in zip(body,L): sec+=f'<section class="s" data-a="{a}" data-b="{a+l}">{b}</section>'; a+=l
    h=D/f'_{key}.html'; h.write_text(f'<!doctype html><meta charset="utf-8"><style>{F}{CSS}</style><div id="bar"></div>{sec}<script>const TOTAL={T};{JS}</script>')
    page.goto(h.as_uri()); page.evaluate('document.fonts.ready')
    if frames:
        a=0
        for i,l in enumerate(L):
            page.evaluate(f'seek({a+l-.3})'); page.screenshot(path=str(OUT/f'_{key}{i}.png')); a+=l
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(OUT/f'_{key}%d.png'),'-vf','scale=270:480,tile=4x1',str(OUT/f'sheet-{key}.png')],check=True)
    else:
        cmd=['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-i','-']
        for x in au: cmd+=['-i',str(x)]
        fc=';'.join(f'[{i+1}:a]aresample=44100,apad,atrim=0:{l}[a{i}]' for i,l in enumerate(L))+';[a0][a1][a2][a3]concat=n=4:v=0:a=1,loudnorm=I=-15:TP=-1.5,aresample=44100[a]'
        cmd+=['-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(OUT/f'{key}-reel.mp4')]
        ff=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for n in range(round(T*FPS)):
            page.evaluate(f'seek({n/FPS})'); ff.stdin.write(page.screenshot(type='jpeg',quality=90))
        ff.stdin.close(); assert ff.wait()==0
        print(key,round(T,1),'s')
    h.unlink()
if __name__=='__main__':
    args=sys.argv[1:]; frames='frames' in args; keys=[a for a in args if a!='frames'] or [r[0] for r in R]
    with sync_playwright() as p:
        g=p.chromium.launch().new_page(viewport={'width':1080,'height':1920})
        for r in R:
            if r[0] in keys: build(r,g,frames)

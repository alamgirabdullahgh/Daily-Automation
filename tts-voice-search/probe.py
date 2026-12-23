import subprocess, os, zipfile, io, collections, numpy as np, librosa, soundfile as sf
def sh(*a): r=subprocess.run(list(a),capture_output=True,text=True); return r.stdout+r.stderr
os.makedirs('tts-voice-search/samples',exist_ok=True)
for ds,tag in [('tonmoydaa/sust-tts','sust'),('mobassir/comprehensive-bangla-tts','moba')]:
    try:
        d='/tmp/'+tag; os.makedirs(d,exist_ok=True)
        print('#####',ds); print(sh('kaggle','datasets','metadata',ds,'-p',d)[-200:])
        try: print(open(d+'/dataset-metadata.json').read()[:1500])
        except Exception as e: print(e)
        print(sh('kaggle','datasets','download',ds,'-p',d)[-200:])
        z=zipfile.ZipFile([d+'/'+f for f in os.listdir(d) if f.endswith('.zip')][0])
        inf=z.infolist(); groups=collections.defaultdict(list)
        for i in inf:
            if i.filename.lower().endswith(('.wav','.flac','.mp3')): groups[os.path.dirname(i.filename)].append(i)
        print('files',len(inf),'other',[i.filename for i in inf if not i.filename.lower().endswith(('.wav','.flac','.mp3'))][:12])
        for n,(g,L) in enumerate(sorted(groups.items(),key=lambda x:-sum(i.file_size for i in x[1]))[:8]):
            pick=L[len(L)//3:len(L)//3+40]; durs=[];ratio=[];out=[];tot=0
            for i in pick:
                b=z.read(i); y,sr=sf.read(io.BytesIO(b),dtype='float32')
                if y.ndim>1: y=y.mean(1)
                durs.append(len(y)/sr); ratio.append(len(y)/sr/i.file_size)
                if tot<30: out+=[librosa.resample(y,orig_sr=sr,target_sr=24000),np.zeros(7200,dtype=np.float32)]; tot+=len(y)/sr
            hours=sum(i.file_size for i in L)*np.mean(ratio)/3600
            y=np.concatenate(out)
            f0,_,_=librosa.pyin(librosa.resample(y,orig_sr=24000,target_sr=16000),fmin=60,fmax=400,sr=16000)
            name='bd_%s_%d'%(tag,n)
            print(name,'dir=',g,'clips',len(L),'hours',round(float(hours),1),'sr',sr,'pitch',round(float(np.nanmedian(f0))),'ex',L[0].filename)
            sf.write('/tmp/a.wav',y,24000)
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-b:a','96k','tts-voice-search/samples/%s.mp3'%name],check=True)
        os.system('rm -rf '+d)
    except Exception as e: print('ERR',ds,repr(e))

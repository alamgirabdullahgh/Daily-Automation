import glob, os, wave, collections, subprocess, random
random.seed(1)
MALE = ['ban_00737','ban_01232','ban_02194','ban_00779','ban_01701']
by = collections.defaultdict(list)
for f in glob.glob('/tmp/d/wavs/*.wav'):
    k = '_'.join(os.path.basename(f).split('_')[:2])
    if k in MALE:
        w = wave.open(f); d = w.getnframes()/w.getframerate()
        if 4 <= d <= 9: by[k].append(f)
os.makedirs('tts-data/clips', exist_ok=True)
for k in MALE:
    pick = random.sample(by[k], 4)
    lst = '/tmp/list.txt'
    with open(lst, 'w') as o:
        for p in pick: o.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,
                    '-af','loudnorm=I=-18','-ar','24000','-b:a','96k',f'tts-data/clips/{k}.mp3'], check=True)
    print(k, [os.path.basename(p) for p in pick])

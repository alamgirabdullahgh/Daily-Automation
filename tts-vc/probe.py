# SUST ডেটা-সেটের গঠন দেখা
import subprocess, zipfile, glob, collections, os
subprocess.run(['kaggle','datasets','download','tonmoydaa/sust-tts','-p','/tmp/s'], check=True)
z = zipfile.ZipFile(glob.glob('/tmp/s/*.zip')[0])
names = z.namelist()
other = [n for n in names if not n.lower().endswith('.wav')]
print('files', len(names), 'other', other[:20])
for n in other[:8]:
    print('=====', n, z.getinfo(n).file_size)
    print(z.read(n)[:1500].decode('utf-8', 'replace'))
spk = collections.Counter('_'.join(os.path.basename(n).split('_')[:2]) for n in names if n.lower().endswith('.wav'))
print('speakers', len(spk), spk.most_common(30))

set -e
mkdir -p /tmp/d && cd /tmp/d
wget -q https://openslr.org/resources/37/bn_bd.zip -O bn_bd.zip || wget -q https://us.openslr.org/resources/37/bn_bd.zip -O bn_bd.zip
unzip -q bn_bd.zip
find . -maxdepth 2 | head -20
F=$(find . -name 'line_index*' | head -1); echo "INDEX: $F"; head -3 "$F"
echo "--- utterances per speaker prefix (first 3 letters of file id)"
cut -f1 "$F" | sed 's/_.*//' | sort | uniq -c | sort -rn | head -20
echo "--- utterances per speaker id (prefix_number)"
cut -f1 "$F" | awk -F_ '{print $1"_"$2}' | sort | uniq -c | sort -rn | head -20
echo "--- total wavs / hours"
find . -name '*.wav' | wc -l
python3 - <<'PY'
import glob,wave,collections
d=collections.defaultdict(float);n=collections.Counter()
for f in glob.glob('/tmp/d/**/*.wav',recursive=True):
    import os
    try:
        w=wave.open(f);dur=w.getnframes()/w.getframerate()
    except Exception: continue
    k=os.path.basename(f).split('_')[0]+'_'+os.path.basename(f).split('_')[1]
    d[k]+=dur;n[k]+=1
for k,v in sorted(d.items(),key=lambda x:-x[1])[:15]: print(k,n[k],'files',round(v/3600,2),'hours')
print('TOTAL hours',round(sum(d.values())/3600,2))
PY

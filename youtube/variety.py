# একই ছাঁচ আটকানোর যাচাই (মালিকের নির্দেশ ২০২৭-০১-০১)। publish.py চালায়।
# videos/NNN-নাম/variety.json: {"story": "story9.py", "place": "", "form": "", "camera": "", "style": "", "ending": ""}
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ("place", "form", "camera", "style", "ending")

def sounds(story):
    names = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(HERE, "sounds", "*.ogg"))}
    code = open(os.path.join(HERE, story), encoding="utf-8").read()
    return {n for n in re.findall(r"""["'](\w+)["']""", code) if n in names}

def check(folder):
    me = os.path.abspath(folder); f = os.path.join(me, "variety.json")
    if not os.path.exists(f): return ["variety.json নেই"]
    v = json.load(open(f, encoding="utf-8"))
    bad = [f"variety.json-এ ফাঁকা: {k}" for k in ("story",) + KEYS if not v.get(k)]
    if bad: return bad
    code = open(os.path.join(HERE, v["story"]), encoding="utf-8").read()
    if re.search(r"^\s*(from|import)\s+(story\d*|stick)\b", code, re.M): bad.append("আগের গল্পের আঁকার কোড ধার করা যাবে না")
    # আগের তিনটি ভিডিও (ফোল্ডারের নম্বর অনুযায়ী)
    prev = sorted(d for d in glob.glob(os.path.join(HERE, "videos", "*")) if os.path.basename(d) < os.path.basename(me))[-3:]
    old = set()
    for d in prev:
        g = os.path.join(d, "variety.json")
        if not os.path.exists(g): continue
        o = json.load(open(g, encoding="utf-8"))
        bad += [f"{k} একই: {os.path.basename(d)}" for k in KEYS if o.get(k, "").strip().lower() == v[k].strip().lower()]
        old |= sounds(o["story"])
    new = sounds(v["story"]) - old
    if len(new) < 3: bad.append(f"আগের ভিডিওতে না-থাকা শব্দ লাগবে অন্তত ৩টি, আছে {len(new)}টি: {sorted(new)}")
    return bad

if __name__ == "__main__":
    b = check(sys.argv[1]); print("\n".join(b) or "OK"); sys.exit(1 if b else 0)

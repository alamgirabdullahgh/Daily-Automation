import itertools, collections, traceback
from datasets import load_dataset, Audio
CANDS = [
  ("psdn-ai/numo-indic-speech", "bengali", "train"),
  ("SUST-CSE-Speech/SUBAK.KO", None, "train"),
  ("bengaliAI/CommonVoiceBangla", None, "train"),
]
N = 400
for name, cfg, split in CANDS:
    print("=== ", name, cfg, flush=True)
    try:
        ds = load_dataset(name, cfg, split=split, streaming=True) if cfg else load_dataset(name, split=split, streaming=True)
        ds = ds.cast_column("audio", Audio(decode=False)) if "audio" in (ds.features or {}) else ds
        print("features:", list((ds.features or {}).keys()))
        g = collections.Counter(); rows = 0
        for ex in itertools.islice(ds, N):
            rows += 1
            gen = ex.get("gender") or ex.get("speaker_gender") or ex.get("sex") or "?"
            g[str(gen)] += 1
            if rows == 1:
                print("example keys/values:", {k:(str(v)[:60]) for k,v in ex.items() if k!="audio"})
        print("rows sampled:", rows, "gender:", dict(g))
    except Exception as e:
        print("FAILED:", type(e).__name__, str(e)[:300])

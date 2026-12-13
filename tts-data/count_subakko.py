import collections, csv, sys
from huggingface_hub import hf_hub_download, list_repo_files
files = [f for f in list_repo_files("SUST-CSE-Speech/SUBAK.KO", repo_type="dataset") if f.lower().endswith(".tsv")]
print("tsv files:", files)
cnt = collections.Counter(); chars = collections.Counter()
for f in files:
    p = hf_hub_download("SUST-CSE-Speech/SUBAK.KO", f, repo_type="dataset")
    with open(p, encoding="utf-8") as fh:
        rd = csv.reader(fh, delimiter="\t"); head = next(rd)
        print(f, "header:", head)
        for row in rd:
            d = dict(zip(head, row)); fp = d.get("file_path") or row[0]
            spk = fp.split('/')[-1].split('_page')[0]
            spk = '_'.join(spk.split('_')[:2])
            cnt[spk] += 1
            chars[spk] += len(d.get("transcription", ""))
print("total clips:", sum(cnt.values()), "speakers:", len(cnt))
m = [(k, v) for k, v in cnt.items() if k.startswith("TNM")]
f = [(k, v) for k, v in cnt.items() if k.startswith("TNF")]
print("male speakers:", len(m), "clips:", sum(v for _, v in m), "| female speakers:", len(f), "clips:", sum(v for _, v in f))
print("top male speakers (clips, transcript chars):")
for k, v in sorted(m, key=lambda x: -x[1])[:12]: print(k, v, chars[k])

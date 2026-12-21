
# ---- ব্যাচ: প্রতিটি বাক্যের আলাদা অডিও, প্রতি ক্লিপের পর মেটাডেটা লেখা (আটকালে আগেরগুলো থাকবে) ----
sr = 24000
os.makedirs('/kaggle/working/clips', exist_ok=True)
meta = open('/kaggle/working/clips/metadata.csv', 'w', encoding='utf-8')
ok = fail = 0
for i, p in enumerate(SENTENCES, 1):
    t = time.time()
    try:
        try:
            a = model.generate(text=p, ref_audio=ref, ref_text=REF_TEXT, language="bn")
        except TypeError:
            a = model.generate(text=p, ref_audio=ref, ref_text=REF_TEXT)
        a = a[0]
        a = a.detach().cpu().numpy() if hasattr(a, 'detach') else np.asarray(a)
        a = a.astype(np.float32).reshape(-1)
        dur = len(a) / sr
        if dur < 1.0 or dur > 25 or not np.isfinite(a).all():
            raise ValueError(f'অদ্ভুত দৈর্ঘ্য {dur:.1f}s')
        name = f'{i:05d}.flac'
        sf.write('/kaggle/working/clips/' + name, a, sr, format='FLAC')
        meta.write(f'{name}|{p}|{dur:.2f}\n'); meta.flush(); ok += 1
        print(f'{i}/{len(SENTENCES)} ok {dur:.1f}s in {time.time()-t:.1f}s | মোট ঠিক {ok}, বাদ {fail} | {time.time()-T0:.0f}s', flush=True)
    except Exception as e:
        fail += 1
        print(f'{i}/{len(SENTENCES)} বাদ: {repr(e)[:120]}', flush=True)
meta.close()
subprocess.run(['tar', '-cf', '/kaggle/working/clips.tar', '-C', '/kaggle/working', 'clips'])
shutil.rmtree('/kaggle/working/clips'); os.remove(ref)
print('DONE', ok, fail, flush=True)

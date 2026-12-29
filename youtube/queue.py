# সারির পরের ভিডিও বাছে: videos/NNN-নাম/queue.txt (ভেতরে রেন্ডার ফাইলের নাম) আছে, published.txt নেই।
import glob, os
for q in sorted(glob.glob("youtube/videos/*/queue.txt")):
    d = os.path.dirname(q)
    if not os.path.exists(os.path.join(d, "published.txt")):
        print(f"folder={os.path.basename(d)}\nstory={open(q).read().strip()}"); break
else:
    print("folder=")

# frames.py ও study.py চালিয়ে ফল (লেখা ও ছবি) তালাবদ্ধ করে অস্থায়ী ব্রাঞ্চে রাখে।
import base64, os, subprocess
with open("out.txt", "w") as o:
    for s in ("frames.py", "study.py"): subprocess.run(["python3", "youtube/" + s], stdout=o, stderr=subprocess.STDOUT)
open("cert.pem", "wb").write(base64.b64decode(os.environ["CERT"]))
subprocess.run("tar czf f.tgz out.txt $(ls *_*.jpg 2>/dev/null) && python3 youtube/frames_push.py", shell=True, check=True)

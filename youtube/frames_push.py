# ছবিগুলো তালাবদ্ধ করে অস্থায়ী youtube-frames ব্রাঞ্চে রাখে (রিপো পাবলিক, তাই খোলা রাখা নয়)।
import subprocess
def sh(c): subprocess.run(c, shell=True, check=True)
sh("openssl smime -encrypt -binary -aes-256-cbc -outform DER -in f.tgz -out /tmp/f.enc cert.pem")
sh("git checkout -q --orphan youtube-frames && git rm -rqf . && cp /tmp/f.enc . && git add f.enc")
sh("git -c user.name=bot -c user.email=bot@users.noreply.github.com commit -qm 'frames [skip ci]' && git push -qf origin youtube-frames")

import os, json, time, subprocess, urllib.request, urllib.parse, urllib.error
e = os.environ
B = '5152133250894117151'
SECRETS = [e['CID2'], e['CSEC2'], e['RT2']]
out = open('blog-posts/result.txt', 'w')
def push():
    subprocess.run('git add blog-posts/result.txt && git commit -qm progress && git pull --rebase -q; git push -q', shell=True, timeout=60)
def P(*a):
    s = ' '.join(str(x) for x in a)
    for k in SECRETS:
        if k: s = s.replace(k, '***')
    print(s); out.write(s + '\n'); out.flush()
def call(u, d=None, h={}, m=None):
    with urllib.request.urlopen(urllib.request.Request(u, data=d, headers=h, method=m), timeout=40) as r:
        return json.loads(r.read() or b'{}')
t = call('https://oauth2.googleapis.com/token', urllib.parse.urlencode({'client_id': e['CID2'], 'client_secret': e['CSEC2'], 'refresh_token': e['RT2'], 'grant_type': 'refresh_token'}).encode())['access_token']
h = {'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json'}
base = f'https://www.googleapis.com/blogger/v3/blogs/{B}/posts'
existing = {}
tok = None
while True:
    d = call(base + '?fetchBodies=true&maxResults=100&fetchImages=false' + ('&pageToken=' + tok if tok else ''), h=h)
    for p in d.get('items', []): existing[p['title']] = p
    tok = d.get('nextPageToken')
    if not tok: break
P('আগে থেকে পোস্ট:', len(existing)); push()
posts = json.load(open('blog-posts/posts.json', encoding='utf8'))
ok = 0
for p in posts:
    old = existing.get(p['title'])
    if old and ('class="bk"' in old.get('content', '') or "class='bk'" in old.get('content', '')):
        P('SKIP (বইয়ের পোস্ট)', p['title']); continue
    body = json.dumps({'title': p['title'], 'content': p['content']}, ensure_ascii=False).encode('utf8')
    for attempt in range(2):
        try:
            r = call(base + ('/' + old['id'] if old else ''), body, h, 'PUT' if old else 'POST')
            P('OK', 'আপডেট' if old else 'নতুন', p['title'], r.get('url')); ok += 1; break
        except urllib.error.HTTPError as ex:
            P('ERR', ex.code, p['title'], ex.read()[:200].decode('utf8', 'ignore').replace('\n', ' '))
            if ex.code in (429, 403, 500, 503): time.sleep(15)
            else: break
        except Exception as ex:
            P('ERR', p['title'], str(ex)[:150]); time.sleep(5)
    push(); time.sleep(3)
P('সফল', ok, '/', len(posts))

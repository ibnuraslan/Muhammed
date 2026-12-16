import sys, re, json, html, time, urllib.request, concurrent.futures as cf, os
ids=json.load(open(sys.argv[1])); out=sys.argv[2]
done={}
if os.path.exists(out): done=json.load(open(out))
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(u, timeout=60).read().decode('utf8','replace')
        except Exception: time.sleep(3*(i+1))
    return ''
def parse(item):
    k,(path,title)=item
    h=get('https://bigsoundbank.com'+path)
    if not h: return k,None
    h2=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S)
    t=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',h2)).split())
    lic=re.search(r'License (.{0,80}?) \( More information',t)
    g=lambda rx: (re.search(rx,t).group(1).strip() if re.search(rx,t) else '')
    desc=re.search(r'Make a donation (.{0,400}?) Listen ',t)
    mp3=re.search(r"/UPLOAD/mp3/\d+\.mp3",h)
    return k,dict(path=path,title=title,licence=lic.group(1) if lic else '',length=g(r'Length : ([\d:]+)'),
        ucs=g(r'UCS Category : (.*?) Type :'),type=g(r'Type : (.*?) Channels'),channels=g(r'Channels : (\w+)'),
        author=g(r'Author : (.*?) Sound number'),desc=desc.group(1) if desc else '',mp3=mp3.group(0) if mp3 else '')
todo=[(k,v) for k,v in sorted(ids.items()) if k not in done]
with cf.ThreadPoolExecutor(3) as ex:
    for i,(k,r) in enumerate(ex.map(parse,todo)):
        if r: done[k]=r
        if i%200==0: json.dump(done,open(out,'w')); print(i,len(done),flush=True)
json.dump(done,open(out,'w')); print('done',len(done))

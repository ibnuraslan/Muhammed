import sys, re, json, time, html, os, urllib.request, concurrent.futures as cf
base='https://opengameart.org'
lst=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out=sys.argv[2]; cache=sys.argv[3]; os.makedirs(cache,exist_ok=True)
def get(path):
    fn=os.path.join(cache,path.strip('/').replace('/','_'))
    if os.path.exists(fn): return open(fn,encoding='utf8').read()
    for i in range(3):
        try:
            h=urllib.request.urlopen(base+path, timeout=60).read().decode('utf8','replace')
            open(fn,'w',encoding='utf8').write(h); return h
        except Exception: time.sleep(3)
    return ''
def field(h,name):
    m=re.search(r'field-name-'+name+r'\b.*?(?=<div class="field field-name-|<ul class="links)',h,re.S)
    return m.group(0) if m else ''
def parse(path):
    h=get(path)
    if not h: return {'path':path,'err':1}
    t=re.search(r'property="dc:title"><h2>(.*?)</h2>',h)
    lics=re.findall(r"class='license-name'>([^<]+)<",field(h,'field-art-licenses'))
    tags=re.findall(r'>([^<]+)</a>',field(h,'field-art-tags'))
    files=re.findall(r'<a href="(https://opengameart\.org/sites/default/files/[^"]+)" type="[^"]*length=(\d+)"',field(h,'field-art-files'))
    auth=re.search(r'href="/users/([^"]+)"',field(h,'author-submitter'))
    body=re.sub(r'<[^>]+>',' ',field(h,'body'))
    return {'path':path,'title':html.unescape(t.group(1).strip()) if t else path,'licenses':lics,'tags':[html.unescape(x) for x in tags],
            'files':files,'author':auth.group(1) if auth else '','desc':html.unescape(' '.join(body.split()))[:600]}
with cf.ThreadPoolExecutor(3) as ex: res=list(ex.map(parse,lst))
json.dump(res,open(out,'w'),indent=0)
print(len(res), sum(1 for r in res if r.get('err')))

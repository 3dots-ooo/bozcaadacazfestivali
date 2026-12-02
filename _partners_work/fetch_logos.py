import re, os, json, urllib.request, urllib.parse, hashlib
SITES={'voxvil':['https://voxvil.com','https://www.voxvil.com'],
 'wilusatur':['https://www.wilusatur.com','https://wilusatur.com','https://www.wilusatur.com.tr','https://wilusatur.com.tr'],
 'artfulliving':['https://www.artfulliving.com.tr','https://artfulliving.com.tr'],
 'oksijen':['https://www.gazeteoksijen.com','https://gazeteoksijen.com'],
 'iticket':['https://www.iticket.com.tr','https://iticket.com.tr'],
 'comertdinleme':['https://generouslistening.org','https://www.generouslistening.org']}
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/124 Safari/537.36'}
def get(u, t=20):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t); return r.geturl(), r.read()
log={}
for key,urls in SITES.items():
    out=f'_partners_work/web/{key}'; os.makedirs(out,exist_ok=True); log[key]={'tried':urls}
    html=None
    for u in urls:
        try:
            final,body=get(u); html=body.decode('utf-8','replace'); log[key]['home']=final; break
        except Exception as e: log[key].setdefault('errors',[]).append(f'{u}: {e}')
    if not html: continue
    open(f'{out}/home.html','w').write(html[:400000])
    cands=[]
    for m in re.finditer(r'<img\b[^>]*>', html, re.I):
        tag=m.group(0)
        if re.search(r'logo', tag, re.I):
            for attr in ('src','data-src','data-lazy-src','srcset'):
                mm=re.search(attr+r'="([^"]+)"', tag, re.I)
                if mm: cands.append(mm.group(1).split(',')[0].split(' ')[0])
    for pat in (r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', r'<link[^>]+rel="apple-touch-icon[^"]*"[^>]+href="([^"]+)"', r'<link[^>]+rel="icon"[^>]+href="([^"]+)"', r'(https?://[^"\'\s>]+logo[^"\'\s>]*\.(?:svg|png|webp|jpg))', r'["\'](/[^"\'\s>]*logo[^"\'\s>]*\.(?:svg|png|webp|jpg))'):
        cands += re.findall(pat, html, re.I)
    seen=[]; saved=[]
    for c in cands:
        u=urllib.parse.urljoin(log[key]['home'], c.replace('&amp;','&'))
        if u in seen or u.startswith('data:'): continue
        seen.append(u)
        if len(saved)>=12: break
        try:
            _,data=get(u)
            if len(data)<200: continue
            ext=os.path.splitext(urllib.parse.urlparse(u).path)[1][:5] or '.bin'
            fn=f'{out}/{len(saved)+1:02d}{ext}'; open(fn,'wb').write(data); saved.append({'file':fn,'url':u,'bytes':len(data)})
        except Exception as e: log[key].setdefault('errors',[]).append(f'{u}: {e}')
    # inline svg logos
    for i,m in enumerate(re.finditer(r'<svg\b[^>]*>.*?</svg>', html, re.S|re.I)):
        s=m.group(0)
        if re.search(r'logo', s[:400], re.I) and len(s)<60000:
            fn=f'{out}/inline-{i}.svg'; open(fn,'w').write(s); saved.append({'file':fn,'url':'inline','bytes':len(s)})
    log[key]['saved']=saved
json.dump(log, open('_partners_work/web/log.json','w'), indent=1)

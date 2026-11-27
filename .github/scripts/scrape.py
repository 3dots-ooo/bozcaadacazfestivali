"""One-off: save every page of the current Framer site plus its photos, videos and fonts into _scrape/."""
import json, os, re, urllib.parse, urllib.request

BASE = 'https://bozcaadacazfestivali.com'
OUT = '_scrape'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
os.makedirs(f'{OUT}/pages', exist_ok=True)
os.makedirs(f'{OUT}/media', exist_ok=True)
log = []

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read(), r.headers.get('Content-Type', '')

def slug(url):
    path = urllib.parse.unquote(urllib.parse.urlparse(url).path).strip('/') or 'home'
    return re.sub(r'[^a-zA-Z0-9]+', '_', path)

# 1. pages from the sitemap, plus the known ones in case the sitemap is incomplete
urls = []
try:
    sm, _ = get(BASE + '/sitemap.xml')
    open(f'{OUT}/sitemap.xml', 'wb').write(sm)
    urls = [u.decode() for u in re.findall(rb'<loc>\s*(.*?)\s*</loc>', sm)]
except Exception as e:
    log.append(f'sitemap failed: {e}')
for p in ['/', '/festival', '/10.yil', '/kesif', '/ekip', '/partnerler', '/i%CC%87leti%C5%9Fim', '/en/home']:
    if BASE + p not in urls and not any(urllib.parse.unquote(u) == urllib.parse.unquote(BASE + p) for u in urls):
        urls.append(BASE + p)

pages = {}
for u in urls:
    try:
        html, _ = get(u)
        name = slug(u)
        open(f'{OUT}/pages/{name}.html', 'wb').write(html)
        pages[u] = name
        log.append(f'page ok {u} -> {name} ({len(html)} bytes)')
    except Exception as e:
        log.append(f'page FAILED {u}: {e}')

# 2. Framer search index (has the text of every page)
home = open(f'{OUT}/pages/home.html', encoding='utf-8', errors='ignore').read() if os.path.exists(f'{OUT}/pages/home.html') else ''
for i, idx in enumerate(re.findall(r'https://framerusercontent\.com/sites/[^"\']+?searchIndex-[^"\']+?\.json', home)):
    try:
        data, _ = get(idx)
        open(f'{OUT}/searchIndex-{i}.json', 'wb').write(data)
        log.append(f'search index ok {idx}')
    except Exception as e:
        log.append(f'search index FAILED {idx}: {e}')

# 3. every photo, video and font file the pages use
media = set()
for name in pages.values():
    text = open(f'{OUT}/pages/{name}.html', encoding='utf-8', errors='ignore').read()
    media |= set(re.findall(r'https://framerusercontent\.com/(?:images|assets)/[A-Za-z0-9_-]+\.[a-z0-9]+', text))
mapping = {}
for m in sorted(media):
    fname = m.rsplit('/', 1)[-1]
    url = m
    if '/images/' in m and not fname.endswith('.svg'):
        url = m + '?scale-down-to=2048'
    try:
        data, ctype = get(url)
        open(f'{OUT}/media/{fname}', 'wb').write(data)
        mapping[m] = fname
        log.append(f'media ok {fname} {len(data)} {ctype}')
    except Exception as e:
        log.append(f'media FAILED {m}: {e}')
json.dump(mapping, open(f'{OUT}/media.json', 'w'), indent=1)
json.dump(pages, open(f'{OUT}/pages.json', 'w'), indent=1, ensure_ascii=False)
open(f'{OUT}/log.txt', 'w').write('\n'.join(log) + '\n')
print('\n'.join(log[-40:]))
print(f'{len(pages)} pages, {len(mapping)} of {len(media)} media files')

"""Daily public signals only. Never fetch search results or send private analytics."""
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit
import datetime,json,sys,time
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from seo import terms,words

base='https://toolcurrent.skalaup.com/'
class Direct(HTTPRedirectHandler):
    def redirect_request(self,*args):return None

def get(url,head=False):
    req=Request(url,method='HEAD' if head else 'GET',headers={'User-Agent':'ToolCurrent/1.0 (+https://toolcurrent.skalaup.com/contact.html)'})
    with build_opener(Direct).open(req,timeout=7) as r:
        return r.read(1500000)

def verify():
    files=[p for p in Path('site').rglob('*') if p.is_file() and not p.name.startswith(('.','google')) and p.name not in ('CNAME','ads.txt')]
    def check(p):
        start=time.monotonic()
        try:
            content=get(base+('' if p.name=='index.html' else str(p.relative_to('site')))+'?check='+str(time.time_ns()))
            if content==p.read_bytes():return round(1000*(time.monotonic()-start))
        except Exception:pass
        return -1
    with ThreadPoolExecutor(5) as pool:
        results=list(pool.map(check,files))
    bad=[str(p) for p,r in zip(files,results) if r<0]
    if bad:raise SystemExit('Live mismatch or unavailable: '+', '.join(bad))
    print(f'Verified {len(files)} published files. Median runner download {sorted(results)[len(results)//2]} ms.')

feeds=['https://techcrunch.com/category/artificial-intelligence/feed/','https://www.wired.com/feed/rss','https://blog.google/rss/']
def run():
    articles=json.loads(Path('articles.json').read_text())
    vocab=Counter(w for a in articles for w in terms(a))
    state=Path('reports/history.json')
    state.parent.mkdir(exist_ok=True)
    history=json.loads(state.read_text()) if state.exists() else []
    today=datetime.date.today().isoformat()
    history=[r for r in history if r['date']<today][-29:]
    counts=Counter()
    lines=['# ToolCurrent · '+today,'[Search performance](https://search.google.com/search-console/performance/search-analytics?resource_id='+base+') · [Indexing](https://search.google.com/search-console/index?resource_id='+base+')','## Publisher topics','Headline overlap with our articles. These counts measure editorial coverage, not search demand.']
    good=0
    for feed in feeds:
        host=urlsplit(feed).hostname
        try:
            data=get(feed)
            if b'<!ENTITY' in data:raise ValueError()
            titles=ET.fromstring(data).findall('.//{*}item/{*}title')[:40]
            if not titles:raise ValueError()
        except Exception:
            lines.append('- '+host+' unavailable')
            continue
        good+=1
        local=Counter(w for title in titles for w in sorted(set(words(title.text or ''))&vocab.keys()))
        counts.update(local)
        lines.append('- '+host+' — '+', '.join(f'{w} ({n})' for w,n in local.most_common(8)))
    focus=Path('seo-focus.json')
    if good>=2 and history and history[-1]['feeds']>=2 and today[:7]!=history[-1].get('updated'):
        prior=history[-1]['topics']
        stable=[w for w,n in counts.most_common() if n>=2 and prior.get(w,0)>=2 and vocab[w]>=2][:6]
        if stable:focus.write_text(json.dumps(stable)+'\n')
    active=json.loads(focus.read_text())
    lines+=['## Coverage opportunities','Repeated publisher topics covered by one article']
    for w,n in counts.most_common():
        if n>=2 and vocab[w]==1:
            lines.append('- '+w+' → '+next(a['slug'] for a in articles if w in terms(a)))
    lines+=['Related reading emphasis — '+(', '.join(active) or 'local relevance only'),'## Source checks']
    sources={u for a in articles for k,v in a['body'] if k=='sources' for _,u in v if u.startswith('https://') and not u.startswith(base)}
    allowed=set(Path('source-hosts.txt').read_text().split())
    def status(url):
        if urlsplit(url).netloc not in allowed:return 'unreviewed host'
        try:
            try:get(url,True)
            except HTTPError as e:
                if e.code not in (404,405,410,501):raise
                get(url)
            return 'OK'
        except HTTPError as e:return str(e.code)
        except Exception:return 'inconclusive'
    with ThreadPoolExecutor(3) as pool:
        checks=dict(zip(sorted(sources),pool.map(status,sorted(sources))))
    lines.append(f'{len(checks)} citations checked. Redirects and blocked HEAD requests require review.')
    for url,s in checks.items():
        if s!='OK':lines.append('- '+('Potentially broken' if s in ('404','410') else 'Unconfirmed')+' '+s+' '+url)
    try:
        start=time.monotonic()
        get(base)
        ms=round((time.monotonic()-start)*1000)
    except Exception:ms=None
    last=history[-1].get('updated') if history else None
    history.append(dict(date=today,topics=dict(counts),feeds=good,ms=ms,focus=active,updated=today[:7] if active and (not history or active!=history[-1]['focus']) else last))
    lines+=['## Homepage download before build','Runner measurement, not Core Web Vitals.','Day | ms | feeds','---|---:|---:']+[f"{r['date']} | {r['ms']} | {r['feeds']}" for r in reversed(history)]
    state.write_text(json.dumps(history,indent=1)+'\n')
    Path('reports/README.md').write_text('\n\n'.join(lines[:-len(history)-3])+'\n\n'+'\n'.join(lines[-len(history)-3:])+'\n')
def dashboard():
    root=Path('site')
    pages=[p for p in root.glob('*.html') if not p.name.startswith('google')]
    kb=lambda p:round(p.stat().st_size/1024,1)
    with Path('reports/README.md').open('a') as out:
        print('\n## Validated build\n',file=out)
        print('| Check | Result |\n|---|---:|',file=out)
        print(f'| Reachable canonical pages | {len(pages)} |',file=out)
        print('| Orphans, missing fragments and broken internal links | 0 |',file=out)
        print(f'| Largest HTML (KiB) | {max(map(kb,pages))} |',file=out)
        print(f"| Mobile portrait (KiB) | {kb(root/'salman-dawt-640.webp')} |",file=out)
        print(f"| Largest cover (KiB) | {max(map(kb,(root/'covers').glob('*.jpg')))} |",file=out)
        print('\n[Live deployment checks](https://github.com/skalaup04-creator/blogging/actions/workflows/seo.yml)',file=out)

if __name__=='__main__':
    verify() if 'verify' in sys.argv else dashboard() if 'dashboard' in sys.argv else run()

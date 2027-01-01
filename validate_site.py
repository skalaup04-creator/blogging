from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
from collections import Counter
import json,xml.etree.ElementTree as ET,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'site')
class Doc(HTMLParser):
 def __init__(self):
  super().__init__(); self.tags=[]; self.title=''; self.in_title=False; self.in_ld=False; self.ld=[]
 def handle_starttag(self,t,a):
  a=dict(a); self.tags.append((t,a))
  if t=='title': self.in_title=True
  if t=='script' and a.get('type')=='application/ld+json': self.in_ld=True
 def handle_endtag(self,t):
  if t=='title': self.in_title=False
  if t=='script': self.in_ld=False
 def handle_data(self,d):
  if self.in_title:self.title+=d
  if self.in_ld:self.ld.append(json.loads(d))
errors=[]; titles=[]
for path in root.glob('*.html'):
 if path.name.startswith('google'):continue
 s=Doc();s.feed(path.read_text());titles.append(s.title)
 if sum(t=='h1' for t,a in s.tags)!=1:errors.append((path.name,'H1'))
 for t,a in s.tags:
  for key in ('href','src'):
   v=a.get(key,'');u=urlparse(v)
   if not v or u.scheme or v.startswith('#'): continue
   if not (root/u.path).exists(): errors.append((path.name,'broken',v))
  if a.get('property')=='og:image':
   u=urlparse(a['content'])
   if not (root/u.path.lstrip('/')).exists():errors.append((path.name,'image'))
  if t=='link' and a.get('rel')=='canonical':
   expected='https://toolcurrent.skalaup.com/'+('' if path.name=='index.html' else path.name)
   if a.get('href')!=expected: errors.append((path.name,'canonical'))
for fn in ('sitemap.xml','feed.xml'): ET.parse(root/fn)
urls=[n.text for n in ET.parse(root/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(titles)
assert len(set(titles))==len(titles)
assert not errors,errors
print(f'{len(titles)} indexable pages; unique titles; all relative links and social cover paths resolve; XML and JSON-LD parse.')

from urllib.parse import urljoin
base='https://toolcurrent.skalaup.com/'
assert (root/'CNAME').read_text().strip()==urlparse(base).hostname
assert (root/'robots.txt').read_text().strip()=='User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml'
docs={}
descs=set()
for path in root.glob('*.html'):
 if path.name.startswith('google'):continue
 url=base+('' if path.name=='index.html' else path.name)
 doc=Doc()
 doc.feed(path.read_text())
 docs[url]=doc
 assert path.stat().st_size<120000,path
 assert [a.get('href') for t,a in doc.tags if a.get('rel')=='canonical']==[url],url
 meta={a.get('name'):a.get('content','') for t,a in doc.tags if t=='meta'}
 assert 'width=device-width' in meta['viewport'] and meta['robots'].startswith('index,follow'),url
 assert meta['description'].strip() and meta['description'] not in descs,url
 descs.add(meta['description'])
 assert doc.title.strip() and any(a.get('src','').startswith('./app.js') for t,a in doc.tags),url
 for t,a in doc.tags:
  if t=='img':
   assert {'alt','width','height'}<=a.keys(),url
assert len(docs)>=31 and set(urls)==set(docs)
seen={base}
todo=[base]
while todo:
 url=todo.pop()
 for t,a in docs[url].tags:
  if t!='a':continue
  u=urlparse(urljoin(url,a.get('href','')))
  if u.hostname!=urlparse(base).hostname:continue
  target=u._replace(query='',fragment='').geturl()
  if target.startswith(base+"covers/") and (root/u.path.lstrip("/")).is_file():continue
  if target==base+'feed.xml':continue
  assert target in docs,(url,target)
  if u.fragment:assert any(b.get('id')==u.fragment for _,b in docs[target].tags),(url,u.fragment)
  if target not in seen:
   seen.add(target)
   todo.append(target)
assert seen==set(docs),set(docs)-seen
for image in (root/'covers').glob('*.jpg'):
 assert image.stat().st_size<180000,image
assert (root/'salman-dawt-640.webp').stat().st_size<100000
print('Sitemap, directives, metadata, image budgets, fragments and homepage reachability passed.')


# Check shared metadata and AI discovery against actual canonical pages.
import re
from datetime import date
article_source=json.loads((Path(__file__).parent/'articles.json').read_text())
article_urls={base+a['slug']+'.html':a.get('modified') or a['date'] for a in article_source}
for u,doc in docs.items():
 props={a.get('property'):a.get('content','') for t,a in doc.tags if t=='meta'}
 meta={a.get('name'):a.get('content','') for t,a in doc.tags if t=='meta'}
 assert props['og:url']==u and props['og:title']==doc.title,u
 assert props['og:description']==meta['description'],u
 assert props['og:type']==('article' if u in article_urls else 'website'),u
 assert meta['twitter:card']=='summary_large_image',u
 assert meta['twitter:title']==props['og:title'] and meta['twitter:description']==props['og:description'] and meta['twitter:image']==props['og:image'],u
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
for entry in ET.parse(root/'sitemap.xml').getroot().findall('s:url',ns):
 u=entry.findtext('s:loc',namespaces=ns)
 last=entry.findtext('s:lastmod',namespaces=ns)
 assert (last==date.fromisoformat(article_urls[u]).isoformat() if u in article_urls else last is None),u
llms=(root/'llms.txt').read_text(encoding='utf-8')
assert llms.startswith('# ToolCurrent\n\n> ') and 'Salman Dawt is a blogger' in llms
links=re.findall(r'\]\((https://[^)]+)\)',llms)
assert len(links)==len(set(links))
assert set(links)==set(docs)|{base+'sitemap.xml',base+'feed.xml'},set(docs)-set(links)
assert '<strong>Salman Dawt</strong><span>Blogger</span>' in (root/'index.html').read_text()
assert '"jobTitle": "Blogger"' in (root/'author.html').read_text()
print('Open Graph, X Cards, article sitemap dates, complete llms.txt links and Blogger designation passed.')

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
   if not (root/u.path.removeprefix('/blogging/')).exists():errors.append((path.name,'image'))
  if t=='link' and a.get('rel')=='canonical':
   expected='https://skalaup04-creator.github.io/blogging/'+('' if path.name=='index.html' else path.name)
   if a.get('href')!=expected: errors.append((path.name,'canonical'))
for fn in ('sitemap.xml','feed.xml'): ET.parse(root/fn)
urls=[n.text for n in ET.parse(root/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(titles)
assert len(set(titles))==len(titles)
assert not errors,errors
print(f'{len(titles)} indexable pages; unique titles; all relative links and social cover paths resolve; XML and JSON-LD parse.')

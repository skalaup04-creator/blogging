#!/usr/bin/env python3
"""Generate the static ToolCurrent journal; all content lives in articles.json."""
from pathlib import Path
import json, html, datetime, shutil, argparse
from xml.sax.saxutils import escape as xml_escape
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--base',default='https://skalaup04-creator.github.io/blogging')
ap.add_argument('--output',default='site')
args=ap.parse_args()
base=args.base.rstrip('/')
out=ROOT/args.output
out.mkdir(parents=True,exist_ok=True)
articles=json.loads((ROOT/'articles.json').read_text())
categories=list(dict.fromkeys(a['category'] for a in articles))
e=html.escape
def header():
    return '''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="shell nav"><a class="wordmark" href="./index.html" aria-label="ToolCurrent home"><span class="mark">T<span>.</span></span>ToolCurrent<span class="logo-period">.</span></a><nav aria-label="Main navigation"><a href="./index.html#articles">Articles</a><a href="./index.html?category=AI+workflows#articles">AI workflows</a><a href="./index.html?category=Software+guides#articles">Software guides</a><a href="./index.html?category=Tool+comparisons#articles">Comparisons</a><a href="./index.html?category=Future+tech#articles">Future tech</a></nav><button class="theme-btn" id="theme" type="button" aria-label="Switch color theme" title="Switch color theme">◐</button></div></header>'''
def footer():
    return '''<footer><div class="shell foot"><div><a class="wordmark" href="./index.html"><span class="mark">T<span>.</span></span>ToolCurrent<span class="logo-period">.</span></a><p>Practical AI and technology for everyday work.</p></div><div class="footlinks"><a href="./about.html">About</a><a href="./editorial.html">Editorial policy</a><a href="./privacy.html">Privacy</a><a href="./feed.xml">RSS</a></div></div><div class="shell footnote">© 2026 ToolCurrent. Independent editorial project.</div></footer>'''
def doc(title,description,filename,content,jsonld=None):
    canonical=base+'/'+filename
    structured=('<script type="application/ld+json">'+json.dumps(jsonld,ensure_ascii=False).replace('</','<\\/')+'</script>') if jsonld else ''
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#f6f5f0"><link rel="canonical" href="{e(canonical)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="{'article' if jsonld and jsonld.get('@type')=='Article' else 'website'}"><meta property="og:url" content="{e(canonical)}"><meta name="twitter:card" content="summary"><link rel="alternate" type="application/rss+xml" title="ToolCurrent" href="./feed.xml"><link rel="icon" href="./favicon.png" type="image/png"><link rel="stylesheet" href="./styles.css"><link rel="stylesheet" href="./founder.css">{structured}<script src="./app.js" defer></script></head><body>{header()}<main id="main">{content}</main>{footer()}</body></html>'''
def date(d): return datetime.date.fromisoformat(d).strftime('%b %d, %Y')
def visual(a):
    top,bottom=a['visual'].splitlines()
    return f'<div class="artwork {a["color"]}" aria-hidden="true"><div class="art-top">{e(top)}</div><div class="orbit orbit-a"></div><div class="orbit orbit-b"></div><div class="art-copy">{e(bottom)}</div><div class="art-brand">TC / JOURNAL</div></div>'
def card(a):
    return f'''<article class="post-card" data-category="{e(a['category'])}" data-search="{e((a['title']+' '+a['excerpt']+' '+a['category']).lower())}"><a class="card-link" href="./{e(a['slug'])}.html">{visual(a)}<div class="card-body"><div class="eyebrow">{e(a['category'])}</div><h3>{e(a['title'])}</h3><p>{e(a['excerpt'])}</p><div class="meta"><time datetime="{a['date']}">{date(a['date'])}</time><span>·</span>{a['minutes']} min read <span class="arrow">↗</span></div></div></a></article>'''
featured=articles[0]
cats=''.join(f'<button class="filter" data-filter="{e(c)}" type="button">{e(c)}</button>' for c in categories)
home=f'''<div class="shell"><section class="founder-hero" aria-labelledby="hero-heading"><div class="founder-visual"><img class="founder-photo" src="./salman-dawt.webp" alt="Salman Dawt, Founder and Director of ToolCurrent" width="1199" height="1312" fetchpriority="high"><div class="founder-credit"><strong>Salman Dawt</strong><span>Founder &amp; Director · ToolCurrent</span></div></div><div class="hero-motion" aria-hidden="true"></div><div class="founder-copy"><div class="eyebrow">THE PRACTICAL TECH JOURNAL</div><h1 id="hero-heading">Make technology<br>work <em>for you.</em></h1><p>Explore practical AI, software, and the emerging technologies shaping tomorrow.</p><div class="founder-actions"><a class="founder-primary" href="#articles">Explore the latest articles <span aria-hidden="true">↓</span></a><a class="founder-secondary" href="./index.html?category=Future+tech#articles">Future tech →</a></div></div></section><section class="articles" id="articles"><div class="section-top"><div><div class="eyebrow">THE JOURNAL</div><h2>Latest articles</h2></div><div class="search"><label for="search" class="sr-only">Search articles</label><span aria-hidden="true">⌕</span><input id="search" type="search" autocomplete="off" placeholder="Search guides…"></div></div><div class="filter-row" role="group" aria-label="Category filters"><button class="filter active" data-filter="All" type="button">All articles</button>{cats}</div><div class="posts" id="posts">{''.join(card(a) for a in articles)}</div><p id="empty" hidden>No matching guides. Try another search or category.</p><p class="resultcount" id="resultcount" aria-live="polite">{len(articles)} articles</p></section><section class="note"><div><div class="eyebrow">THE TOOLCURRENT APPROACH</div><h2>Less noise. More useful work.</h2><p>Our guides emphasize practical examples, transparent sources and sensible privacy practices.</p></div><a class="outline" href="./editorial.html">How we write ↗</a></section></div>'''
(out/'index.html').write_text(doc('ToolCurrent — Practical AI & technology guides','Practical guides to AI workflows, software, free tools and digital productivity.','index.html',home,{'@context':'https://schema.org','@type':'WebSite','name':'ToolCurrent','url':base+'/'}),encoding='utf-8')
def render_block(block):
    k,v=block
    if k=='intro': return '<p class="lead">'+e(v)+'</p>'
    if k=='p': return '<p>'+e(v)+'</p>'
    if k=='h2': return '<h2>'+e(v)+'</h2>'
    if k=='code': return '<div class="prompt"><div class="prompttop"><span>Copyable template</span><button class="copy" type="button">Copy</button></div><pre>'+e(v)+'</pre></div>'
    if k=='table': return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+e(cell)+'</th>' for cell in v[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(cell)+'</td>' for cell in row)+'</tr>' for row in v[1:])+'</tbody></table></div>'
    if k=='sources': return '<aside class="sources"><h2>Sources and further reading</h2><ul>'+''.join(f'<li><a href="{e(u)}" rel="noopener noreferrer">{e(n)} ↗</a></li>' for n,u in v)+'</ul></aside>'
    raise ValueError(k)
for a in articles:
    fn=a['slug']+'.html'
    related=''.join(card(x) for x in [x for x in articles if x!=a][:3]) 
    body=f'''<div class="shell article-shell"><a class="back" href="./index.html#articles">← Back to articles</a><article class="article"><header class="article-head"><div class="eyebrow">{e(a['category'])}</div><h1>{e(a['title'])}</h1><p class="article-desc">{e(a['excerpt'])}</p><div class="meta"><time datetime="{a['date']}">{date(a['date'])}</time><span>·</span>{a['minutes']} min read</div><p class="article-credit">Published by <strong>Salman Dawt</strong> · ToolCurrent editorial</p></header>{visual(a)}<div class="prose">{''.join(render_block(b) for b in a['body'])}<button class="outline share" type="button">Copy article link</button></div></article><section class="related"><h2>Keep reading</h2><div class="posts">{related}</div></section></div>'''
    ld={'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['excerpt'],'datePublished':a['date'],'dateModified':a['date'],'author':{'@type':'Organization','name':'ToolCurrent'},'publisher':{'@type':'Organization','name':'ToolCurrent'},'mainEntityOfPage':base+'/'+fn}
    (out/fn).write_text(doc(a['title']+' | ToolCurrent',a['excerpt'],fn,body,ld),encoding='utf-8')
pages={
'about':('About ToolCurrent','<p class="lead">ToolCurrent is an independent editorial project about practical AI, software, digital productivity and emerging technology. Founded and directed by Salman Dawt.</p><p>Our goal is to help readers understand tools and workflows through clear instructions, examples, and honest limitations. Guides are intended for a general international English-speaking audience. The project is not affiliated with the products it discusses.</p><p>Content may be prepared with AI assistance and is intended to be checked against authoritative sources. We do not claim to have personally tested a tool unless the article provides evidence of testing.</p>'),
'editorial':('Editorial policy','<p class="lead">Useful information, clearly sourced.</p><h2>Accuracy and updates</h2><p>Articles should distinguish documented behavior, illustrative examples and opinion. Product features can change. Our guides link to relevant documentation where claims require verification.</p><h2>Corrections and claims</h2><p>We avoid fabricated testing, fake testimonials, unsupported earnings claims and unverified comparisons. Dates are the actual publication or update dates; articles are not artificially refreshed.</p><h2>Independence</h2><p>The initial journal has no sponsored posts, affiliate links or advertisements. Any future commercial relationships must be clearly disclosed and hosted in compliance with the applicable provider and regulatory rules.</p>'),
'privacy':('Privacy','<p class="lead">This initial website is a static reading experience.</p><p>It does not ask for an account, collect contact details, process payments, or have its own advertising, analytics, or third-party tracking scripts. Theme preference may be stored locally in your browser.</p><p>The hosting provider may collect technical access logs, including IP addresses, for security and operation. See the <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages">GitHub Pages documentation</a> and <a href="https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement">GitHub Privacy Statement</a> for details.</p><p>External links are governed by the policies of the sites you visit. If analytics, advertising or other services are added in future, this page will need to be updated before deployment.</p>')
}
for name,(title,copy) in pages.items():
    (out/(name+'.html')).write_text(doc(title+' | ToolCurrent',title+' for ToolCurrent.',name+'.html',f'<div class="shell simple"><a class="back" href="./index.html">← Home</a><div class="prose"><h1>{title}</h1>{copy}</div></div>'),encoding='utf-8')
for f in ('styles.css','app.js','favicon.png','founder.css','salman-dawt.webp'): shutil.copyfile(ROOT/f,out/f)
(out/'.nojekyll').write_text('')
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
urls=['index.html']+[a['slug']+'.html' for a in articles]+[x+'.html' for x in pages]
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(base+'/'+u)+'</loc></url>' for u in urls)+'</urlset>')
rss='<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>ToolCurrent</title><link>'+xml_escape(base)+'</link><description>Practical AI and technology guides</description>'
for a in articles:
    url=base+'/'+a['slug']+'.html'
    d=datetime.datetime.fromisoformat(a['date']).strftime('%a, %d %b %Y 00:00:00 GMT')
    rss+='<item><title>'+xml_escape(a['title'])+'</title><link>'+xml_escape(url)+'</link><guid>'+xml_escape(url)+'</guid><description>'+xml_escape(a['excerpt'])+'</description><pubDate>'+d+'</pubDate></item>'
(out/'feed.xml').write_text(rss+'</channel></rss>')
print(f'Created {len(articles)} articles and {len(urls)} indexable HTML pages in {out}')


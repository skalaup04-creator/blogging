#!/usr/bin/env python3
"""Generate the static ToolCurrent journal; all content lives in articles.json."""
from pathlib import Path
import json, html, datetime, shutil, argparse
from xml.sax.saxutils import escape as xml_escape
from share_markup import share_bar
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--base',default='https://toolcurrent.skalaup.com')
ap.add_argument('--output',default='site')
args=ap.parse_args()
base=args.base.rstrip('/')
out=ROOT/args.output
out.mkdir(parents=True,exist_ok=True)
articles=json.loads((ROOT/'articles.json').read_text())
from seo import ranker, sections, normalize, render_contextual
normalize(articles)
score=ranker(articles)
categories=list(dict.fromkeys(a['category'] for a in articles))
e=html.escape
category_paths={'AI workflows':'ai-workflows.html','Software guides':'software-guides.html','Tool comparisons':'tool-comparisons.html','Future tech':'future-tech.html','Dubai Innovation':'dubai-innovation.html','Career & Opportunities':'career-opportunities.html'}
org={'@type':'Organization','@id':base+'/#publisher','name':'ToolCurrent','url':base+'/about.html','logo':{'@type':'ImageObject','url':base+'/favicon.png'}}
def cover_url(a): return base+'/covers/'+a['slug']+'.jpg'
def crumbs(items):
    return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':name,'item':base+'/'+path} for i,(name,path) in enumerate(items,1)]}

def header():
    return '''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="shell nav"><a class="wordmark" href="./" aria-label="ToolCurrent home"><span class="mark">T<span>.</span></span>ToolCurrent<span class="logo-period">.</span></a><nav aria-label="Main navigation"><a href="./#articles">Articles</a><a href="./ai-workflows.html">AI workflows</a><a href="./software-guides.html">Software guides</a><a href="./tool-comparisons.html">Comparisons</a><a href="./future-tech.html">Future tech</a><a href="./dubai-innovation.html">Dubai Innovation</a><a href="./career-opportunities.html">Careers</a></nav></div></header>'''
def footer():
    return '''<footer><div class="shell foot"><div><a class="wordmark" href="./"><span class="mark">T<span>.</span></span>ToolCurrent<span class="logo-period">.</span></a><p>Practical AI and technology for everyday work.</p></div><div class="footlinks"><a href="./about.html">About</a><a href="./editorial.html">Editorial policy</a><a href="./privacy.html">Privacy</a><a href="./contact.html">Contact</a><a href="./feed.xml">RSS</a></div></div><div class="shell footnote">© 2026 ToolCurrent. Independent editorial project.</div></footer>'''
def doc(title,description,filename,content,jsonld=None,image=None,article=False):
    canonical=base+('/' if filename=='index.html' else '/'+filename)
    image=image or base+'/covers/toolcurrent.jpg'
    social=f'<meta property="og:image" content="{e(image)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}"><meta name="twitter:image" content="{e(image)}">'
    structured=('<script type="application/ld+json">'+json.dumps(jsonld,ensure_ascii=False).replace('</','<\\/')+'</script>') if jsonld else ''
    if article:
        social+=f'<link rel="preload" as="image" href="{e(image)}" fetchpriority="high">'
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="google-adsense-account" content="ca-pub-8747879856014425"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#101112"><link rel="canonical" href="{e(canonical)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:url" content="{e(canonical)}">{social}<meta name="robots" content="index,follow,max-image-preview:large"><link rel="alternate" type="application/rss+xml" title="ToolCurrent" href="./feed.xml"><link rel="icon" href="./favicon.png" type="image/png"><link rel="stylesheet" href="./styles.css?v=outline1"><link rel="stylesheet" href="./founder.css?v={'20270101-credit-soft' if filename=='index.html' else '20261226-static'}">{structured}<script src="./app.js?v=20261227-ai-only" defer></script></head><body>{header()}<main id="main">{content}</main>{footer()}</body></html>'''
def cover(a):
    return f'<img class="article-cover" src="./covers/{e(a["slug"])}.jpg" width="1200" height="630" alt="{e(a["visual"].splitlines()[1])} — original ToolCurrent editorial illustration" decoding="async" fetchpriority="high">'
def date(d): return datetime.date.fromisoformat(d).strftime('%b %d, %Y')
def visual(a):
    top,bottom=a['visual'].splitlines()
    return f'<div class="artwork {a["color"]}" aria-hidden="true"><div class="art-top">{e(top)}</div><div class="orbit orbit-a"></div><div class="orbit orbit-b"></div><div class="art-copy">{e(bottom)}</div><div class="art-brand">TC / JOURNAL</div></div>'
def card(a):
    return f'''<article class="post-card" data-category="{e(a['category'])}" data-search="{e((a['title']+' '+a['excerpt']+' '+a['category']).lower())}"><a class="card-link" href="./{e(a['slug'])}.html">{visual(a)}<div class="card-body"><div class="eyebrow">{e(a['category'])}</div><h3>{e(a['title'])}</h3><p>{e(a['excerpt'])}</p><div class="meta"><time datetime="{a['date']}">{date(a['date'])}</time><span>·</span>{a['minutes']} min read <span class="arrow">↗</span></div></div></a></article>'''
featured=articles[0]
cats=''.join(f'<button class="filter" data-filter="{e(c)}" type="button">{e(c)}</button>' for c in categories)
home=f'''<div class="shell"><section class="founder-hero" aria-labelledby="hero-heading"><div class="founder-visual"><img class="founder-photo" src="./salman-dawt.webp?v=20261226-charcoal" alt="Salman Dawt, Blogger at ToolCurrent" width="1199" height="1312" srcset="./salman-dawt-640.webp?v=20261226-charcoal 640w, ./salman-dawt.webp?v=20261226-charcoal 1199w" sizes="(max-width:650px) 100vw, 53vw" fetchpriority="high"><div class="founder-credit"><strong>Salman Dawt</strong><span>Blogger</span></div></div><div class="founder-copy"><div class="eyebrow">THE PRACTICAL TECH JOURNAL</div><h1 id="hero-heading">Make technology<br>work <em>for you.</em></h1><p>Explore practical AI, software, and the emerging technologies shaping tomorrow.</p><div class="founder-actions"><a class="founder-primary" href="#articles">Explore the latest articles <span aria-hidden="true">↓</span></a><a class="founder-secondary" href="./future-tech.html">Future tech →</a></div></div></section><section class="articles" id="articles"><div class="section-top"><div><div class="eyebrow">THE JOURNAL</div><h2>Latest articles</h2></div><div class="search"><label for="search" class="sr-only">Search articles</label><span aria-hidden="true">⌕</span><input id="search" type="search" autocomplete="off" placeholder="Search guides…"></div></div><div class="filter-row" role="group" aria-label="Category filters"><button class="filter active" data-filter="All" type="button">All articles</button>{cats}</div><div class="posts" id="posts">{''.join(card(a) for a in articles)}</div><p id="empty" hidden>No matching guides. Try another search or category.</p><p class="resultcount" id="resultcount" aria-live="polite">{len(articles)} articles</p></section><section class="note"><div><div class="eyebrow">THE TOOLCURRENT APPROACH</div><h2>Less noise. More useful work.</h2><p>Our guides emphasize practical examples, transparent sources and sensible privacy practices.</p></div><a class="outline" href="./editorial.html">How we write ↗</a></section></div>'''
(out/'index.html').write_text(doc('ToolCurrent — Practical AI & technology guides','Practical guides to AI workflows, software, free tools and digital productivity.','index.html',home,{'@context':'https://schema.org','@graph':[{'@type':'WebSite','name':'ToolCurrent','url':base+'/','publisher':{'@id':base+'/#publisher'}},org]}),encoding='utf-8')
def render_block(block):
    k,v=block
    if k=='intro': return '<p class="lead">'+e(v)+'</p>'
    if k=='p': return '<p>'+e(v)+'</p>'
    if k=='h2': return '<h2>'+e(v)+'</h2>'
    if k=='code': return '<div class="prompt"><div class="prompttop"><span>Copyable template</span><button class="copy" type="button">Copy</button></div><pre>'+e(v)+'</pre></div>'
    if k=='table': return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+e(cell)+'</th>' for cell in v[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(cell)+'</td>' for cell in row)+'</tr>' for row in v[1:])+'</tbody></table></div>'
    if k=='cta':
        label,url=v
        if not url.startswith('https://jobs.skalaup.com/'):
            raise ValueError('Unapproved career destination')
        return f'<p><a class="primary" href="{e(url)}">{e(label)} ↗</a></p>'
    if k=='sources': return '<aside class="sources"><h2>Sources and further reading</h2><ul>'+''.join(f'<li><a href="{e(u)}" rel="noopener noreferrer">{e(n)} ↗</a></li>' for n,u in v)+'</ul></aside>'
    raise ValueError(k)
for a in articles:
    fn=a['slug']+'.html'
    # Prefer genuine topical matches; never fill the section with unrelated stories.
    related_articles=[x for x in articles if x!=a and x['category']==a['category']]
    if not related_articles and a['category']=='Career & Opportunities':
        related_articles=[x for x in articles if x['slug'] in {'ai-workflow-project-checklist','better-ai-prompts','gemini-to-google-docs'}]
    related_articles.sort(key=lambda x:score(a,x),reverse=True)
    related=''.join(card(x) for x in related_articles[:3]) 
    updated=''
    if a.get('modified'):
        modified=a['modified']
        updated=f'<span>·</span><time datetime="{e(modified)}">Updated {date(modified)}</time>'
    render_article_block=render_contextual(a,render_block,{x['slug'] for x in articles},
                                            {x['slug'] for x in related_articles[:3]})
    body=f'''<div class="shell article-shell"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./">Home</a><span aria-hidden="true">/</span><a href="./{category_paths[a['category']]}">{e(a['category'])}</a><span aria-hidden="true">/</span><span aria-current="page">Article</span></nav><article class="article"><header class="article-head"><div class="eyebrow">{e(a['category'])}</div><h1>{e(a['title'])}</h1><p class="article-desc">{e(a['excerpt'])}</p><div class="meta"><time datetime="{a['date']}">{date(a['date'])}</time>{updated}<span>·</span>{a['minutes']} min read</div><p class="article-credit">{'By' if a.get('author')=='Salman Dawt' else 'Published by'} <a href="./author.html"><strong>Salman Dawt</strong></a> · <a href="./about.html">ToolCurrent editorial</a></p></header>{share_bar(a,base)}{cover(a)}<div class="prose">{sections(a,render_article_block)}{share_bar(a,base)}</div></article><section class="related"><h2>Keep reading</h2><div class="posts">{related}</div><p><a href="./{category_paths[a['category']]}">Explore all {e(a['category'])} articles →</a></p></section></div>'''
    ld={'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['excerpt'],'datePublished':a['date'],'dateModified':a.get('modified') or a['date'],'author':({'@type':'Person','name':a['author'],'url':base+'/author.html'} if a.get('author') else {'@type':'Organization','name':'ToolCurrent','url':base+'/about.html'}),'publisher':org,'image':[cover_url(a)],'articleSection':a['category'],'keywords':a.get('keywords',[]),'mainEntityOfPage':base+'/'+fn}
    (out/fn).write_text(doc((a.get('seo_title') or a['title']).strip()+' | ToolCurrent',a['excerpt'],fn,body,{'@context':'https://schema.org','@graph':[{k:v for k,v in ld.items() if k!='@context'},crumbs([('Home',''),(a['category'],category_paths[a['category']]),(a['title'],fn)])]},cover_url(a),True),encoding='utf-8')
category_descriptions={'AI workflows':'Practical AI prompts, research and project workflows with sources and useful examples.','Software guides':'Step-by-step tutorials for digital productivity tools, spreadsheets and documents.','Tool comparisons':'Evaluate software and AI tools with clear trade-offs, privacy considerations and pricing limitations.','Future tech':'Understand emerging networks, AI devices, security and energy technologies without hype.','Dubai Innovation':'Explore verified developments in Dubai’s AI-powered public services, electric air taxis, autonomous transport and emerging technology.','Career & Opportunities':'Practical career guidance, UAE job-search resources and digital tools for preparing effective applications.'}
for cat,fn in category_paths.items():
    entries=[a for a in articles if a['category']==cat]
    content=f'<div class="shell"><section class="articles"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="./">Home</a><span aria-hidden="true">/</span><span aria-current="page">{e(cat)}</span></nav><h1>{e(cat)}</h1><p class="category-intro">{e(category_descriptions[cat])}</p><div class="posts">{ "".join(card(a) for a in entries)}</div></section></div>'
    schema={'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':cat,'url':base+'/'+fn,'description':category_descriptions[cat],'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':base+'/'+x['slug']+'.html','name':x['title']} for i,x in enumerate(entries,1)]}},crumbs([('Home',''),(cat,fn)])]}
    (out/fn).write_text(doc({'AI workflows':'AI Workflows for Research, Design and Project Planning','Software guides':'Google Sheets and Docs Tutorials','Tool comparisons':'AI Tool Comparisons for Everyday Work','Future tech':'Emerging Technology Explained','Dubai Innovation':'Dubai Innovation in Transport and Public Services','Career & Opportunities':'Career & Opportunities — UAE Job Search and Career Guides'}.get(cat,cat)+' | ToolCurrent',category_descriptions[cat],fn,content,schema),encoding='utf-8')
pages={
'about':('About ToolCurrent','<p class="lead">ToolCurrent is an independent editorial project about practical AI, software, digital productivity and emerging technology. Founded and directed by Salman Dawt.</p><p>Our goal is to help readers understand tools and workflows through clear instructions, examples, and honest limitations. Guides are intended for a general international English-speaking audience. The project is not affiliated with the products it discusses.</p><p>Content may be prepared with AI assistance and is intended to be checked against authoritative sources. We do not claim to have personally tested a tool unless the article provides evidence of testing.</p>'),
'editorial':('Editorial policy','<p class="lead">Useful information, clearly sourced.</p><h2>Accuracy and updates</h2><p>Articles should distinguish documented behavior, illustrative examples and opinion. Product features can change. Our guides link to relevant documentation where claims require verification.</p><h2>Corrections and claims</h2><p>We avoid fabricated testing, fake testimonials, unsupported earnings claims and unverified comparisons. Dates are the actual publication or update dates; articles are not artificially refreshed.</p><h2>Independence</h2><p>The initial journal has no sponsored posts, affiliate links or advertisements. Any future commercial relationships must be clearly disclosed and hosted in compliance with the applicable provider and regulatory rules.</p>'),
'privacy':('Privacy','<p class="lead">This initial website is a static reading experience.</p><p>It does not ask for an account, collect contact details, process payments, or have its own advertising, analytics, or third-party tracking scripts. Theme preference may be stored locally in your browser.</p><p>The hosting provider may collect technical access logs, including IP addresses, for security and operation. See the <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages">GitHub Pages documentation</a> and <a href="https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement">GitHub Privacy Statement</a> for details.</p><p>External links are governed by the policies of the sites you visit. If analytics, advertising or other services are added in future, this page will need to be updated before deployment.</p>')
}
pages['about']=('About ToolCurrent',pages['about'][1]+'<h2>Our founder</h2><p><a href="./author.html">Meet Salman Dawt, blogger and founder.</a> For editorial corrections or suggestions, visit our <a href="./contact.html">contact page</a>.</p>')
pages['author']=('Salman Dawt — Blogger','<img class="author-photo" src="./salman-dawt-640.webp?v=20261226-charcoal" width="640" height="700" alt="Salman Dawt, Blogger at ToolCurrent"><p class="lead">Salman Dawt is a blogger and the founder of ToolCurrent, an independent English-language technology journal.</p><p>The publication focuses on practical software, AI workflows and emerging technology. Editorial articles are published by ToolCurrent; product testing is only claimed where evidence is included.</p><p><a href="./editorial.html">Editorial standards</a> · <a href="./contact.html">Contact the publication</a></p>')
pages['contact']=('Contact ToolCurrent','<p class="lead">Questions, article suggestions or corrections are welcome.</p><h2>Ask ToolCurrent AI</h2><p>Use the ToolCurrent AI button to find technology guides and relevant articles.</p><h2>Editorial corrections and feedback</h2><p>Use the publication’s public GitHub issue tracker to report an error, suggest a topic or flag an accessibility issue. Include the article URL and relevant sources if available.</p><p><a class="primary" href="https://github.com/skalaup04-creator/blogging/issues">Open the feedback tracker ↗</a></p><p>GitHub issues are public and require a GitHub account to post. Do not include personal, financial or confidential information.</p>')
pages['editorial']=('Editorial policy',pages['editorial'][1]+'<h2>Corrections</h2><p>Use our <a href="./contact.html">contact page</a> to suggest corrections with supporting evidence.</p>')
pages['privacy']=('Privacy policy',pages['privacy'][1].replace('This initial website is a static reading experience.','ToolCurrent is a static reading experience.').replace('github-privacy-statement','github-general-privacy-statement')+'<h2>Reader assistant</h2><p>The reader assistant searches public ToolCurrent articles in your browser. Optional on-device AI, when available, uses your browser’s local model and may require a model download. We do not store assistant questions or send them to an AI API.</p><h2>Contact and feedback</h2><p>Our feedback tracker is hosted by GitHub. Issues are publicly visible; any information you submit there is governed by GitHub’s privacy policy.</p><h2>Google AdSense</h2><p>Ads are currently off. We plan to use Google AdSense on toolcurrent.skalaup.com. When enabled, Google and its partners may use cookies, device identifiers, IP addresses and browsing information to serve, personalize and measure ads and prevent fraud. See <a href="https://policies.google.com/technologies/partner-sites">how Google uses information</a> and <a href="https://myadcenter.google.com/">Google ad settings</a>. We will provide applicable consent controls before activating ads.</p>')
descriptions={'about':'Learn about ToolCurrent, our independent technology journal, editorial approach and founder.','editorial':'Read ToolCurrent’s editorial standards for sourcing, accuracy, corrections and independence.','privacy':'Learn how ToolCurrent handles browser preferences, hosting logs, feedback and external services.','author':'Meet Salman Dawt, blogger and founder of ToolCurrent, an independent technology journal.','contact':'Contact ToolCurrent about editorial corrections, article suggestions and website feedback.'}
for name,(title,copy) in pages.items():
    (out/(name+'.html')).write_text(doc(title+' | ToolCurrent',descriptions[name],name+'.html',f'<div class="shell simple"><a class="back" href="./">← Home</a><div class="prose"><h1>{title}</h1>{copy}</div></div>',{'@context':'https://schema.org','@type':'ProfilePage','mainEntity':{'@type':'Person','name':'Salman Dawt','jobTitle':'Blogger','url':base+'/author.html','image':base+'/salman-dawt.webp','worksFor':org}} if name=='author' else None),encoding='utf-8')
for f in ('styles.css','app.js','favicon.png','founder.css','salman-dawt.webp','salman-dawt-640.webp'): shutil.copyfile(ROOT/f,out/f) if (ROOT/f).resolve()!=(out/f).resolve() else None
for f in (ROOT/'covers').glob('*.jpg'):
    (out/'covers').mkdir(exist_ok=True)
    shutil.copyfile(f,out/'covers'/f.name)
if base == 'https://toolcurrent.skalaup.com':
    for f in ('CNAME','ads.txt'):
        if (ROOT/f).resolve() != (out/f).resolve():
            shutil.copyfile(ROOT/f,out/f)
for f in ROOT.glob('google*.html'):
    shutil.copyfile(f,out/f.name)
(out/'.nojekyll').write_text('')
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
urls=['']+[a['slug']+'.html' for a in articles]+[x+'.html' for x in pages]+list(category_paths.values())
# Article timestamps come from editorial records, not the build date.
article_dates={a['slug']+'.html':a.get('modified') or a['date'] for a in articles}
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(base+'/'+u)+'</loc>'+('<lastmod>'+datetime.date.fromisoformat(article_dates[u]).isoformat()+'</lastmod>' if u in article_dates else '')+'</url>' for u in urls)+'</urlset>',encoding='utf-8')

# Optional AI-readable discovery document; never claims indexing or rankings.
def md_text(value):
    return ' '.join(str(value).split()).replace('\\','\\\\').replace('[','\\[').replace(']','\\]')
def md_link(label,path,description=None):
    return '- ['+md_text(label)+']('+base+'/'+path+')'+(': '+md_text(description) if description else '')
llms=['# ToolCurrent','','> Independent English-language journal covering practical AI, software, digital productivity, emerging technology, Dubai innovation and career opportunities.','','Salman Dawt is a blogger and founder. Articles include practical examples, source links and clear limitations.','','## About and editorial information','',md_link('Homepage',''),md_link('Author: Salman Dawt','author.html'),md_link('About ToolCurrent','about.html'),md_link('Editorial policy','editorial.html'),md_link('Privacy policy','privacy.html'),md_link('Contact','contact.html'),md_link('XML sitemap','sitemap.xml'),md_link('RSS feed','feed.xml')]
for cat,fn in category_paths.items():
    llms+=['','## '+cat,'',md_link(cat,fn,category_descriptions[cat])]
    llms.extend(md_link(a['title'],a['slug']+'.html',a['excerpt']) for a in articles if a['category']==cat)
(out/'llms.txt').write_text('\n'.join(llms)+'\n',encoding='utf-8')
rss='<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>ToolCurrent</title><link>'+xml_escape(base+'/')+'</link><description>Practical AI and technology guides</description>'
for a in articles:
    url=base+'/'+a['slug']+'.html'
    d=datetime.datetime.fromisoformat(a['date']).strftime('%a, %d %b %Y 00:00:00 GMT')
    rss+='<item><title>'+xml_escape(a['title'])+'</title><link>'+xml_escape(url)+'</link><guid>'+xml_escape(url)+'</guid><description>'+xml_escape(a['excerpt'])+'</description><pubDate>'+d+'</pubDate></item>'
(out/'feed.xml').write_text(rss+'</channel></rss>')
print(f'Created {len(articles)} articles and {len(urls)} indexable HTML pages in {out}')



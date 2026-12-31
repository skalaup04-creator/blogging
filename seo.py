"""Offline editorial helpers. Remote text never becomes article copy."""
import html, re, math, json
from collections import Counter
from pathlib import Path

stop=set('and for the a in how to an are with of your this that from without on or is what you can it by as new use more first will about than into its be been could should would vs try need build real here make keep way most best than all get do there my his her their like at we they our where latest top some when has now just why out not but was after'.split())
def words(s):
    return [w for w in re.findall('[a-z0-9]+',s.lower()) if len(w)>1 and w not in stop and not w.isdigit()]

def terms(a):
    return set(words(a['title']+' '+(a.get('excerpt') or '')+' '+' '.join(v for k,v in a['body'] if k=='h2')))

def ranker(articles):
    topics={a['slug']:terms(a) for a in articles}
    counts=Counter(w for t in topics.values() for w in t)
    state=Path(__file__).with_name('seo-focus.json')
    focus=set(json.loads(state.read_text())) if state.exists() else set()
    def score(a,b):
        x,y=topics[a['slug']],topics[b['slug']]
        return sum(math.log((1+len(articles))/counts[w])*(1.35 if w in focus else 1)
                   for w in sorted(x&y))/math.sqrt(max(1,len(x)*len(y)))
    return score

# Reviewed article-specific paths; no generic keyword stuffing or remote input.
CONTEXTUAL_LINKS={
    'gemini-to-google-docs': ('project brief', 'ai-workflow-project-checklist',
        'For the planning step, see how to', 'turn a project brief into an actionable checklist'),
    'ai-workflow-project-checklist': ('Describe the deliverable, audience, format and constraints',
        'chatgpt-gemini-claude-project-brief', 'To choose an assistant for this task,',
        'compare ChatGPT, Gemini and Claude for project briefs'),
}

def render_contextual(a, render, available_slugs, related_slugs):
    """Wrap the block renderer with at most one reviewed in-body link per article."""
    entry=CONTEXTUAL_LINKS.get(a['slug'])
    if not entry:
        return render
    trigger, target, lead, anchor=entry
    if target==a['slug'] or target not in available_slugs or target in related_slugs:
        return render
    # Respect existing explicit references, whether relative or absolute.
    if re.search(r'(?<![a-zA-Z0-9_-])'+re.escape(target)+r'\.html(?![a-zA-Z0-9_-])',
                 json.dumps(a['body'], ensure_ascii=False)):
        return render
    added=False
    def contextual(block):
        nonlocal added
        markup=render(block)
        if not added and block[0]=='p' and trigger.casefold() in block[1].casefold():
            added=True
            markup=markup[:-4]+f' {html.escape(lead)} <a href="./{html.escape(target)}.html">{html.escape(anchor)}</a>.</p>'
        return markup
    return contextual

def sections(a,render):
    links=[]
    blocks=[]
    for block in a['body']:
        markup=render(block)
        if block[0]=='h2':
            key='part-'+str(len(links)+1)
            links.append(f'<li><a href="#{key}">{html.escape(block[1])}</a></li>')
            markup=markup.replace('<h2>',f'<h2 id="{key}">',1)
        blocks.append(markup)
    if len(links)>1:
        blocks.insert(1 if a['body'][0][0]=='intro' else 0,
            '<details class="guide-index"><summary>In this guide</summary><ol>'+''.join(links)+'</ol></details>')
    return ''.join(blocks)

def normalize(articles):
    """Recover missing or duplicated snippets using only the article's own text."""
    seen=set()
    titles=set()
    for a in articles:
        title=' '.join((a.get('seo_title') or '').split())
        if not title or title.casefold() in titles:
            title=a['title']
        titles.add(title.casefold())
        a['seo_title']=title
        snippet=' '.join((a.get('excerpt') or '').split())
        if not snippet or snippet.casefold() in seen:
            intro=next(v for k,v in a['body'] if k=='intro')
            snippet=intro if len(intro)<=165 else intro[:161].rsplit(' ',1)[0]+'…'
        a['excerpt']=snippet
        seen.add(snippet.casefold())

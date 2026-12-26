"""Static, privacy-friendly share controls. No third-party scripts or SDKs."""
from html import escape
from urllib.parse import urlencode, quote

# Compact, recognisable platform marks with visible text labels.
ICONS = {
    'facebook': '<span class="social-mark social-facebook" aria-hidden="true">f</span>',
    'pinterest': '<span class="social-mark social-pinterest" aria-hidden="true">P</span>',
    'linkedin': '<span class="social-mark social-linkedin" aria-hidden="true">in</span>',
    'x': '<span class="social-mark social-x" aria-hidden="true">𝕏</span>',
    'instagram': '<span class="social-mark social-instagram" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="4" width="16" height="16" rx="4"/><circle cx="12" cy="12" r="3.6"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor" stroke="none"/></svg></span>',
    'tiktok': '<span class="social-mark social-tiktok" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M13.4 3h3.1c.3 2.8 1.9 4.4 4.5 4.8v3.1a9 9 0 0 1-4.5-1.4v6.7a5.7 5.7 0 1 1-5-5.6v3.2a2.6 2.6 0 1 0 1.9 2.5V3Z"/></svg></span>',
    'whatsapp': '<span class="social-mark social-whatsapp" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 11.8a8.6 8.6 0 0 1-12.7 7.5L4 20.5l1.2-3.7A8.6 8.6 0 1 1 20.5 11.8Z"/><path d="M8.5 8.3c.3-.3.7-.2.9.2l1.2 2-1 1.1c.6 1.3 1.6 2.3 3 2.9l1.1-1 1.9 1c.4.2.5.6.2.9-.7.9-1.5 1.3-2.5.9-3.4-1.2-5.4-3.3-6.4-6.3-.3-.8.6-1.5 1.6-1.7Z" fill="currentColor" stroke="none"/></svg></span>',
    'telegram': '<span class="social-mark social-telegram" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><path d="m3 10.9 17-6.6c.9-.4 1.5.2 1.2 1.2l-2.9 14c-.2.9-.7 1.1-1.5.5l-4.5-3.3-2.2 2.1c-.3.3-.5.5-.9.5l.3-4.7L18 7.1 7.5 13.8l-4.1-1.3c-.9-.3-1-1-.4-1.6Z"/></svg></span>',
    'reddit': '<span class="social-mark social-reddit" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="14" rx="7" ry="5"/><circle cx="4.5" cy="12" r="1.7"/><circle cx="19.5" cy="12" r="1.7"/><path d="m12 9 1.4-4 4.4 1.1"/><circle cx="19" cy="6.4" r="1.5"/><path d="M9 16.1c1.8 1.3 4.2 1.3 6 0"/><circle cx="9" cy="13" r=".8" fill="currentColor"/><circle cx="15" cy="13" r=".8" fill="currentColor"/></svg></span>',
    'email': '<span class="social-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg></span>',
    'copy': '<span class="social-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/></svg></span>',
    'more': '<span class="social-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="12" r="2.4"/><circle cx="18" cy="5" r="2.4"/><circle cx="18" cy="19" r="2.4"/><path d="m8 11 8-5m-8 7 8 5"/></svg></span>',
}

def share_bar(article, base):
    url=base.rstrip('/')+'/'+article['slug']+'.html'
    cover=base.rstrip('/')+'/covers/'+article['slug']+'.jpg'
    title=article['title']
    caption=title+'\n'+url
    def link(platform, label, href, extra='', new=True):
        target=' target="_blank" rel="noopener noreferrer"' if new else ''
        return f'<a class="social-share-item" href="{escape(href,quote=True)}"{target}{extra}>{ICONS[platform]}<span>{escape(label)}</span></a>'
    def button(platform,label,action):
        return f'<button class="social-share-item" type="button" data-share-action="{action}">{ICONS[platform]}<span>{escape(label)}</span></button>'
    def query(base_url, **params):
        return base_url+'?'+urlencode(params,quote_via=quote)
    links=[
        link('facebook','Facebook',query('https://www.facebook.com/sharer/sharer.php',u=url)),
        link('pinterest','Pinterest',query('https://www.pinterest.com/pin/create/button/',url=url,media=cover,description=title)),
        link('linkedin','LinkedIn',query('https://www.linkedin.com/sharing/share-offsite/',url=url)),
        link('whatsapp','WhatsApp',query('https://api.whatsapp.com/send',text=caption)),
        link('instagram','Instagram','https://www.instagram.com/',extra=' data-native-platform="Instagram" title="Share via your device or copy the caption and open Instagram"'),
        link('tiktok','TikTok','https://www.tiktok.com/',extra=' data-native-platform="TikTok" title="Share via your device or copy the caption and open TikTok"'),
        link('x','X',query('https://twitter.com/intent/tweet',text=title,url=url)),
        link('telegram','Telegram',query('https://t.me/share/url',url=url,text=title)),
        link('reddit','Reddit',query('https://www.reddit.com/submit',url=url,title=title)),
        link('email','Email',query('mailto:',subject=title,body=caption),new=False),
        button('copy','Copy link','copy'),
        button('more','More','native'),
    ]
    return (f'<section class="article-sharing" aria-label="Share article" data-share-url="{escape(url,quote=True)}" data-share-title="{escape(title,quote=True)}">'
            '<div class="share-heading">Share this article</div><div class="social-share-grid">'+''.join(links)+'</div>'
            '<p class="share-note">Instagram and TikTok: choose the app in your device’s share menu, or copy the caption and open the platform. '
            f'<a href="./covers/{escape(article["slug"],quote=True)}.jpg" download>Download cover image</a>.</p>'
            '<p class="share-feedback" role="status" aria-live="polite" hidden></p>'
            '<input class="share-manual" type="text" readonly hidden aria-label="Article link to copy"></section>')

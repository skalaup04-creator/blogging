"""Offline regressions for reviewed editorial links and the Wi-Fi guide."""
import html
import json
import re
import unittest
from pathlib import Path
from seo import render_contextual

ROOT = Path(__file__).resolve().parent
ARTICLE = 'gemini-to-google-docs'
TARGET = 'ai-workflow-project-checklist'


def render(block):
    return '<p>' + html.escape(block[1]) + '</p>' if block[0] == 'p' else '<pre>' + html.escape(block[1]) + '</pre>'


class ContextualTests(unittest.TestCase):
    def test_contextual_link_limits(self):
        blocks = [['p', 'Review a project brief.'], ['p', 'Another project brief.']]
        article = {'slug': ARTICLE, 'body': blocks}
        allowed = {ARTICLE, TARGET}
        def result(a=article, available=allowed, related=()):
            fn = render_contextual(a, render, available, related)
            return ''.join(fn(b) for b in a['body'] if b[0] != 'sources')
        expected = f'href="./{TARGET}.html"'
        self.assertEqual(result().count(expected), 1)
        self.assertEqual(result(), result())  # No date/randomness or stale state.
        self.assertNotIn(expected, result(available={ARTICLE}))
        self.assertNotIn(expected, result(related={TARGET}))
        self.assertNotIn(expected, result({'slug': ARTICLE, 'body': [['code', 'project brief']]}))
        self.assertNotIn(expected, result({'slug': ARTICLE, 'body': [['p', 'No match']]}))
        for url in (f'./{TARGET}.html', f'https://toolcurrent.skalaup.com/{TARGET}.html#part-1'):
            self.assertNotIn(expected, result({'slug': ARTICLE, 'body': blocks + [['sources', [['Existing', url]]]]}))
        self.assertNotIn(expected, result({'slug': 'unreviewed-article', 'body': blocks}))

    def test_published_output(self):
        for slug, target in [(ARTICLE, TARGET), (TARGET, 'chatgpt-gemini-claude-project-brief')]:
            page = (ROOT / (slug + '.html')).read_text()
            self.assertEqual(page.count(f'href="./{target}.html"'), 1)
            self.assertIn(f'href="./{target}.html"', page.split('</article><section class="related">')[0])
        page = (ROOT / 'wifi-8-reliability-next-generation.html').read_text()
        self.assertIn('<title>Wi-Fi 8 vs Wi-Fi 7: Reliability, Latency and Upgrades | ToolCurrent</title>', page)
        self.assertIn('<time datetime="2026-12-31">Updated Dec 31, 2026</time>', page)
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
        article = next(n for n in data['@graph'] if n['@type'] == 'Article')
        self.assertEqual(article['datePublished'], '2026-12-26')
        self.assertEqual(article['dateModified'], '2026-12-31')
        for phrase in ('40 ms', '30 ms', 'not a measured result', 'Ethernet'):
            self.assertIn(phrase, page)

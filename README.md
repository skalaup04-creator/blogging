# ToolCurrent — AI & technology journal

A free, static, responsive editorial site, independent of SkalaUp. This journal has original editorial articles, filterable article cards, light/dark mode, copyable prompts, article pages, RSS, sitemap, SEO metadata, and an about/editorial/privacy section. No external scripts, API keys, paid services, accounts, ads or visitor forms are needed.

## Build locally
Python 3 standard library only. From this folder:
```sh
python3 build.py --base https://toolcurrent.skalaup.com
```
The output files appear in `site/`. Open `site/index.html` locally or use a local HTTP server:
```sh
python3 -m http.server 8000 --directory site
```

## Publish the informational site on GitHub Pages
Use a new public repository under your own GitHub account. The default base is for the approved public repository skalaup04-creator/blogging. If the live address is different, rebuild with that site URL as the base. Put the contents of site/ (not the parent directory) in the repository root or a configured Pages source folder. In the repository's Settings > Pages, select the correct branch and publishing source. Verify the live page and HTTPS. Keep the repository public only if you intend the content/source to be public.

GitHub Pages is free on public repositories. Its usage limits restrict operating an online business or primarily commercial transactional/SaaS sites. This project is an informational journal, not an ad or transaction platform. Before monetizing, confirm host policy and any applicable licensing; consider a compatible free blogging host such as Blogger. The AdSense verification tag is present. The ad loader stays disabled pending approval and consent configuration.

## Daily publishing
Each article is an object in articles.json with slug, title, category, date, minutes, color, visual, excerpt, and body blocks. Add an original, factual, sourced article; rerun the build with the live base; test internal links; commit generated site changes under authorized repository access. Do not repeat existing topics without new reader value. Use original publication dates. Never fabricate analytics, search volumes, testing or affiliate links.

The site has no CMS or admin login by design; the canonical article source is articles.json. The homepage cards use original CSS typography; article and social covers use lightweight original JPG graphics. Keep user email addresses and credentials out of public files.

## Validation
Static checks passed: generated HTML pages, one H1 each, relative navigation links, XML sitemap/RSS parsing, JSON and JavaScript syntax. Local graphical-browser testing was unavailable during initial development. Verify the deployed site and its interactive features in a supported browser.

## SEO maintenance
The generated site has dedicated category pages, a founder profile and contact page. Generate raster cover graphics with `python make_covers.py` (Pillow required for artwork generation only); then run `python build.py` and `python validate_site.py`. When adding articles, supply an optional concise seo_title and matching cover image in covers/. The build preserves the existing Google site-verification file. Publish the generated files without a site/ directory prefix.

The live site is https://toolcurrent.skalaup.com/. Keep CNAME, robots.txt, sitemap.xml, feed.xml, llms.txt and ads.txt at the publishing root. AdSense verification for skalaup.com and its root ads.txt are handled separately.


The build generates llms.txt from the article index, category pages and publication details. It is optional machine-readable discovery documentation, not a search engine ranking or indexing signal. Article sitemap lastmod dates reflect the original editorial publication/update dates.

For Bing, import only the ToolCurrent property from Google Search Console via Bing Webmaster Tools (https://www.bing.com/webmasters/), then verify the sitemap status. IndexNow is compatible with static hosting: publish a key verification file, then notify the endpoint only of URLs actually changed after a successful deployment. Do not enable automated notifications until the owner has confirmed verification and tested the live key URL. Google Search Console uses its own sitemap and URL inspection process.

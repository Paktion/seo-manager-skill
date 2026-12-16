# On-page and technical SEO checklist

Based on Google Search Central guidance (developers.google.com/search/docs). Each line: the rule, and why.

## Crawl and render
- [ ] Every page returns its full content in the HTML response (SSR, static, or prerendered). Many crawlers and link unfurlers run no JavaScript, and Google renders JS later and less reliably.
- [ ] One canonical host (https, www or apex). Every other variant 301s to it, keeping the path and query.
- [ ] Real URLs, not `#/routes`. Search engines ignore fragments.
- [ ] robots.txt allows everything that should rank, blocks only crawl traps (internal search, faceted filters, APIs), and has a `Sitemap:` line.
- [ ] Error pages return 404 or 410, not 200 (soft 404).
- [ ] Bot protection and the WAF let real Googlebot and Bingbot through.

## Indexing signals
- [ ] `<link rel="canonical" href="https://…">` on every indexable page, absolute, pointing to itself unless the page is a duplicate.
- [ ] `noindex` only on pages meant to stay out (style guides, thank-you pages, internal search). They're not in the sitemap and not blocked in robots.txt.
- [ ] The sitemap lists only canonical, 200, indexable URLs, with real `<lastmod>` dates. Google ignores `changefreq` and `priority`.
- [ ] Old URLs 301 to their replacement (one hop), kept indefinitely. Removed content with no replacement returns 404/410, or 301s to the closest parent category.
- [ ] Duplicate and parameter URLs (`?v=`, `?sort=`, `?utm_*`) canonicalize to the clean URL.

## Snippet: what the result looks like
- [ ] `<title>`: unique, specific, name first, then intent; about 50–60 characters before a brand suffix. Google rewrites vague, duplicated or keyword-stuffed titles.
- [ ] Meta description: unique, 120–160 characters, true facts from the page, a whole sentence at the end, no repeated facts. Not a ranking factor; it sells the click.
- [ ] One `<h1>` naming the page's subject, matching the title.
- [ ] `WebSite` JSON-LD with `name` (and `alternateName`) on the home page, so results show the site name rather than the hostname.
- [ ] A favicon at least 48×48, crawlable, stable URL; Google shows it next to results.
- [ ] `BreadcrumbList` JSON-LD that mirrors the visible breadcrumb trail.
- [ ] Other structured data (Article, Product, FAQPage, HowTo, VideoObject…) only when the page really is that, and matching visible text. Validate with the Rich Results Test.

## Content
- [ ] The words people search for appear in visible text, naturally, near the top of the page that should rank for them.
- [ ] Each page answers its query directly: what it is, how to get or do it, key facts. Thin templated pages get "Crawled – currently not indexed".
- [ ] No fabricated claims (authorship, affiliation, official status, reviews). Unverified facts get softer, true wording.
- [ ] No keyword stuffing, hidden text, doorway pages or scraped content (spam policies).
- [ ] Clear authorship and "about" information builds trust: who runs the site, how to contact them, and (for fan, review or comparison sites) any affiliation or lack of it.

## Links
- [ ] Internal links are `<a href>` to real URLs, with descriptive anchor text. Nothing important is reachable only by script or forms.
- [ ] Important pages are a few clicks from the home page. Hubs link to their members, and members link back and sideways (related items).
- [ ] No internal links to redirecting or 404 URLs: update them to the final URL.
- [ ] Outbound links to sources and partners as normal links. Use `rel="sponsored"` for paid links and `rel="ugc"` for user content.

## Performance and mobile
- [ ] `<meta name="viewport" content="width=device-width, initial-scale=1">`. Google indexes the mobile version.
- [ ] LCP under 2.5 s: hero image preloaded and sized, critical CSS small, no render-blocking scripts.
- [ ] INP under 200 ms: no long main-thread tasks on input; heavy work deferred.
- [ ] CLS under 0.1: width and height on images, space reserved for ads and embeds.
- [ ] Assets cached long-term with content-hashed URLs.

## Social previews (Discord, Slack, X, iMessage, Facebook)
- [ ] `og:title`, `og:description`, `og:image` (absolute URL, about 1200×630 for large cards), `og:url`, `og:site_name`, and `twitter:card`.
- [ ] Previews are cached per URL. To test a change, use a URL the service hasn't seen (`?v=2`).

## After changes
- [ ] Re-run the audit; counts down, nothing new.
- [ ] curl key pages as Googlebot: title, description, canonical and status as intended.
- [ ] Notify: sitemap (Google), IndexNow (Bing and others), URL Inspection for a few key pages.
- [ ] Dated note of what changed, to compare against Search Console in 1–2 weeks.

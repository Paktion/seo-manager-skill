# Search Console: what each report means and what to do

## Page indexing: reasons a page isn't indexed

The Source column says whether the website or Google is the cause. Fix the "Website" rows that you didn't intend. Click a reason to see example URLs, then **Validate fix** once it's fixed.

| Reason | What it means | What to do |
|---|---|---|
| Not found (404) | Google requested a URL that returns 404 | If the URL ever existed or is linked somewhere, 301 it to the closest live page. If it was never real (typo, scraper junk), leave it; 404 is correct. Find where it's linked (internal links: `seo_audit.py`; external: the Links report). |
| Soft 404 | 200 status but looks empty or "not found" | Return a real 404/410, or give the page real content. Redirecting many URLs to the home page causes this. |
| Page with redirect | the URL redirects | Normal for old URLs. Make sure the sitemap and internal links use the final URL. |
| Redirect error | loop, chain too long, or bad target | Fix the chain to one hop to a 200 page. |
| Alternate page with proper canonical tag | a duplicate that points to its canonical | Usually intended (variants, parameters, printer pages). Nothing to do. |
| Duplicate without user-selected canonical | duplicates and no canonical set | Add `<link rel="canonical">` on every page. |
| Duplicate, Google chose different canonical than user | Google disagrees with your canonical | Check for near-identical content, internal links pointing at the other URL, or the sitemap listing the other URL. Make the signals agree. |
| Excluded by 'noindex' tag | noindex found | Intended for utility pages. If not intended, remove it. Never list noindex pages in the sitemap. |
| Blocked by robots.txt | Disallow stops crawling | Intended for search or result pages, `/api` and so on. Don't block pages that must be noindexed or canonicalized, because Google can't read those tags. |
| Indexed, though blocked by robots.txt | indexed from links alone, content unseen | Either unblock it and add noindex, or unblock it so Google sees the content. |
| Crawled – currently not indexed | Google fetched the page and chose not to index it (yet) | Quality and uniqueness: thin, templated or near-duplicate pages. Add unique, useful content; link to it from strong pages; consolidate thin variants. It's also normal on a new site and for old-domain URLs after a move. |
| Discovered – currently not indexed | known but not crawled yet | Crawl budget or priority. Use better internal linking and a clean sitemap, and keep the server fast. Normal for big new sites; it shrinks over weeks. |
| Server error (5xx) | the server failed | Check logs, timeouts and rate limits. Make sure bots aren't blocked by a firewall or bot-protection rule. |
| Blocked due to unauthorized request (401) / access forbidden (403) | auth or WAF | Public pages must return 200 to Googlebot. Check the bot-fight or WAF rules. |

## Other reports

- **Sitemaps.** Status should be *Success*, with discovered URLs close to the sitemap's count. *Couldn't fetch* right after submitting often clears itself; re-check the next day, and test the URL with curl.
- **Core Web Vitals.** Field data from real Chrome users, grouped by similar URLs. "Not enough usage data" just means low traffic; use PageSpeed Insights or Lighthouse instead. Fix LCP (big image or hero text late), INP (long JS tasks on input) and CLS (space not reserved for images, ads or embeds).
- **HTTPS.** Every indexed URL should be HTTPS. Non-HTTPS URLs mean mixed links or missing redirects.
- **Enhancements** (Breadcrumbs, FAQ, Product, Video…). Invalid items mean broken JSON-LD. Valid items with warnings are optional fields.
- **Manual actions and Security issues.** Anything other than "No issues detected" is urgent. Read the description, fix it, then request a review.
- **Links.** Top linked pages and anchor text show how the web sees the site. Many links from one host usually means a mirror or an old domain.
- **Removals.** Temporary hiding (about 6 months) only. A permanent removal needs a 404/410 or noindex.
- **URL Inspection.** Live test of one URL: the canonical Google chose, indexing state, the rendered HTML and a screenshot. *Request indexing* has a small daily quota, so use it for important pages only.
- **Settings → Change of address.** For domain moves, in the old property, once the old URLs 301 to the new ones.

## Performance report

- Clicks, impressions, CTR and average position, by query, page, country, device, search appearance or date. It keeps 16 months of data.
- Filter in the URL: `&query=*word` (contains), `&page=*path`, `&num_of_days=7|28|90`, or `&compare_date=...`.
- High impressions with low CTR means the title or description doesn't match the intent; rewrite it.
- Position 5–15 with real impressions is the best place to work: small on-page improvements move these the most.
- Queries for things the site has no page for are content ideas. Queries you rank for on the wrong page mean you should link from that page to the right one, or merge the two.

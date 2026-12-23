---
name: seo-manager
license: MIT
description: Manage a website's search-engine visibility end to end - read Google Search Console (performance, page indexing, sitemaps, enhancements, Core Web Vitals, HTTPS, manual actions, security, links), audit rendered pages, fix titles, descriptions, canonicals, redirects, sitemaps and structured data, target new keywords, then ship and notify search engines. Use when the user asks about SEO, Google ranking, Search Console, indexing, "why isn't my page on Google", keywords to rank for, a site move, Bing Webmaster or IndexNow, or after adding or renaming many pages.
---

# SEO manager

A loop that works on any site: **measure → audit → fix → ship → notify → re-measure**. Every change should trace back to something a report or the audit showed, and every claim on a page must be true.

## 0. Learn the site first (once per project)

Find out, from the repo or by asking:
- **How pages get their HTML.** Static files, server rendering, or a client-side app. Crawlers that run no JavaScript (Discord, Slack, X, Bing's first pass, many AI crawlers) see only the HTML the server sends. A client-only app needs prerendering or SSR before anything else matters.
- **Where titles and descriptions are made.** It's usually one module or template. Fix the generator, never thousands of files by hand.
- **The build, deploy and redirect mechanism.** Examples: `_redirects` (Cloudflare Pages, Netlify), `vercel.json`, nginx, or framework config.
- **The canonical domain.** Check https, www or apex, and the trailing-slash policy. Then make sure every other variant 301s to it.
- **The properties.** Search Console property type (Domain or URL-prefix), Bing Webmaster, and an IndexNow key file if there is one.

If the project already has an SEO skill or notes, read them and follow its rules. This skill is the general method; the project's notes win on specifics.

## 1. Measure: read Search Console

Use the browser tools (the user must be signed in), or the Search Console API if credentials exist. Reports and their URLs, with `RID` = the property, URL-encoded (e.g. `https%3A%2F%2Fexample.com%2F`, or `sc-domain%3Aexample.com`):

| Report | URL `https://search.google.com/search-console/...` | Look for |
|---|---|---|
| Performance | `performance/search-analytics?resource_id=RID&num_of_days=28` | top queries and pages; CTR; position |
| …filtered by word | add `&query=*word` (contains) | demand for a keyword you want to target |
| …filtered by page | add `&page=*/path` | what one page ranks for |
| Page indexing | `index?resource_id=RID` | reasons pages aren't indexed (see references/search-console.md) |
| Sitemaps | `sitemaps?resource_id=RID` | status Success, discovered count matches the sitemap |
| Core Web Vitals | `core-web-vitals?resource_id=RID` | poor or needs-improvement URL groups |
| HTTPS | `https?resource_id=RID` | non-HTTPS URLs |
| Enhancements | `breadcrumbs`, `faq`, `products`, … `?resource_id=RID` | invalid structured-data items |
| Manual actions | `manual-actions?resource_id=RID` | must say "No issues detected" |
| Security issues | `security-issues?resource_id=RID` | must say "No issues detected" |
| Links | `links?resource_id=RID` | top linked pages, linking sites, anchor text |

Tips:
- `get_page_text` reads the tables. Click a reason row to see example URLs; the drilldown page can take a few seconds to fill.
- Data lags 2–3 days. A brand-new property shows "Processing data" for a day or more.
- After a domain move, also read the **old** property: it keeps the history.
- Record a dated baseline, e.g. "impressions for *word over 28 days: 203, avg position 7.4". That's how you'll know later whether a change worked.

For Bing, go to bing.com/webmasters → Search Performance, Site Explorer and Recommendations. Bing can import a property from Search Console.

## 2. Audit every page

For a static build, enumerate the generated HTML files and resolve their public URLs. For a live site, read its sitemap and inspect the listed URLs with the available browsing tools. If a full live audit is impractical, sample URLs across page types and report the coverage. Inspect the initial HTML response to see what is available before JavaScript runs. Group findings by severity:

- **Titles:** missing, too long, duplicated.
- **Descriptions:** missing, length, duplicated, a sentence said twice, cut off with "…".
- **Canonicals:** missing, relative, another host, or a target with no page.
- **noindex pages listed in the sitemap.**
- **h1:** none or several.
- **Open Graph tags.**
- **JSON-LD:** blocks that don't parse.
- **Internal links to URLs with no page.** These are 404s for crawlers. It knows about a `_redirects` file and robots.txt Disallow rules.
- **Sitemap entries with no page.**
- **`lang` and viewport.**

Useful flags:
- `--title-max 70` when the site adds a " | Site Name" suffix.
- `--only "description"` to see one area.
- `--fail-on error` for CI.

Read the counts, then the examples, then group the examples by page type. One generator bug usually explains hundreds of hits. Some findings are intended, such as a noindex style guide, or links to a search page that robots.txt blocks. Say so, and move on.

## 3. Fix: rules that hold everywhere

See `references/checklist.md` for the full list with Google's reasoning. The essentials:

**Titles**
- Unique per page.
- Put the thing's name first, then the searcher's intent: "Trail Running Shoes – sizing & reviews", "Pricing – plans & limits", "How to Reset a Router – step by step".
- About 50–60 characters before any site-name suffix. Google cuts by pixel width and may rewrite titles that are vague, stuffed or the same on every page.

**Descriptions**
- 120–160 characters, unique, built from the page's real facts.
- Not a ranking factor, but they are the snippet and drive the click.
- End on a whole sentence. Never repeat a fact; generators that append "extra facts" need a "was this already said?" check.

**Body text**
- Visible text outweighs meta tags. If you want to rank for a word, the page should talk about it plainly, near the top, in a sentence a person would write.
- Usually one h1 that matches the title's subject.

**Canonicals**
- Absolute URL, to the page itself, or to the page a duplicate copies.
- Query-string variants (`?v=`, `?sort=`, tracking parameters) canonicalize to the clean URL.

**Redirects**
- A URL that was ever public (in a sitemap, linked, or reported in Search Console) gets a permanent 301 to its closest live page, kept forever.
- Never 302 for moves. Never send everything to the home page; Google treats that as a soft 404.

**Sitemaps**
- Only canonical, indexable, 200-status URLs.
- `<lastmod>` = the date the content really changed. Google ignores lastmod that is always "today".
- At most 50,000 URLs or 50 MB per file; use an index file beyond that.
- Point to it from robots.txt.

**robots.txt**
- Blocks crawling, not indexing. To keep a page out of results, use `noindex`, and don't also block it, or Google never sees the noindex.

**Structured data**
- JSON-LD that matches visible content: BreadcrumbList for every page with a trail, Organization/WebSite on the home page, and Article/Product/FAQ only when the page really is one.
- Validate it with the Rich Results Test.

**Internal links**
- Real `<a href>` to real URLs. Every important page reachable in a few clicks from the home page. Descriptive anchor text.

**Speed and mobile**
- Viewport meta, no render-blocking scripts for first paint, images sized and lazy below the fold.
- Core Web Vitals in the field matter more than lab scores.

**Keyword targeting** (when the user names words to rank for):
1. Check demand first: Search Console filter `query=*word`, and related queries on the old property if there was a move.
2. Find the page that should own each word, usually a hub or the home page. Give it the word in its title, h1 or first paragraph, and description.
3. For "brand + thing" searches ("acme widget"), put the brand in the titles of the thing pages when it fits.
4. Write a short, true, plain-language intro that uses the words naturally. Never claim a fact you can't verify, such as who made what or official status. Verify first, or use softer wording that is true ("in the style of X").
5. Don't stuff keywords, make doorway pages, or hide text.

## 4. Ship

1. Rebuild and run the project's own checks. Repeat the same audit over the same URL set and compare the findings.
2. Look at one or two changed pages in a browser.
3. Commit, following the repo's rules about authorship and attribution, then deploy.
4. Inspect the live HTML response for the title, description and canonical. Check the HTTP status and redirect destination of removed URLs. Use Search Console URL Inspection for Google?s view of key pages.

## 5. Notify

- **IndexNow** (Bing, Yandex, Seznam, Naver; *not* Google): POST changed URLs to `https://api.indexnow.org/indexnow` with the site's key. A key file at `/<key>.txt` proves ownership.
- **Google:** a sitemap with accurate lastmod is the scalable way. For a handful of key pages, use Search Console → URL Inspection → Request indexing (small daily quota). Resubmit the sitemap after big structural changes.
- **Site move:** 301 every old URL to its new equivalent, add and verify the new property, then use Settings → Change of address in the old property. Keep the redirects for at least a year, ideally forever.

## 6. Re-measure

Re-check the same Search Console filters 1–2 weeks later, and compare against the dated baseline. Rankings move slowly; titles can take days to update, and new pages weeks to index. Write down what changed and when, so the next session can tell cause from noise.

## What to tell the user

- Lead with numbers and concrete findings: what was broken, how many pages, what was fixed, what was deployed.
- Say what is expected and not a problem, e.g. old-domain URLs "crawled, not indexed" after a move, or noindex utility pages.
- Say what needs the user, e.g. signing in to a tool, OAuth consent, or confirming a fact before it goes on the page.
- Give the date to re-check.

# seo-manager: an SEO skill for Claude Code

A [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills) that manages a website's search visibility end to end. It works on any site and any stack.

1. **Measure:** reads every Google Search Console report: performance, page indexing, sitemaps, Core Web Vitals, HTTPS, enhancements, manual actions, security and links. It records a dated baseline.
2. **Audit:** `scripts/seo_audit.py` checks every page the way a crawler that runs no JavaScript sees it:
   - duplicate or overlong titles
   - descriptions that are missing, repeat themselves or are cut off
   - bad canonicals
   - noindex pages in the sitemap
   - broken internal links (404s)
   - JSON-LD that doesn't parse
   - missing Open Graph tags, and more
3. **Fix:** rules for titles, descriptions, canonicals, redirects, sitemaps, structured data and keyword targeting, all based on Google Search Central guidance.
4. **Ship and notify:** checks the live site as Googlebot, then sends changed URLs to IndexNow (`scripts/indexnow.py`), sitemaps and URL Inspection.
5. **Re-measure:** compares against the baseline 1–2 weeks later.

## Install

Copy the `seo-manager` folder into your skills directory:

```
# for every project
cp -r seo-manager ~/.claude/skills/
# or for one project
cp -r seo-manager <your-project>/.claude/skills/
```

Claude uses it when you ask about SEO, Google ranking, Search Console, indexing, keywords or a site move. You can also call it by name: `/seo-manager`.

## The audit script on its own

Python 3.8+, standard library only.

```
python seo-manager/scripts/seo_audit.py --dir ./dist --base https://example.com
python seo-manager/scripts/seo_audit.py --sitemap https://example.com/sitemap.xml --limit 300
python seo-manager/scripts/seo_audit.py --dir ./dist --base https://example.com --json report.json --fail-on error   # CI
```

On a 13,000-page static site it runs in about 35 seconds.

## Files

```
seo-manager/
  SKILL.md                      the workflow Claude follows
  references/search-console.md  every indexing reason and report, and what to do about it
  references/checklist.md       on-page and technical checklist
  scripts/seo_audit.py          whole-site audit (static build or live sitemap)
  scripts/indexnow.py           submit changed URLs to IndexNow
```

## License

MIT. Made by Paktion.

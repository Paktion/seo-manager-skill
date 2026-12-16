# seo-manager

**A free, open-source SEO skill for Claude that works on any website.**

Point Claude at your site and it does the job of an SEO consultant:
- reads your Google Search Console reports
- audits every page the way Google's crawler sees it
- fixes what's wrong
- tells the search engines

It works with any stack: static sites, Next.js, WordPress exports, Hugo, Astro, single-page apps, anything that serves HTML.

```
/plugin install seo-manager --marketplace Paktion/seo-manager-skill
```

Then ask Claude things like:

> Check my site's SEO and fix what's broken.
> Why isn't my blog showing up on Google?
> Go through my Search Console and tell me what to fix.
> I want to rank for "handmade leather wallets". What should change?
> I'm moving from oldsite.com to newsite.com. Do it without losing traffic.

## What it does

| Step | What happens |
|---|---|
| **1. Measure** | Reads Search Console: performance by query and page, page indexing (every "why not indexed" reason), sitemaps, Core Web Vitals, HTTPS, rich-result enhancements, manual actions, security issues and links. Records a dated baseline so you can see later whether changes worked. |
| **2. Audit** | Runs `seo_audit.py` over every page and reports problems by severity (list below). |
| **3. Fix** | Fixes the template or generator that causes each problem, following Google Search Central guidance: titles, descriptions, canonicals, 301 redirects, sitemaps with real `lastmod`, robots.txt, structured data, internal links, mobile and speed. |
| **4. Ship** | Rebuilds, re-audits, deploys, and checks the live pages as Googlebot sees them. |
| **5. Notify** | Uses your sitemap and URL Inspection for Google, IndexNow for Bing, Yandex, Seznam and Naver, and Change of Address for domain moves. |
| **6. Re-measure** | Compares Search Console against the baseline 1–2 weeks later. |

It never invents facts to rank for a keyword. If a claim can't be checked, it uses softer wording that is still true.

The audit reports these problems:
- missing, duplicate or too-long titles
- descriptions that are missing, duplicated, repeat themselves or are cut off
- canonicals that are missing, relative, on another host or point to a missing page
- noindex pages listed in the sitemap
- missing or multiple h1s
- missing or relative Open Graph tags
- JSON-LD that doesn't parse
- internal links that 404 (it knows `_redirects` and robots.txt)
- sitemap URLs with no page
- missing `lang`, missing viewport, images without alt

## Install

**Claude Code (recommended).** In a session, run:

```
/plugin install seo-manager --marketplace Paktion/seo-manager-skill
```

On older versions, use two steps:

```
/plugin marketplace add Paktion/seo-manager-skill
/plugin install seo-manager@paktion-skills
```

To install by hand instead, copy `seo-manager/skills/seo-manager` into `~/.claude/skills/` (all projects) or into `<project>/.claude/skills/` (one project).

**Claude.ai and the Claude desktop app.** Download `seo-manager.zip` from the [latest release](https://github.com/Paktion/seo-manager-skill/releases/latest). Upload it under Settings → Capabilities → Skills, or at claude.ai/customize/skills. Code execution must be on.

**Claude API.** Upload the `seo-manager/skills/seo-manager` folder with the [Skills API](https://platform.claude.com/docs/en/api/skills-guide). Then reference it in `container.skills`, with the code execution tool on.

To read Search Console, Claude needs browser access (Claude in Chrome, with you signed in to Google) or a Search Console API key. Without either, it still audits the site and fixes problems; it just can't read your Google data.

## Use the audit script without Claude

Python 3.8+, standard library only, no install.

```
# a static build folder: every page, fast (about 35 s for 13,000 pages)
python seo-manager/skills/seo-manager/scripts/seo_audit.py --dir ./dist --base https://example.com

# a live site, sampled from its sitemap
python seo-manager/skills/seo-manager/scripts/seo_audit.py --sitemap https://example.com/sitemap.xml --limit 300

# in CI: fail the build on errors
python seo-manager/skills/seo-manager/scripts/seo_audit.py --dir ./dist --base https://example.com --fail-on error --json seo-report.json
```

Useful flags:
- `--title-max 70` if your titles end in " | Site Name".
- `--only description` to show one area.
- `--skip 'drafts/'` to leave files out.
- `--no-pretty` if your URLs end in `.html`.

To notify Bing and the other IndexNow engines:

```
python seo-manager/skills/seo-manager/scripts/indexnow.py --key YOUR_KEY --sitemap https://example.com/sitemap.xml --since 2026-12-01
```

## Repository layout

```
.claude-plugin/marketplace.json        plugin marketplace (paktion-skills)
seo-manager/                           the plugin
  .claude-plugin/plugin.json
  skills/seo-manager/
    SKILL.md                           the workflow Claude follows
    references/search-console.md       every Search Console report and indexing reason, and what to do
    references/checklist.md            on-page and technical SEO checklist
    scripts/seo_audit.py               whole-site audit (static build or live sitemap)
    scripts/indexnow.py                submit changed URLs to IndexNow
```

## Contributing

This repo is a collection of skills: add a new one as `seo-manager/skills/<name>/SKILL.md`. Issues and pull requests are welcome, especially new audit checks, fixes for other frameworks, and other search engines. Keep the scripts dependency-free.

## License

MIT © Paktion. Not affiliated with Google or Anthropic. "Google" and "Search Console" are trademarks of Google LLC.

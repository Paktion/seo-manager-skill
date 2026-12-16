#!/usr/bin/env python3
"""seo_audit.py: on-page SEO audit for a whole site, from a static build folder or a live sitemap.

Standard library only (Python 3.8+). It reads every page the way a crawler that runs no JavaScript does
and reports problems Google Search Console would show you later, or never explain at all.

  python seo_audit.py --dir ./dist --base https://example.com            # a static build (fast, every page)
  python seo_audit.py --sitemap https://example.com/sitemap.xml --limit 300   # a live site (sampled, polite)
  python seo_audit.py --dir ./dist --base https://example.com --json report.json --fail-on error

Checks (severity in brackets):
  title       [error] missing, [warn] longer than 60 characters or shorter than 10, [error] shared by several pages
  description [error] missing, [warn] under 70 or over 160 characters, [warn] shared by several pages,
              [warn] says the same sentence or clause twice, [info] cut off with an ellipsis
  canonical   [warn] missing, [error] relative, [error] another host, [warn] points to a page the build doesn't have
  robots      [error] noindex page listed in the sitemap, [info] noindex pages
  h1          [warn] none, [info] more than one
  social      [warn] no og:title / og:description / og:image, [error] relative og:image
  structured  [error] JSON-LD that doesn't parse, [warn] JSON-LD without @context
  links       [error] internal link to a URL with no page (a 404 for crawlers); knows _redirects and robots.txt
  sitemap     [error] sitemap URL with no page, [info] pages not in the sitemap
  basics      [warn] no <html lang>, [warn] no viewport meta, [info] <img> without alt
"""
import argparse
import concurrent.futures as cf
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from html.parser import HTMLParser

UA = 'seo-audit/1.0 (+https://github.com/Paktion/seo-manager-skill)'
SEV = {'error': 3, 'warn': 2, 'info': 1}


class Page(HTMLParser):
    """collects what a non-JS crawler reads: head tags, h1s, links, images, JSON-LD"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self._in_title = False
        self.meta = {}           # name/property (lowercased) -> content
        self.canonical = None
        self.lang = None
        self.h1 = 0
        self.links = []
        self.img_no_alt = 0
        self.jsonld = []
        self._in_ld = False
        self._ld = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or '') for k, v in attrs}
        if tag == 'html':
            self.lang = a.get('lang')
        elif tag == 'title' and self.title is None:
            self._in_title = True
            self.title = ''
        elif tag == 'meta':
            key = (a.get('name') or a.get('property') or '').lower()
            if key and key not in self.meta:
                self.meta[key] = a.get('content', '')
        elif tag == 'link' and 'canonical' in a.get('rel', '').lower().split():
            self.canonical = a.get('href')
        elif tag == 'h1':
            self.h1 += 1
        elif tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        elif tag == 'img' and 'alt' not in a:
            self.img_no_alt += 1
        elif tag == 'script' and a.get('type', '').lower() == 'application/ld+json':
            self._in_ld = True
            self._ld = []

    def handle_endtag(self, tag):
        if tag == 'title':
            self._in_title = False
        elif tag == 'script' and self._in_ld:
            self._in_ld = False
            self.jsonld.append(''.join(self._ld))

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_ld:
            self._ld.append(data)


def parse(text):
    p = Page()
    try:
        p.feed(text)
    except Exception:  # broken markup: keep what was read
        pass
    return {
        'title': re.sub(r'\s+', ' ', p.title or '').strip() if p.title is not None else None,
        'desc': re.sub(r'\s+', ' ', p.meta.get('description', '')).strip() if 'description' in p.meta else None,
        'robots': (p.meta.get('robots', '') + ',' + p.meta.get('googlebot', '')).lower(),
        'canonical': p.canonical, 'lang': p.lang, 'h1': p.h1, 'links': p.links, 'img_no_alt': p.img_no_alt,
        'og': {k: p.meta.get(k) for k in ('og:title', 'og:description', 'og:image')},
        'viewport': 'viewport' in p.meta, 'jsonld': p.jsonld,
    }


# ---------- reading pages ----------
def url_path_for_file(rel, pretty=True):
    """dist/a/b.html -> /a/b (pretty URLs) ; dist/a/index.html -> /a/ ; dist/index.html -> /"""
    rel = rel.replace(os.sep, '/')
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    if pretty and rel.endswith('.html'):
        return '/' + rel[:-5]
    return '/' + rel


def read_file(args):
    full, rel, pretty = args
    with open(full, encoding='utf-8', errors='replace') as f:
        return url_path_for_file(rel, pretty), parse(f.read())


def load_dir(root, pretty, skip):
    jobs = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if not x.startswith('.') and x != 'node_modules']
        for fn in files:
            if fn.endswith('.html'):
                full = os.path.join(d, fn)
                rel = os.path.relpath(full, root)
                if any(re.search(s, rel.replace(os.sep, '/')) for s in skip):
                    continue
                jobs.append((full, rel, pretty))
    pages = {}
    with cf.ProcessPoolExecutor() as ex:
        for path, data in ex.map(read_file, jobs, chunksize=64):
            pages[path] = data
    return pages


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.geturl(), r.read().decode('utf-8', 'replace')


def sitemap_urls(url, seen=None):
    seen = seen if seen is not None else set()
    if url in seen:
        return []
    seen.add(url)
    _, _, body = fetch(url)
    locs = [html.unescape(x) for x in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', body)]
    if '<sitemapindex' in body:
        out = []
        for sm in locs:
            out += sitemap_urls(sm, seen)
        return out
    return locs


def load_live(urls, limit, delay):
    pages, status = {}, {}
    for u in urls[:limit] if limit else urls:
        path = urllib.parse.urlsplit(u).path or '/'
        try:
            code, final, body = fetch(u)
            status[path] = (code, final)
            pages[path] = parse(body)
        except urllib.error.HTTPError as e:
            status[path] = (e.code, u)
        except Exception as e:  # network trouble: note it and go on
            status[path] = (0, str(e))
        time.sleep(delay)
    return pages, status


def load_redirects(fn):
    """Cloudflare Pages / Netlify _redirects: '/from /to [code]' per line; ':splat' and '*' become prefixes"""
    exact, prefixes = set(), []
    if not fn or not os.path.exists(fn):
        return exact, prefixes
    for line in open(fn, encoding='utf-8'):
        parts = line.split('#', 1)[0].split()
        if len(parts) >= 2 and parts[0].startswith('/'):
            src = parts[0]
            if '*' in src or ':' in src:
                prefixes.append(re.split(r'[*:]', src, 1)[0])
            else:
                exact.add(src.rstrip('/') or '/')
    return exact, prefixes


# ---------- checks ----------
def clauses(desc):
    """the sentences and clauses of a description, normalised, for spotting repeats"""
    parts = re.split(r'(?<=[.!?;])\s+|;\s*', desc)
    return [re.sub(r'[^a-z0-9 ]', '', p.lower()).strip() for p in parts if len(p.strip()) > 12]


def load_disallow(fn):
    """robots.txt Disallow prefixes for every crawler ('User-agent: *'): links there are not crawled, so not checked"""
    out, on = [], False
    if not fn or not os.path.exists(fn):
        return out
    for line in open(fn, encoding='utf-8'):
        k, _, v = line.split('#', 1)[0].partition(':')
        k, v = k.strip().lower(), v.strip()
        if k == 'user-agent':
            on = v == '*'
        elif k == 'disallow' and on and v:
            out.append(v.rstrip('*'))
    return out


def audit(pages, base, sitemap, redirects, live_status=None, disallow=(), title_max=60):
    issues = defaultdict(list)   # (sev, check) -> [(path, detail)]
    add = lambda sev, check, path, detail='': issues[(sev, check)].append((path, detail))
    host = urllib.parse.urlsplit(base).netloc if base else None
    norm = lambda p: (p.rstrip('/') or '/')
    have = {norm(p) for p in pages}
    redir_exact, redir_pre = redirects
    sitemap_paths = {norm(urllib.parse.urlsplit(u).path or '/') for u in sitemap} if sitemap else set()
    titles, descs = defaultdict(list), defaultdict(list)

    for path, p in sorted(pages.items()):
        noindex = 'noindex' in p['robots']
        if noindex:
            add('info', 'robots: noindex page', path)
            if norm(path) in sitemap_paths:
                add('error', 'robots: noindex page listed in the sitemap', path)
        # title
        t = p['title']
        if not t:
            add('error', 'title: missing or empty', path)
        else:
            if not noindex:
                titles[t].append(path)
            if len(t) > title_max:
                add('warn', f'title: over {title_max} characters (Google may cut or rewrite it)', path, f'{len(t)}: {t}')
            elif len(t) < 10:
                add('warn', 'title: under 10 characters', path, t)
        # description
        d = p['desc']
        if not d:
            add('error', 'description: missing or empty', path)
        else:
            if not noindex:
                descs[d].append(path)
            if len(d) > 160:
                add('warn', 'description: over 160 characters', path, f'{len(d)}: {d}')
            elif len(d) < 70:
                add('warn', 'description: under 70 characters', path, f'{len(d)}: {d}')
            cl = clauses(d)
            rep = sorted({c for c in cl if cl.count(c) > 1})
            if rep:
                add('warn', 'description: repeats itself', path, f'"{rep[0]}" in: {d}')
            if d.endswith(('…', '...')):
                add('info', 'description: cut off with an ellipsis', path, d)
        # canonical
        c = p['canonical']
        if not c:
            add('warn', 'canonical: missing', path)
        else:
            u = urllib.parse.urlsplit(c)
            if not u.scheme:
                add('error', 'canonical: relative URL', path, c)
            elif host and u.netloc != host:
                add('error', 'canonical: points to another host', path, c)
            elif pages and norm(u.path or '/') not in have and live_status is None:
                add('warn', 'canonical: target has no page in the build', path, c)
        # headings, social, basics
        if p['h1'] == 0:
            add('warn', 'h1: none in the HTML', path)
        elif p['h1'] > 1:
            add('info', 'h1: more than one', path, str(p['h1']))
        for k in ('og:title', 'og:description', 'og:image'):
            if not p['og'].get(k):
                add('warn', f'social: no {k}', path)
        img = p['og'].get('og:image')
        if img and not re.match(r'https?://', img):
            add('error', 'social: og:image is not an absolute URL', path, img)
        if not p['lang']:
            add('warn', 'basics: no <html lang>', path)
        if not p['viewport']:
            add('warn', 'basics: no viewport meta (mobile-first indexing)', path)
        if p['img_no_alt']:
            add('info', 'basics: <img> without alt', path, str(p['img_no_alt']))
        # structured data
        for block in p['jsonld']:
            try:
                data = json.loads(block)
                items = data if isinstance(data, list) else [data]
                if not any(isinstance(x, dict) and '@context' in x for x in items):
                    add('warn', 'structured: JSON-LD without @context', path)
            except ValueError as e:
                add('error', 'structured: JSON-LD does not parse', path, str(e)[:80])
        # internal links (static builds: does a page answer at that URL, or a redirect?)
        if live_status is None:
            for href in set(p['links']):
                u = urllib.parse.urlsplit(urllib.parse.urljoin((base or 'https://x.invalid') + path, href))
                if u.scheme not in ('http', 'https') or (host and u.netloc != host) or (not host and u.netloc != 'x.invalid'):
                    continue
                target = norm(urllib.parse.unquote(u.path) or '/')
                if target in have or target in redir_exact or any(target.startswith(x) for x in redir_pre) or any(target.startswith(x) for x in disallow):
                    continue
                if re.search(r'\.[a-z0-9]{2,5}$', target, re.I):   # a file (image, pdf, xml): not a page
                    continue
                add('error', 'links: internal link to a URL with no page (404 for crawlers)', path, href)

    for t, ps in titles.items():
        if len(ps) > 1:
            add('error', 'title: same title on several pages', ps[0], f'{len(ps)} pages: "{t}" e.g. {", ".join(ps[:4])}')
    for d, ps in descs.items():
        if len(ps) > 1:
            add('warn', 'description: same description on several pages', ps[0], f'{len(ps)} pages: "{d[:90]}" e.g. {", ".join(ps[:4])}')
    if sitemap_paths:
        for sp in sorted(sitemap_paths - have):
            if live_status is None or (live_status.get(sp, (200,))[0] != 200):
                add('error', 'sitemap: URL with no page', sp, str((live_status or {}).get(sp, '')))
        if live_status is None:
            missing = sorted(p for p in have - sitemap_paths if not ('noindex' in pages.get(p, pages.get(p + '/', {'robots': ''}))['robots']))
            for sp in missing:
                add('info', 'sitemap: indexable page not in the sitemap', sp)
    for path, (code, final) in (live_status or {}).items():
        if code != 200:
            add('error', f'http: status {code}', path, final)
        elif base and norm(urllib.parse.urlsplit(final).path or '/') != norm(path):
            add('warn', 'http: sitemap URL redirects (list the final URL instead)', path, final)
    return issues


def report(issues, examples, out_json=None, total=0):
    rows = sorted(issues.items(), key=lambda kv: (-SEV[kv[0][0]], -len(kv[1]), kv[0][1]))
    print(f'pages audited: {total}')
    if not rows:
        print('no issues found')
    for (sev, check), found in rows:
        print(f'\n[{sev.upper()}] {check}: {len(found)}')
        for path, detail in found[:examples]:
            print(f'   {path}' + (f'  -- {detail[:220]}' if detail else ''))
    if out_json:
        with open(out_json, 'w', encoding='utf-8') as f:
            json.dump([{'severity': s, 'check': c, 'count': len(v), 'items': [{'path': p, 'detail': d} for p, d in v]} for (s, c), v in rows], f, indent=1)
        print(f'\nfull report: {out_json}')
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--dir', help='static build folder (every .html file is a page)')
    src.add_argument('--sitemap', help='live sitemap URL to sample pages from')
    ap.add_argument('--base', help='the site URL, e.g. https://example.com (needed with --dir)')
    ap.add_argument('--sitemap-file', help='with --dir: the local sitemap.xml (default: <dir>/sitemap.xml)')
    ap.add_argument('--redirects', help='with --dir: a _redirects file (default: <dir>/_redirects)')
    ap.add_argument('--no-pretty', action='store_true', help='with --dir: URLs keep .html (no pretty URLs)')
    ap.add_argument('--skip', action='append', default=[], help='regex of build files to leave out (e.g. ^404\\.html$); repeatable')
    ap.add_argument('--limit', type=int, default=200, help='with --sitemap: pages to fetch (0 = all)')
    ap.add_argument('--delay', type=float, default=0.3, help='with --sitemap: seconds between requests')
    ap.add_argument('--title-max', type=int, default=60, help='warn on titles longer than this (count the site-name suffix too)')
    ap.add_argument('--examples', type=int, default=5, help='examples printed per check')
    ap.add_argument('--json', help='write the full report here')
    ap.add_argument('--only', help='regex: print only checks whose name matches')
    ap.add_argument('--fail-on', choices=['error', 'warn', 'never'], default='never', help='exit 1 when issues of this severity exist')
    a = ap.parse_args()

    if a.dir:
        skip = a.skip or [r'(^|/)404\.html$']
        pages = load_dir(a.dir, not a.no_pretty, skip)
        smf = a.sitemap_file or os.path.join(a.dir, 'sitemap.xml')
        sm = []
        if os.path.exists(smf):
            body = open(smf, encoding='utf-8').read()
            sm = [html.unescape(x) for x in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', body)]
        issues = audit(pages, a.base, sm, load_redirects(a.redirects or os.path.join(a.dir, '_redirects')),
                       disallow=load_disallow(os.path.join(a.dir, 'robots.txt')), title_max=a.title_max)
    else:
        urls = sitemap_urls(a.sitemap)
        base = a.base or '{0.scheme}://{0.netloc}'.format(urllib.parse.urlsplit(a.sitemap))
        pages, status = load_live(urls, a.limit, a.delay)
        sampled = urls[:a.limit] if a.limit else urls
        issues = audit(pages, base, sampled, (set(), []), live_status=status, title_max=a.title_max)
    if a.only:
        issues = {k: v for k, v in issues.items() if re.search(a.only, k[1])}
    rows = report(issues, a.examples, a.json, len(pages))
    if a.fail_on != 'never' and any(SEV[s] >= SEV[a.fail_on] for (s, _), _v in rows):
        sys.exit(1)


if __name__ == '__main__':
    main()

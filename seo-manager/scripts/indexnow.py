#!/usr/bin/env python3
"""indexnow.py: tell Bing, Yandex, Seznam and Naver (not Google) which URLs changed.

Standard library only. Needs an IndexNow key: any 8-128 character hex/alnum string, served as a text file
containing the key at https://<host>/<key>.txt (or at --key-location).

  python indexnow.py --key 0123abcd... --sitemap https://example.com/sitemap.xml          # every URL in the sitemap
  python indexnow.py --key 0123abcd... --host example.com https://example.com/a https://example.com/b
  python indexnow.py --key 0123abcd... --sitemap ./dist/sitemap.xml --since 2026-12-01   # only URLs with a newer lastmod

Up to 10,000 URLs per request; larger lists are sent in batches. HTTP 200 or 202 means accepted.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request

ENDPOINT = 'https://api.indexnow.org/indexnow'


def read_sitemap(src):
    if re.match(r'https?://', src):
        req = urllib.request.Request(src, headers={'User-Agent': 'indexnow-submit/1.0'})
        body = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
    else:
        body = open(src, encoding='utf-8').read()
    out = []
    for block in re.findall(r'<url>(.*?)</url>', body, re.S) or []:
        loc = re.search(r'<loc>\s*([^<\s]+)', block)
        mod = re.search(r'<lastmod>\s*([^<\s]+)', block)
        if loc:
            out.append((loc.group(1), mod.group(1) if mod else ''))
    if '<sitemapindex' in body:
        for sm in re.findall(r'<loc>\s*([^<\s]+)', body):
            out += read_sitemap(sm)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('urls', nargs='*')
    ap.add_argument('--key', required=True)
    ap.add_argument('--host', help='default: the host of the first URL')
    ap.add_argument('--key-location', help='default: https://<host>/<key>.txt')
    ap.add_argument('--sitemap', help='URL or local path of a sitemap (or sitemap index)')
    ap.add_argument('--since', help='with --sitemap: only URLs whose lastmod is on or after this date (YYYY-MM-DD)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    urls = list(a.urls)
    if a.sitemap:
        urls += [u for u, mod in read_sitemap(a.sitemap) if not a.since or (mod and mod[:10] >= a.since)]
    urls = list(dict.fromkeys(urls))
    if not urls:
        sys.exit('no URLs to submit')
    host = a.host or urllib.parse.urlsplit(urls[0]).netloc
    urls = [u for u in urls if urllib.parse.urlsplit(u).netloc == host]
    print(f'{len(urls)} URLs for {host}')
    for i in range(0, len(urls), 10000):
        batch = urls[i:i + 10000]
        payload = {'host': host, 'key': a.key, 'urlList': batch}
        if a.key_location:
            payload['keyLocation'] = a.key_location
        if a.dry_run:
            print(f'dry run: would send {len(batch)} URLs, first {batch[0]}')
            continue
        req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(), method='POST',
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                print(f'URLs {i + 1}-{i + len(batch)}: HTTP {r.status}')
        except urllib.error.HTTPError as e:
            print(f'URLs {i + 1}-{i + len(batch)}: HTTP {e.code} {e.read()[:200]!r}')
            sys.exit(1)


if __name__ == '__main__':
    main()

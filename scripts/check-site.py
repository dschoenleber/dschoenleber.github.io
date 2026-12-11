#!/usr/bin/env python3
"""Build and check Hugo without Ruby or Jekyll; optionally compare a Jekyll artifact."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://dschoenleber.github.io'
POSTS = {
    '/ml-model-selection/': ('2021-05-20', 'matryoshka'),
    '/pandas-json-performance/': ('2021-06-04', 'orjson'),
    '/challenges-building-data-driven-orgs/': ('2021-08-03', 'Goldberg'),
}
ROUTES = {'/', '/404.html', '/about/', '/search/', '/posts/', '/feed.xml',
          '/sitemap.xml', '/index.json', '/robots.txt', *POSTS}
ATOM = {'a': 'http://www.w3.org/2005/Atom'}
DRAFT = 'draftfixtureqzjrp'


class Markup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    @property
    def ids(self):
        return {attrs['id'] for _, attrs in self.tags if 'id' in attrs}

    @property
    def headings(self):
        return {attrs['id'] for tag, attrs in self.tags
                if tag in {'h2', 'h3', 'h4', 'h5', 'h6'} and 'id' in attrs}


def route_file(root, path):
    file = root / path.lstrip('/')
    return file / 'index.html' if file.is_dir() else file


def page_url(root, file):
    route = file.relative_to(root).as_posix()
    if file.name == 'index.html':
        route = route.removesuffix('index.html')
    return f'{SITE}/{route}'


def check_references(root, base, references, pages):
    errors = []
    for reference in references:
        url = urlsplit(urljoin(base, reference))
        if url.scheme not in {'http', 'https'} or url.netloc != urlsplit(SITE).netloc:
            continue
        target = route_file(root, unquote(url.path))
        if not target.is_file() or (url.fragment and target in pages and
                                    unquote(url.fragment) not in pages[target].ids):
            errors.append(f'{base}: missing target {reference!r}')
    if errors:
        raise SystemExit('\n'.join(sorted(set(errors))))


def references(markup):
    for _, attrs in markup.tags:
        for name in ('href', 'src', 'poster'):
            if attrs.get(name):
                yield attrs[name]
        if attrs.get('http-equiv', '').lower() == 'refresh':
            yield attrs['content'].split('url=', 1)[1]
        if attrs.get('property') in {'og:image', 'og:url'}:
            yield attrs['content']


def feed_entries(root):
    feed = ET.parse(root / 'feed.xml').getroot()
    assert feed.tag == f'{{{ATOM["a"]}}}feed'
    assert feed.findtext('a:id', namespaces=ATOM) == SITE + '/feed.xml'
    self_link = feed.find('a:link[@rel="self"]', ATOM)
    assert self_link.attrib == {'href': SITE + '/feed.xml', 'rel': 'self',
                                'type': 'application/atom+xml'}
    entries = {}
    for entry in feed.findall('a:entry', ATOM):
        url = entry.find('a:link[@rel="alternate"]', ATOM).get('href')
        entry_id = entry.findtext('a:id', namespaces=ATOM)
        date = entry.findtext('a:published', namespaces=ATOM)
        assert url not in entries and entry_id == url.rstrip('/')
        entries[url] = (entry_id, date)
    return feed, entries


def check_site(out, baseline):
    for route in sorted(ROUTES):
        assert route_file(out, route).is_file(), f'Missing {route}'
    pages = {file: Markup(file.read_text(encoding='utf-8')) for file in out.rglob('*.html')}
    for file, markup in pages.items():
        check_references(out, page_url(out, file), references(markup), pages)
        assert 'twitter:' not in file.read_text(encoding='utf-8').lower(), file
    for folder in ('assets/images', 'assets/docs'):
        for source in (ROOT / folder).rglob('*'):
            if source.is_file():
                assert source.read_bytes() == (out / source.relative_to(ROOT)).read_bytes(), source
    assert (out / 'assets/docs/thesis_ds.pdf').is_file()
    fav = out / 'assets/images/favicons'
    check_references(out, SITE + '/assets/images/favicons/site.webmanifest',
                     (item['src'] for item in json.loads((fav / 'site.webmanifest').read_text())['icons']), pages)
    check_references(out, SITE + '/assets/images/favicons/browserconfig.xml',
                     (node.get('src') for node in ET.parse(fav / 'browserconfig.xml').iter() if 'src' in node.attrib), pages)

    search = json.loads((out / 'index.json').read_text())
    indexed = {row['permalink']: row for row in search}
    for route, (_, term) in POSTS.items():
        assert term.lower() in indexed[SITE + route]['content'].lower(), route
        article = pages[route_file(out, route)]
        assert any(tag == 'details' and 'toc' in attrs.get('class', '').split()
                   for tag, attrs in article.tags), route
        return_links = [i for i, (tag, attrs) in enumerate(article.tags)
                        if tag == 'nav' and attrs.get('class') == 'post-return']
        assert len(return_links) == 2, route
        top, bottom = return_links
        title = next(i for i, (tag, attrs) in enumerate(article.tags)
                     if tag == 'h1' and 'post-title' in attrs.get('class', '').split())
        content = next(i for i, (tag, attrs) in enumerate(article.tags)
                       if tag == 'div' and 'post-content' in attrs.get('class', '').split())
        assert top < title < content < bottom, route
        assert all(article.tags[i + 1] == ('a', {'href': '/posts/'}) for i in return_links), route
    for route in ('/', '/about/', '/search/', '/posts/'):
        assert not any(attrs.get('class') == 'post-return'
                       for _, attrs in pages[route_file(out, route)].tags), route
    model = pages[route_file(out, '/ml-model-selection/')]
    citation_targets = {attrs['href'] for _, attrs in model.tags if attrs.get('class') == 'footnote-ref'}
    return_targets = {attrs['href'] for _, attrs in model.tags if attrs.get('class') == 'footnote-backref'}
    assert citation_targets == {f'#fn:{i}' for i in range(1, 5)}
    assert return_targets == {f'#fnref:{i}' for i in range(1, 5)} | {f'#fnref{i}:2' for i in range(1, 4)}
    assert SITE + '/about/' in indexed and SITE + '/search/' not in indexed
    check_references(out, SITE, indexed, pages)
    code = pages[route_file(out, '/pandas-json-performance/')]
    for css_class in ('chroma', 'language-python', 'nf'):
        assert any(css_class in attrs.get('class', '').split() for _, attrs in code.tags), css_class
    home = (out / 'index.html').read_text(encoding='utf-8')
    assert 'written by' not in home.lower()
    assert '<link rel="alternate" type="application/atom+xml"' in home

    sitemap = [node.text for node in ET.parse(out / 'sitemap.xml').findall('.//{*}loc')]
    assert {SITE + route for route in ('/', '/about/', *POSTS)} <= set(sitemap)
    check_references(out, SITE, sitemap, pages)
    feed, entries = feed_entries(out)
    check_references(out, SITE, entries, pages)
    for route, (date, _) in POSTS.items():
        if len(entries) < 10 or SITE + route in entries:
            assert entries[SITE + route] == (SITE + route.rstrip('/'), date + 'T00:00:00+02:00')
    assert {SITE + '/about/', SITE + '/search/'}.isdisjoint(entries)
    for entry in feed.findall('a:entry', ATOM):
        content = entry.find('a:content[@type="html"]', ATOM)
        base = content.get('{http://www.w3.org/XML/1998/namespace}base')
        assert content.text and content.text.lstrip().startswith('<'), base
        check_references(out, base, references(Markup(content.text)), pages)

    if baseline:
        _, old_entries = feed_entries(baseline)
        assert all(entries.get(url) == value for url, value in old_entries.items())
        for route in POSTS:
            old = Markup(route_file(baseline, route).read_text(encoding='utf-8'))
            current = pages[route_file(out, route)]
            old_anchors = old.headings | {id_ for id_ in old.ids if id_.startswith(('fn:', 'fnref:'))}
            assert old_anchors <= current.ids, (route, old_anchors - current.ids)
        for folder in ('assets/images', 'assets/docs'):
            for old in (baseline / folder).rglob('*'):
                if old.is_file():
                    assert old.read_bytes() == (out / old.relative_to(baseline)).read_bytes(), old
    print(f'Checked routes, links and fragments across {len(pages)} HTML files, assets, search index, highlighting, Atom and sitemap.')
    if baseline:
        print('Matched Jekyll entry IDs/dates, post anchors and image/PDF bytes.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hugo', default='hugo', help='Hugo executable (default: hugo on PATH)')
    parser.add_argument('--baseline', type=Path, help='optional production-style Jekyll build directory')
    args = parser.parse_args()

    def build(out, *flags):
        subprocess.run([args.hugo, '--source', str(ROOT), '--destination', str(out),
                        '--baseURL', SITE + '/', '--panicOnWarning', *flags], check=True)

    with TemporaryDirectory(prefix='moving-upwards-') as tmp:
        temp = Path(tmp)
        out = temp / 'site'
        build(out)
        check_site(out, args.baseline)

        content = temp / 'content'
        shutil.copytree(ROOT / 'content', content)
        (content / 'posts' / f'{DRAFT}.md').write_text(
            f'---\ntitle: {DRAFT}\ndate: 2000-01-01\ndraft: true\n---\n\n{DRAFT}\n', encoding='utf-8')
        (content / 'math-check.md').write_text(r'''---
title: Math rendering check
---

Inline \(x^2\) and display:

$$
\sum_{n=1}^{\infty}\frac{1}{n^2}
$$
''', encoding='utf-8')
        normal = temp / 'normal'
        preview = temp / 'draft-enabled'
        build(normal, '--contentDir', str(content))
        build(preview, '--contentDir', str(content), '--buildDrafts')
        draft_file = f'posts/{DRAFT}/index.html'
        assert not (normal / draft_file).exists()
        assert (preview / draft_file).is_file()
        for name in ('index.json', 'sitemap.xml', 'feed.xml', 'index.html', 'posts/index.html'):
            assert DRAFT not in (normal / name).read_text(encoding='utf-8'), name
        assert DRAFT in (preview / 'index.json').read_text(encoding='utf-8')
        math = Markup((normal / 'math-check/index.html').read_text(encoding='utf-8'))
        modes = {attrs.get('display', 'inline') for tag, attrs in math.tags if tag == 'math'}
        assert modes == {'inline', 'block'}, modes
        assert any(tag == 'mfrac' for tag, _ in math.tags)
        print('Verified inline/display MathML and draft exclusion with a draft-enabled positive control.')


if __name__ == '__main__':
    main()

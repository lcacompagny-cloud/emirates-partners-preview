#!/usr/bin/env python3
"""Verify the isolated review copy without a browser."""
import argparse
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.tags = [], [], []
        self.feed(text)
    def handle_starttag(self, name, raw):
        attrs = dict(raw)
        self.tags.append((name, attrs))
        if attrs.get('id'):
            self.ids.append(attrs['id'])
        for key in ('href','src','srcset'):
            if attrs.get(key):
                self.links.append((name, key, attrs[key]))

def run():
    p=argparse.ArgumentParser()
    p.add_argument('preview',type=Path)
    root=p.parse_args().preview.resolve()
    pages={f:Page(f.read_text(encoding='utf-8')) for f in root.rglob('*.html')}
    assert len(pages)==13
    errors=[]; refs=0
    def check(ok, message):
        if not ok: errors.append(message)
    for path, page in pages.items():
        rel=path.relative_to(root)
        tags=page.tags
        check(any(t=='body' and 'theme-b' in a.get('class','').split() and 'theme-a' not in a.get('class','').split() for t,a in tags),f'{rel}: incorrect theme')
        for t,a in tags:
            for raw in re.findall(r"url\(([^)]+)\)",a.get('style','')):
                target=((root/'assets' if '--tile-image:' in a.get('style','') else path.parent)/unquote(urlsplit(raw.strip("'\" ")).path)).resolve()
                check(target.is_relative_to(root) and target.is_file(),f'{rel}: missing inline background {raw}')

        check(sum(t=='h1' for t,a in tags)==1, f'{rel}: H1')
        check(any(t=='meta' and a.get('name')=='robots' and a.get('content')=='noindex,nofollow' for t,a in tags),f'{rel}: robots')
        check(all(v==1 for v in Counter(page.ids).values()),f'{rel}: duplicate ID')
        check(any(t=='a' and a.get('href')=='mailto:emirates.partners1@gmail.com' for t,a in tags),f'{rel}: contact email')
        check(any(t=='a' and a.get('href')=='https://wa.me/971558928572' for t,a in tags),f'{rel}: WhatsApp')
        for t,a in tags:
            if t=='img': check('alt' in a, f'{rel}: missing image alt')
            if t=='a' and a.get('target')=='_blank':
                check('noopener' in a.get('rel','').split(),f'{rel}: rel on {a.get("href")}')
            if t=='form':
                check(a.get('data-submit-endpoint')=='',f'{rel}: active form prohibited')
                check(a.get('onsubmit')=='return false;',f'{rel}: form fallback')
        for name,key,value in page.links:
            u=urlsplit(value)
            if u.scheme or u.netloc: continue
            refs+=1
            target=(path.parent/unquote(u.path)).resolve() if u.path else path
            check(target.is_relative_to(root),f'{rel}: link escapes package {value}')
            check(target.is_file(),f'{rel}: missing {value}')
            if target in pages and u.fragment:
                check(unquote(u.fragment) in pages[target].ids,f'{rel}: missing fragment {value}')
    home=(root/'index.html').read_text()
    check('hero-b.webp' in home and 'hero-a.webp' not in home,'Incorrect hero')
    check('ep-support ep-reassurance' in home and home.count('class="ep-tile ')==5,'Missing support carousel')
    check('accompagnement.css' in home and 'accompagnement.js' in home,'Missing support styles/scripts')
    for stylesheet in (root/'assets').glob('*.css'):
        for raw in re.findall(r"url\(([^)]+)\)",stylesheet.read_text()):
            target=(stylesheet.parent/unquote(urlsplit(raw.strip("'\" ")).path)).resolve()
            check(target.is_relative_to(root) and target.is_file(),f'{stylesheet.name}: missing local resource {raw}')
    css=(root/'assets'/'ep-fonts.css').read_text()
    fonts=re.findall(r'url\("([^"]+)"\)', css)
    check(len(fonts)==8,'Expected eight local font faces')
    for name in fonts:
        path=root/'assets'/name
        check(path.is_file() and path.read_bytes()[:4]==b'wOFF',f'Invalid font: {name}')
    check(not (root/'CNAME').exists(),'CNAME must not exist')
    check(not (root/'sitemap.xml').exists(),'Sitemap must not exist')
    if errors: raise SystemExit('\n'.join(errors))
    print(f'PASS: 13 pages, {refs} internal references, headings, unique IDs, media alt, eight local font faces, contact, safe links, noindex, inactive form and no production configuration.')
if __name__=='__main__':run()

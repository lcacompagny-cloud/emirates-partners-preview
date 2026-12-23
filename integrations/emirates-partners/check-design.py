#!/usr/bin/env python3
"""Lock approved Prestige A to the verified commit and the original projet-b path."""
import argparse, hashlib, re, subprocess
from pathlib import Path
from html.parser import HTMLParser

BASE='39ee5aeb0e92602c156052d2b136607d8638ca93'
ROOT=Path(__file__).resolve().parents[2]
def original(path):
    return subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT)
def get(s,tag):
    return re.search(r'<'+tag+r'\b.*?</'+tag+'>',s,re.S).group()
def sections(s):
    return re.findall(r'<section[^>]*class="([^"]+)"',get(s,'main'))
def capsule_titles(s):
    fragment=s[s.index('class="ep-track"'):s.index('class="ep-controls"')]
    return re.findall(r'<h3>(.*?)</h3>',fragment,re.S)
def main():
    p=argparse.ArgumentParser();p.add_argument('preview',type=Path);p.add_argument('--local-baseline',type=Path)
    args=p.parse_args();root=args.preview
    def read(path):
        return (args.local_baseline/path).read_bytes() if args.local_baseline else original(path)
    before=read('projet-b/index.html').decode();after=(root/'index.html').read_text()
    assert 'Version A' in read('index.html').decode() and 'href="projet-b/index.html">Explorer la version A' in read('index.html').decode()
    for signature in ('theme-b','hero-b.webp','href="#accompagnement"','ep-support ep-reassurance','ep-shift','ep-prev','ep-next','ep-dots','ep-pause','accompagnement.css','accompagnement.js'):
        assert signature in before and signature in after, signature
    assert 'theme-a' not in after and 'hero-a.webp' not in after
    assert before.count('class="ep-tile ')==after.count('class="ep-tile ')==5
    assert capsule_titles(before)==capsule_titles(after)
    count=0
    for path in sorted(root.rglob('*.html')):
        rel=path.relative_to(root).as_posix();a=read('projet-b/'+rel).decode();b=path.read_text()
        assert re.search(r'<body class="([^"]+)"',a).group(1)==re.search(r'<body class="([^"]+)"',b).group(1),rel
        assert sections(a)==sections(b),rel
        count+=1
    assert count==13
    for f in ('hero-b.webp','avant-support.webp','apres-support.webp','site.css','finition-prestations.css','accompagnement.css','accompagnement.js'):
        old=read('assets/'+f);new=(root/'assets'/f).read_bytes()
        if f.endswith(('.css','.js')):old,new=old.rstrip(),new.rstrip()
        assert hashlib.sha256(old).digest()==hashlib.sha256(new).digest(),f
    print('PASS: approved Version A -> projet-b; 13 original themes and section orders; original night hero, before/after pictures, 5 capsule titles, core CSS and support JS unchanged.')
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Build a standalone, non-indexable, simulation-only review copy of approved Prestige A (projet-b).
Does not deploy, remove noindex or enable real data collection."""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    'ep-fonts.css', 'inter-OFL.txt', 'playfair-display-OFL.txt',
    'inter-400-normal.woff', 'inter-700-normal.woff', 'inter-400-italic.woff', 'inter-700-italic.woff',
    'playfair-display-400-normal.woff', 'playfair-display-700-normal.woff',
    'playfair-display-400-italic.woff', 'playfair-display-700-italic.woff',
    'site.css', 'site.js', 'ep-favicon.svg', 'finalisation-v63.css', 'finition-prestations.css',
    'hero-b.webp', 'avant-support.webp', 'apres-support.webp', 'accompagnement.css', 'accompagnement.js', 'creation-societe.webp', 'creation-societe-v5.webp', 'visa-residence-flou.webp',
    'emirates-id-flou.webp', 'visa-familial.webp', 'assistance-bancaire.webp',
    'assistance-bancaire-v5.webp', 'expatriation-v5.webp', 'free-zone.webp', 'mainland.webp',
)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    target = parser.parse_args().destination.resolve()
    if target.exists():
        raise SystemExit('Destination exists; use a new folder to avoid overwriting files.')
    source = ROOT / 'projet-b'
    pages = sorted(source.rglob('*.html'))
    if len(pages) != 13:
        raise SystemExit(f'Expected 13 pages, found {len(pages)}.')
    homepage=(source/'index.html').read_text()
    if not all(x in homepage for x in ('theme-b', 'hero-b.webp', 'ep-support ep-reassurance', 'accompagnement.css', 'accompagnement.js')):
        raise SystemExit('Wrong source version: expected approved Prestige A / projet-b.')
    if homepage.count('class="ep-tile ')!=5 or 'hero-a.webp' in homepage:
        raise SystemExit('Missing approved five-capsule module or wrong hero.')
    for asset in FILES:
        if not (ROOT / 'assets' / asset).is_file():
            raise SystemExit(f'Missing asset: {asset}')
    output = {}
    for page in pages:
        rel = page.relative_to(source)
        html = page.read_text(encoding='utf-8')
        if 'noindex,nofollow' not in html:
            raise SystemExit(f'No preview robots meta: {rel}')
        if 'id="project-form"' in html and 'data-submit-endpoint=""' not in html:
            raise SystemExit('Live form is configured: refusing to make a simulation-only preview.')
        # Move page paths one level up; assets now sit next to index.html.
        html = re.sub(r'(?:\.\./)+assets/', '../' * (len(rel.parts)-1) + 'assets/', html)
        # CSS custom property URLs are resolved at the consuming stylesheet (assets/accompagnement.css),
        # not the relocated HTML. Preserve these stylesheet-relative carousel backgrounds.
        html = re.sub(r"(--tile-image:url\(['\"])(?:\.\./)*assets/", r"\1../assets/", html)

        html, count = re.subn(r'<div class="previewbar">.*?</div>',
            '<div class="previewbar">Version A — Prestige immersif · formulaire en simulation · visuels à titre illustratif</div>', html, count=1)
        if count != 1:
            raise SystemExit(f'Preview banner not found: {rel}')
        html = html.replace('© Emirates Partners · Prototype de présentation', '© Emirates Partners')
        output[rel] = html
    for rel, html in output.items():
        file = target / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(html, encoding='utf-8')
    (target / 'assets').mkdir()
    for name in FILES:
        shutil.copy2(ROOT / 'assets' / name, target / 'assets' / name)
    (target / 'robots.txt').write_text('# Preview only. Not a privacy or authentication barrier.\nUser-agent: *\nDisallow:\n', encoding='utf-8')
    print(f'13 pages, {len(FILES)} assets; preview generated at {target}; no deployment.')

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Local browser review: 13 pages, four viewport widths, form simulation."""
import argparse, threading, os
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('preview',type=Path)
    args=parser.parse_args()
    root=args.preview.resolve()
    pages=sorted(root.rglob('*.html'))
    assert len(pages)==13
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    failures=[]
    def check(condition,message):
        if not condition:
            failures.append(message)
            print("FAIL:",message,flush=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('EP_CHROMIUM_PATH'),args=['--no-sandbox'])
        for width in (320,390,768,1440):
            page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
            errors=[]; failed=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.on('response',lambda r: failed.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
            for path in pages:
                relative=path.relative_to(root).as_posix()
                url=base+'/'+relative
                errors.clear(); failed.clear()
                response=page.goto(url,wait_until='load')
                tag=f'{width} {relative}'
                check(response.status==200,tag+' status')
                check(page.locator('h1').count()==1,tag+' h1')
                check(page.locator('meta[name=robots]').get_attribute('content')=='noindex,nofollow',tag+' index')
                check(page.evaluate('''async()=>{await document.fonts.ready;const fonts=await Promise.all([document.fonts.load('400 16px Inter'),document.fonts.load('700 16px Inter'),document.fonts.load('400 24px "Playfair Display"'),document.fonts.load('italic 400 24px "Playfair Display"')]);return fonts.every(f=>f.length>0&&f.every(x=>x.status==='loaded'))}'''),tag+' local fonts')
                check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),tag+' overflow')
                page.evaluate("""async()=>{for(const i of document.images){i.loading='eager';try{await i.decode()}catch(e){}}}""")
                check(page.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)"),tag+' images')
                check(not errors,tag+' JS '+str(errors))
                check(not failed,tag+' requests '+str(failed))
                check(page.locator('footer a[href="mailto:emirates.partners1@gmail.com"]').count()==1,tag+' email')
            page.close()
        page=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
        page.goto(base+'/index.html')
        menu=page.locator('.menu-toggle')
        menu.click(); check(menu.get_attribute('aria-expanded')=='true','mobile menu opens')
        page.keyboard.press('Escape'); check(menu.get_attribute('aria-expanded')=='false','mobile menu closes')
        page.set_default_timeout(5000)
        page.goto(base+'/demarrer-mon-projet/index.html?services=visa-residence')
        check(page.locator('input[value="visa-residence"]').is_checked(),'preselected service')
        page.locator('[data-next]').first.click(); check(page.locator('[data-stage="1"]').is_visible(),'required fields stop step')
        page.locator('#nom').fill('Test Client')
        page.locator('#email').fill('client@example.com')
        page.locator('#telephone').fill('abc')
        page.locator('#pays').fill('France')
        page.locator('[data-next]').first.click(); check(page.locator('[data-stage="1"]').is_visible(),'invalid phone stops step')
        page.locator('#telephone').fill('+971 50 000 0000')
        page.locator('[data-next]').first.click(); check(page.locator('[data-stage="2"]').is_visible(),'step 2')
        page.locator('input[value="visa-residence"]').uncheck()
        page.locator('[data-next]').nth(1).click(); check(page.locator('[data-stage="2"]').is_visible(),'required service')
        page.locator('input[value="visa-residence"]').check()
        page.locator('[data-next]').nth(1).click(); check(page.locator('[data-stage="3"]').is_visible(),'step 3')
        check('Test Client' in page.locator('#recap-content').inner_text(),'recap')
        page.locator('[data-demo-submit]').click(); check('Simulation terminée' not in page.locator('#form-status').inner_text(),'privacy acknowledgement required')
        page.locator('input[name="confidentialite"]').check()
        posts=[]
        page.on('request',lambda r: posts.append(r.url) if r.method=='POST' else None)
        page.locator('[data-demo-submit]').click()
        check('Simulation terminée' in page.locator('#form-status').inner_text(),'simulation confirmation')
        check(not posts,'no outgoing POST')
        browser.close()
    server.shutdown()
    if failures:
        raise SystemExit('\n'.join(failures))
    print('PASS: 52 page/viewport cases (13 × 4), mobile menu, phone validation, required fields, services, recap, privacy and simulation without POST.')
if __name__=='__main__': run()

#!/usr/bin/env python3
"""Render original and candidate homepages on actual Chromium for visual comparison."""
import argparse, base64, threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def serve(root):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server,f'http://127.0.0.1:{server.server_port}'
def main():
    p=argparse.ArgumentParser();p.add_argument('preview',type=Path);p.add_argument('baseline',type=Path);a=p.parse_args()
    baseline,burl=serve(a.baseline);preview,purl=serve(a.preview)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--no-sandbox'])
        for width,height in [(390,844),(1440,900)]:
            for tag,url in [('original',burl+'/projet-b/index.html'),('final',purl+'/index.html')]:
                page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=.65,reduced_motion='reduce')
                page.goto(url,wait_until='load')
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(250)
                for section in ('hero','support'):
                    if section=='support':
                        page.locator('.ep-support').evaluate("el=>el.scrollIntoView({block:'start',behavior:'instant'})")
                        page.wait_for_timeout(200)
                    data=page.screenshot(type='jpeg',quality=56,animations='disabled')
                    encoded=base64.b64encode(data).decode();name=f'{tag}-{width}-{section}'
                    # Small audit thumbnails of the already-public preview source, not a deployment.
                    for i in range(0,len(encoded),3500):print(f'EP_IMAGE|{name}|{i//3500}|{encoded[i:i+3500]}',flush=True)
                page.close()
        browser.close()
    baseline.shutdown();preview.shutdown()
    print('PASS: original and candidate rendered at 390 and 1440 pixels, hero and support.')
if __name__=='__main__':main()

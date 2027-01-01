"""Verify only catalog ID display and lookup (not model/animation behavior)."""
import json
import os
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright
cat=json.loads(Path('dist/catalog.json').read_text())
target=next(m for m in cat['models'] if m['category']=='facilities')
n=target['numericId']
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='dist'))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
    page=browser.new_page(viewport={'width':1360,'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    # Avoid loading asset geometry; exercise only catalog metadata and navigation.
    page.route('**/*.glb',lambda route: route.abort())
    page.goto(base+'#library')
    page.locator('.modelIdBadge').first.wait_for(timeout=20000)
    assert page.locator('#cards .modelIdBadge').count()==len(cat['models'])
    actual=page.locator('#cards .modelIdBadge').all_text_contents()
    assert set(actual)=={f"ID #{m['numericId']}" for m in cat['models']}
    page.locator('#find').fill(str(n))
    assert page.locator('#cards .modelIdBadge').all_text_contents()==[f"ID #{n}"]
    page.locator('#find').fill(str(n).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')))
    assert page.locator('#cards .modelIdBadge').count()==1
    page.locator('#search').click()
    page.locator('#query').fill('#'+str(n))
    assert page.locator('#results a').count()==1
    assert f"ID #{n}" in page.locator('#results a').inner_text()
    page.locator('#results a').click()
    page.locator('h1 .modelIdBadge').wait_for(timeout=10000)
    assert page.locator('h1 .modelIdBadge').inner_text()==f"ID #{n}"
    page.goto(base+f'#asset/{n}')
    page.locator('h1 .modelIdBadge').wait_for()
    assert page.locator('h1 .modelIdBadge').inner_text()==f"ID #{n}"
    assert page.locator('h1').inner_text().startswith(target['name'])
    assert not errors, errors
    print(f"UI verified: all {len(cat['models'])} badges, exact Latin/Persian search, global lookup, asset URL.")
    # Preview screenshot in a civilian/scenic category, allow its art to render.
    page.unroute('**/*.glb')
    page.goto(base+'#models/facilities')
    page.locator('#cards .modelIdBadge').first.wait_for()
    page.wait_for_timeout(2500)
    page.screenshot(path=os.environ.get('ID_PREVIEW','../AtlasForge-ID-preview.png'))
    browser.close()

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None)
        page=browser.new_page(viewport={'width':390,'height':844}); errors=[]
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.goto('http://127.0.0.1:'+str(server.server_port))
        expect(page.locator('#rows li').first).to_be_visible(timeout=20000)
        home=page.url
        examples=page.locator('.finds a')
        assert examples.count()==3
        for i in range(examples.count()):
            examples.nth(i).click()
            expect(page.locator('#rows details[open] tbody tr').first).to_be_visible(timeout=20000)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.goto(home)
            expect(page.locator('#rows li').first).to_be_visible(timeout=20000)
        page.locator('#query').fill('zzzz-nonexistent-example')
        page.get_by_role('button',name='Search',exact=True).click()
        expect(page.locator('#status')).to_contain_text('No matches')
        page.get_by_role('button',name='Clear',exact=True).click()
        expect(page.locator('#rows li').first).to_be_visible()
        if page.locator('#rows details').count():
            page.locator('#rows summary').first.click()
            expect(page.locator('#rows details table tbody tr').first).to_be_visible()
        page.locator('#group').select_option('Ontario 2025')
        page.locator('#query').fill('Ajax')
        page.get_by_role('button', name='Search', exact=True).click()
        expect(page.locator('#rows li')).to_have_count(1)
        expect(page.locator('#rows li')).to_contain_text('ROBERT CERJANEC')
        assert not page.locator('#rows .district-actions').count()
        page.locator('#rows summary').click()
        expect(page.locator('#rows details table tbody tr')).to_have_count(6)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        (ROOT/'browser-checks').mkdir(exist_ok=True)
        page.screenshot(path=str(ROOT/'browser-checks/mobile.png'))
        page.goto(home)
        page.locator('a[href="./boundaries/"]').click()
        expect(page.locator('#place')).to_contain_text('Cloverdale')
        page.fill('#q', 'Halifax')
        expect(page.locator('#place')).to_contain_text('Halifax')
        page.select_option('#riding','12006')
        page.reload()
        expect(page.locator('#riding')).to_have_value('12006')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.select_option('#lead','different')
        expect(page.locator('#count')).to_contain_text('58 matching')
        page.goto(home+'boundaries/?id=99999')
        expect(page.locator('#count')).to_contain_text('Unknown')
        expect(page.locator('#display')).to_be_hidden()
        page.fill('#q','Halifax')
        expect(page.locator('#place')).to_contain_text('Halifax')
        page.goto(home+'boundaries/?id=24073')
        expect(page.locator('.district-actions')).to_contain_text('annulled')
        page.goto(home+'?group=Federal+2025&q=fed-2025-12006#rows')
        expect(page.locator('#rows li')).to_have_count(1)
        expect(page.locator('#rows .district-actions a[href$="/voterecord/#district=12006&session=45-1"]')).to_be_visible()
        expect(page.locator('#rows .district-actions a[href$="/civiclookup/#riding=12006"]')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        browser.close()
finally:server.shutdown()

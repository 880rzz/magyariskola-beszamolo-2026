"""Responsive visual and functional smoke test for the fixed navigation redesign."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
opts = {'args': ['--no-sandbox', '--disable-dev-shm-usage']}
if os.getenv('CHROMIUM_PATH'): opts['executable_path'] = os.environ['CHROMIUM_PATH']
with sync_playwright() as pw:
    browser = pw.chromium.launch(**opts)
    for width,height in [(320,568),(360,800),(390,844),(430,932),(768,1024),(844,390),(1024,768),(1440,900),(1920,1080),(2560,1440),(3840,2160)]:
        p = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
        p.route('https://**', lambda route: route.abort())
        errors=[]; p.on('pageerror', lambda e: errors.append(str(e)))
        p.goto(url, wait_until='domcontentloaded')
        p.wait_for_function("document.querySelector('.brand img').complete && document.querySelector('.brand img').naturalWidth===512")
        assert p.locator('.numbers a').count()==6 and p.locator('.press-entry').count()==35
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        head=p.locator('header.mast'); foot=p.locator('footer')
        assert head.evaluate("el=>getComputedStyle(el).position==='fixed'") and foot.evaluate("el=>getComputedStyle(el).position==='fixed'")
        hb=head.bounding_box(); fb=foot.bounding_box()
        assert round(hb['y'])==0 and round(fb['y']+fb['height'])==height
        menu=p.locator('#contents'); toggle=p.locator('#menuButton')
        toggle.click(); assert menu.is_visible() and toggle.get_attribute('aria-expanded')=='true'
        menu.locator("a[href='#rendezvenyek-2026']").click(); assert menu.is_hidden() and p.evaluate('location.hash')=='#rendezvenyek-2026'
        p.wait_for_timeout(120)
        loc=p.locator('#rendezvenyek-2026').bounding_box(); assert loc['y']>=hb['height']-1, (width,loc)
        p.locator('#find').click(); assert menu.is_visible() and p.locator('#query').evaluate('el=>el===document.activeElement')
        p.locator('#query').fill('rumini'); assert p.locator('#results a').count()>0
        p.locator('#results a').first.click(); assert menu.is_hidden() and p.evaluate('!!document.getElementById(location.hash.slice(1))')
        p.locator('#find').click(); p.locator('#query').fill('zzzz12345'); assert 'Nincs találat' in p.locator('#hits').inner_text(); p.keyboard.press('Escape')
        p.locator('#menuButton').click(); menu.locator("a[href='#foglalkozasok-2026']").click()
        detail=p.locator('#foglalkozasok-2026 details').first; detail.locator('summary').click(); assert detail.get_attribute('open') is not None
        detail.locator('summary').click(); assert detail.get_attribute('open') is None
        support=p.locator('a.school-support'); launcher=p.locator('#orbitaLauncher'); modal=p.locator('#orbitaIntro')
        assert support.count()==1 and support.is_visible() and support.get_attribute('href')=='https://www.magyariskola.at/donate' and support.get_attribute('rel')=='noreferrer'
        for control in (support,launcher,toggle):
            r=control.bounding_box(); assert r['height']>=44 and r['x']>=-1 and r['x']+r['width']<=width+1 and r['y']>=-1 and r['y']+r['height']<=height+1, (width, control,r)
        assert launcher.bounding_box()['x'] > support.bounding_box()['x']
        launcher.click(); assert modal.is_visible() and p.locator('#orbitaIntroClose').evaluate('el=>el===document.activeElement')
        r=modal.bounding_box(); assert r['x']>=0 and r['x']+r['width']<=width+1 and r['y']>=0 and r['y']+r['height']<=height+1
        assert p.locator('#orbitaAppLink').get_attribute('href')=='https://orbita.magyariskola.at/'
        p.keyboard.press('Escape'); assert modal.is_hidden() and launcher.evaluate('el=>el===document.activeElement')
        launcher.click(); p.route('https://orbita.magyariskola.at/',lambda r:r.fulfill(status=200,body='ORBITA test destination'))
        p.locator('#orbitaAppLink').click(); assert p.url=='https://orbita.magyariskola.at/'; p.go_back(wait_until='domcontentloaded')
        support=p.locator('a.school-support'); support.focus(); assert support.evaluate('el=>el===document.activeElement')
        p.route('https://www.magyariskola.at/donate',lambda r:r.fulfill(status=200,body='Donation test destination'))
        support.click(); assert p.url=='https://www.magyariskola.at/donate'; p.go_back(wait_until='domcontentloaded')
        assert not errors, (width, errors)
        p.evaluate('window.scrollTo(0,0)')
        if width in (390,1440): p.screenshot(path=f'/tmp/bmi-redesign-{width}.png')
        p.close(); print(f'{width}×{height}: fixed bars, source disclosures, search, launcher, donation navigation and no errors')
    p=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    p.goto(url,wait_until='domcontentloaded'); motion=p.locator('#motion'); assert motion.is_visible()
    assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationName')=='wheel'
    motion.click(); assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationPlayState')=='paused'
    motion.click(); assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationPlayState')=='running'
    p.close(); browser.close(); print('Vienna SVG animation pause/resume verified; reduced-motion mode also exercised.')

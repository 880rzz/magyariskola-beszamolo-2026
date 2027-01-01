"""Responsive functional smoke test for the original report with compact navigation."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
url=(Path(__file__).resolve().parents[1]/'index.html').as_uri()
opts={'args':['--no-sandbox','--disable-dev-shm-usage']}
if os.getenv('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
with sync_playwright() as pw:
    browser=pw.chromium.launch(**opts)
    for width,height in [(320,568),(360,800),(390,844),(430,932),(768,1024),(844,390),(1024,768),(1440,900),(1920,1080),(2560,1440),(3840,2160)]:
        p=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        p.route('https://**',lambda route:route.abort());errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,wait_until='domcontentloaded')
        p.wait_for_function("document.querySelector('.hero-logo').naturalWidth===512")
        assert p.locator('.report-stat').count()==4 and p.locator('.press-entry').count()==34
        intro=p.locator('.hero .cover-intro26');assert intro.is_visible()
        assert intro.locator('p').count()==4 and intro.locator('p').first.inner_text()=='Sziasztok!'
        assert 'meglep, mennyi minden történt' in intro.inner_text()
        assert intro.evaluate("el=>el.scrollWidth<=el.clientWidth+1"),width
        cta=intro.locator('a.cover-cta26');assert cta.get_attribute('href')=='#calendar2026'
        assert cta.bounding_box()['height']>=44
        cta.focus();p.keyboard.press('Enter');assert p.evaluate('location.hash')=='#calendar2026'
        p.evaluate('history.replaceState(null,"",location.pathname);window.scrollTo(0,0)')
        assert p.locator('#ferris26 .cabin26').count()==16
        assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationName')=='none'
        assert p.locator('.cabin26').first.evaluate('el=>getComputedStyle(el).animationName')=='none'
        assert p.locator('#motion26').is_hidden()
        links=p.locator('a.report-stat-link');assert links.count()==4
        assert links.evaluate_all('els=>els.map(e=>e.getAttribute("href"))')==['#rendezvenyek-2026','https://www.magyariskola.at/multbeli-esemenyek','https://programvalaszto.magyariskola.at/','https://tanarok.magyariskola.at/']
        assert p.locator('.stat-arrow26').count()==4
        assert p.locator('details.report-method').count()==0
        # All marked short titles fit their single line, including 320px and landscape, without clipping.
        for selector in ['.jubilee-name26','footer .fbrand','.jubilee-wiki','.stat-label26','.report-nav a','.bottom26 a','.bottom26 button']:
            for label in p.locator(selector).all():
                assert label.evaluate("el=>getComputedStyle(el).whiteSpace==='nowrap' && el.scrollWidth<=el.clientWidth+1"),(width,selector,label.inner_text())
        assert p.locator('.jubilee-name26').bounding_box()['x']+p.locator('.jubilee-name26').bounding_box()['width']<=p.locator('#orbitaLauncher').bounding_box()['x']+1,width
        assert p.locator('.report-stat').first.locator('.stat-arrow26').count()==1
        for card in links.all():
            assert card.bounding_box()['height']>=44 and card.bounding_box()['width']>=44
            card.focus();assert card.evaluate('el=>el===document.activeElement')
        p.locator('a.report-stat-link[href="#rendezvenyek-2026"] .stat-arrow26').click();p.wait_for_function("document.querySelector('#fold-rendezvenyek-2026').open");assert p.evaluate('location.hash')=='#rendezvenyek-2026'
        p.locator('#fold-rendezvenyek-2026 > summary').click();p.evaluate('window.scrollTo(0,0)')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        mast=p.locator('.mast-shell26');bar=p.locator('.bottom26');hb=mast.bounding_box();fb=bar.bounding_box()
        assert mast.evaluate("el=>getComputedStyle(el).position==='fixed'") and bar.evaluate("el=>getComputedStyle(el).position==='fixed'")
        assert round(hb['y'])==0 and round(fb['y']+fb['height'])==height
        assert p.locator('.chapter26[open]').count()==0
        for chapter in p.locator('.chapter26').all():
            chapter.locator(':scope > summary').click();assert chapter.get_attribute('open') is not None
            chapter.locator(':scope > summary').click();assert chapter.get_attribute('open') is None
        p.locator('.bottom26 a[href="#foglalkozasok-2026"]').click();prog=p.locator('#fold-foglalkozasok-2026');p.wait_for_function("document.querySelector('#fold-foglalkozasok-2026').open")
        p.wait_for_timeout(120);r=prog.locator(':scope > summary').bounding_box();assert r['y']>=hb['height']-1,(width,r,hb)
        detail=prog.locator('.year-details').first;detail.locator('summary').click();assert detail.get_attribute('open') is not None and detail.locator('li').count()>0
        detail.locator('summary').click();assert detail.get_attribute('open') is None
        p.locator('a[href="#sajto-2026"]').click();press=p.locator('#fold-sajto-2026');p.wait_for_function("document.querySelector('#fold-sajto-2026').open")
        quarter=press.locator('.press-quarter26').first;quarter.locator('summary').click();assert quarter.get_attribute('open') is not None
        linked=quarter.locator('a[href^="#program-"]').first;target=linked.get_attribute('href');linked.click();p.locator(target).wait_for(state='visible');assert p.evaluate('location.hash')==target
        find=p.locator('#find26');find.click();assert p.locator('#search26').is_visible() and p.locator('#query26').evaluate('el=>el===document.activeElement')
        p.locator('#query26').fill('rumini');assert p.locator('#results26 a').count()>0
        p.locator('#results26 a').first.click();assert p.locator('#search26').is_hidden() and p.evaluate('!!document.getElementById(location.hash.slice(1))')
        find.click();p.locator('#query26').fill('zzzz12345');assert 'Nincs találat' in p.locator('#hits26').inner_text();p.keyboard.press('Escape');assert p.locator('#search26').is_hidden()
        assert p.locator('#video, video, .bottom26 a[href="#video"], #event-gimi-dramatabor, #event-targyak-titkos-elete').count()==0
        assert p.locator('.bottom26 a,.bottom26 button').count()==3
        p.locator('.bottom26 a[href="#top"]').click();p.wait_for_function('scrollY<2')
        assert p.locator('.mast-shell26 #orbitaLauncher').count()==1 and p.locator('.bottom26 #orbitaLauncher').count()==0
        support=p.locator('a.school-support');launcher=p.locator('#orbitaLauncher');modal=p.locator('#orbitaIntro')
        assert support.count()==1 and support.get_attribute('href')=='https://www.magyariskola.at/donate' and support.get_attribute('rel')=='noreferrer'
        for control in [support,launcher,*p.locator('.bottom26 a,.bottom26 button').all()]:
            r=control.bounding_box();assert r['height']>=44 and r['x']>=-1 and r['x']+r['width']<=width+1 and r['y']>=-1 and r['y']+r['height']<=height+1,(width,r)
        launcher.click();assert modal.is_visible() and p.locator('#orbitaIntroClose').evaluate('el=>el===document.activeElement')
        r=modal.bounding_box();assert r['x']>=0 and r['x']+r['width']<=width+1 and r['y']>=0 and r['y']+r['height']<=height+1
        p.keyboard.press('Escape');assert modal.is_hidden() and launcher.evaluate('el=>el===document.activeElement')
        launcher.click();p.route('https://orbita.magyariskola.at/',lambda r:r.fulfill(status=200,body='ORBITA test destination'));p.locator('#orbitaAppLink').click();p.wait_for_url('https://orbita.magyariskola.at/',wait_until='load');assert p.url=='https://orbita.magyariskola.at/';p.go_back(wait_until='domcontentloaded')
        support=p.locator('a.school-support');support.focus();assert support.evaluate('el=>el===document.activeElement');p.route('https://www.magyariskola.at/donate',lambda r:r.fulfill(status=200,body='Donation test destination'));support.click();p.wait_for_url('https://www.magyariskola.at/donate',wait_until='load');assert p.url=='https://www.magyariskola.at/donate';p.go_back(wait_until='domcontentloaded')
        assert not errors,(width,errors)
        p.evaluate('window.scrollTo(0,0)')
        if width in (390,1440):p.screenshot(path=f'/tmp/bmi-compact-{width}.png')
        p.close();print(f'{width}×{height}: fixed bars, all chapter collapses, crosslinks, search, top ORBITA and support',flush=True)
    for destination in ['https://www.magyariskola.at/multbeli-esemenyek','https://programvalaszto.magyariskola.at/','https://tanarok.magyariskola.at/']:
        test=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
        test.route('https://**',lambda route:route.abort());test.route(destination,lambda route:route.fulfill(status=200,body='Verified test destination'));test.goto(url,wait_until='domcontentloaded')
        test.locator(f'a.report-stat-link[href="{destination}"]').focus();test.keyboard.press('Enter');test.wait_for_url(destination,wait_until='load');assert test.url==destination;test.close()
    print('All three card destinations verified by real keyboard navigation to intercepted public URLs.')
    p=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    p.goto(url,wait_until='domcontentloaded');motion=p.locator('#motion26');assert motion.is_visible()
    assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationName')=='wheelCycle26'
    assert p.locator('.cabin26').first.evaluate('el=>getComputedStyle(el).animationName')=='cabinCycle26'
    assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationDuration')=='32s'
    matrix="el=>{const m=el.getCTM();return [m.a,m.b,m.c,m.d,m.e,m.f]}"
    before=p.locator('.ride').evaluate(matrix);p.wait_for_timeout(650);after=p.locator('.ride').evaluate(matrix)
    assert abs(before[1]-after[1])+abs(before[0]-after[0])>.02, 'Wheel must actually rotate over time'
    assert before[4:]==after[4:], 'The hub must not drift'
    motion.click();assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationPlayState')=='paused'
    assert p.locator('.cabin26').first.evaluate('el=>getComputedStyle(el).animationPlayState')=='paused'
    motion.click();assert p.locator('.ride').evaluate('el=>getComputedStyle(el).animationPlayState')=='running'
    assert p.locator('.cabin26').first.evaluate('el=>getComputedStyle(el).animationPlayState')=='running'
    seek="""t=>{const es=[document.querySelector('.ride'),...document.querySelectorAll('.cabin26')];for(const e of es){const a=e.getAnimations()[0];a.pause();a.currentTime=t}const m=e=>{const x=e.getCTM();return [x.a,x.b,x.c,x.d,x.e,x.f]};return {ride:m(es[0]),cabins:es.slice(1).map(m),support:m(document.querySelector('.ferris-support26'))}}"""
    f0=p.evaluate(seek,0);f1=p.evaluate(seek,3100);f2=p.evaluate(seek,8000)
    for frame in [f1,f2]:
        assert frame['ride'][4:]==f0['ride'][4:]
        assert frame['support']==f0['support']
        assert len(frame['cabins'])==16
        for i,c in enumerate(frame['cabins']):
            assert abs(c[1])<1e-6 and abs(c[2])<1e-6, 'Cabin orientation stays upright'
            assert c[0]>0 and c[3]>0
            assert abs(c[4]-f0['cabins'][i][4])+abs(c[5]-f0['cabins'][i][5])>1, 'Cabin travels around hub'
    assert f1['ride'][1]>0 and f2['ride'][1]>0,'Clockwise in SVG coordinates'
    p.close();browser.close();print('Ferris wheel moves clockwise around stationary hub; 16 cabins remain upright, static support fixed, motion pause/resume and reduced motion verified.')

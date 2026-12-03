"""Browser regression tests. Requires Python Playwright and Chromium.
Usage: python test_game.py (set CHROMIUM_PATH if needed).
"""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright

URL = Path(__file__).with_name('index.html').resolve().as_uri()
checks=[]
def check(name, condition):
    assert condition, name
    checks.append(name)
    print('PASS:', name, flush=True)
with sync_playwright() as p:
    executable=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium')
    browser=p.chromium.launch(executable_path=executable, args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':900})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    html=Path(__file__).with_name('index.html').read_text()
    # Sandboxed browser disallows navigation. Exercise DOM in about:blank with a storage stub.
    def load(saved=None):
        import json
        bootstrap='<script>Math.random=()=>0.25; const store='+json.dumps(saved or {})+'; Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v}},configurable:true});</script>'
        page.set_content(html.replace('<script>',bootstrap+'<script>',1))
    load()
    page.clock.install()
    page.locator('#player').fill('Arena Tester')
    check('Initial UI',page.locator('#mode-title').inner_text()=='Reflex Challenge')
    page.locator('#start').click();page.locator('#signal').click()
    check('Reflex false start', 'False start' in page.locator('#status').inner_text() and page.locator('#score').inner_text()=='0')
    page.clock.run_for(700)
    for r in range(2,6):
        page.clock.run_for(1100)
        assert page.locator('#signal').inner_text().startswith('GO!'), f'Round {r}'
        page.clock.run_for(100);page.locator('#signal').press('Enter');page.clock.run_for(700)
    check('Reflex five rounds and keyboard input', 'Challenge complete' in page.locator('#arena').inner_text() and int(page.locator('#score').inner_text())>0)
    check('Reflex leaderboard saved','Arena Tester' in page.locator('#leader').inner_text())
    page.locator('#start').click();page.clock.run_for(1100);page.clock.run_for(3000)
    check('Reflex timeout','Too slow' in page.locator('#status').inner_text())
    page.locator('[data-mode=memory]').click();page.clock.run_for(2000)
    check('Mode switch cancels stale timers',page.locator('#arena').inner_text().startswith('Enter the arena'))
    page.locator('#start').click()
    for r in range(1,5):
        page.clock.run_for(350+(r+2)*650)
        assert page.locator('[data-tile="1"]').is_enabled()
        for i in range(r+2):page.keyboard.press('2')
        page.clock.run_for(900)
    check('Memory four sequences and exact score',page.locator('#score').inner_text()=='2600' and 'Challenge complete' in page.locator('#arena').inner_text())
    page.locator('#start').click();page.clock.run_for(2300);page.locator('[data-tile="0"]').click()
    check('Memory incorrect tile', 'Incorrect tile' in page.locator('#status').inner_text())
    page.locator('#reset').click();page.clock.run_for(16000)
    check('Reset cancels pending memory callbacks',page.locator('#score').inner_text()=='0' and page.locator('#arena').inner_text().startswith('Enter the arena'))
    page.locator('[data-mode=precision]').click();page.locator('#start').click()
    page.locator('.target').click();page.locator('.target').click();page.locator('#arena').click(position={'x':3,'y':3})
    check('Precision hits and miss scoring',page.locator('#score').inner_text()=='150' and page.locator('#detail').inner_text()=='67%')
    page.clock.run_for(20000)
    check('Precision timer completes and records score','Challenge complete' in page.locator('#arena').inner_text() and '150' in page.locator('#leader').inner_text())
    saved=page.evaluate('({...store})'); page2=browser.new_page(viewport={'width':1280,'height':900}); page=page2; page.on('pageerror',lambda e:errors.append(str(e))); load(saved); page.locator('#board-mode').select_option('memory')
    check('Leaderboard serialization and restoration (storage stub)','2600' in page.locator('#leader').inner_text())
    page.locator('#board-mode').select_option('precision');check('Mode-specific leaderboard','150' in page.locator('#leader').inner_text())
    page.on('dialog',lambda d:d.accept());page.locator('#clear').click();check('Clear leaderboard','No scores yet' in page.locator('#leader').inner_text())
    page.screenshot(path=str(Path(__file__).with_name('preview.png')),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('[data-mode=precision]').click();page.locator('#start').click();page.locator('.target').click()
    check('Mobile layout and target interaction',page.evaluate('document.documentElement.scrollWidth <= innerWidth') and int(page.locator('#score').inner_text())>=100)
    page.locator('#reset').click();check('No browser JavaScript errors',not errors)
    browser.close()
print(f'{len(checks)}/{len(checks)} checks passed.')

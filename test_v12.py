"""Regression checks for v1.2. Run with Python Playwright and Chromium."""
from pathlib import Path
import csv, json, os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
html=(ROOT/'index.html').read_text()
passed=0
def check(name, condition):
    global passed
    assert condition, name
    passed+=1
    print('PASS:',name,flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':320,'height':720},accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    records=[{'mode':'tournament','name':'=1+1','score':1000,'time':1700000000000},{'mode':'tournament','name':'A,"B"','score':2000,'time':1700000001000},{'mode':'reflex','name':'Other','score':4000,'time':1700000001000},{'mode':'tournament','name':'Invalid time','score':10,'time':9e15}]
    store={'reflex-arena-v1':json.dumps(records)}
    bootstrap='<script>Math.random=()=>0.25; const store='+json.dumps(store)+'; Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v}},configurable:true});</script>'
    page.set_content(html.replace('<script>',bootstrap+'<script>',1))
    page.clock.install()
    check('320px viewport has no horizontal overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    check('Invalid date rejected on load',page.evaluate('records.length')==3)
    with page.expect_download() as d:
        page.locator('#export-json').click()
    download=d.value
    check('JSON download filename',download.suggested_filename=='reflex-arena-tournament.json')
    data=json.loads(download.path().read_text())
    check('JSON only tournament rows sorted by score',[(r['name'],r['score']) for r in data]==[('A,"B"',2000),('=1+1',1000)])
    check('JSON dates ISO UTC',data[0]['time']=='2023-11-14T22:13:21.000Z')
    with page.expect_download() as d:
        page.locator('#export-csv').click()
    download=d.value
    check('CSV download filename',download.suggested_filename=='reflex-arena-tournament.csv')
    with download.path().open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    check('CSV commas and quotes escaped',rows[0]['name']=='A,"B"')
    check('CSV spreadsheet formula neutralized',rows[1]['name']=="'=1+1")
    page.locator('#practice').check()
    page.locator('#start').click()
    check('Practice selection locked during run',page.locator('#practice').is_disabled())
    for _ in range(5):
        page.locator('#signal').click();page.clock.run_for(700)
    check('Practice completion does not add leaderboard row',page.evaluate('records.length')==3 and 'score not saved' in page.locator('#status').inner_text())
    check('Practice selection unlocked after completion',page.locator('#practice').is_enabled())
    page.locator('[data-mode=memory]').click();page.locator('#start').click()
    for r in range(1,5):
        page.clock.run_for(350+(r+2)*650)
        for _ in range(r+2):page.keyboard.press('2')
        page.clock.run_for(900)
    check('Memory practice does not save',page.evaluate('records.length')==3 and 'score not saved' in page.locator('#status').inner_text())
    page.locator('[data-mode=precision]').click();page.locator('#start').click();page.locator('.target').click();page.clock.run_for(20000)
    check('Precision practice does not save',page.evaluate('records.length')==3 and 'score not saved' in page.locator('#status').inner_text())
    page.locator('[data-mode=tournament]').click()
    check('Tournament cannot enter practice',page.locator('#practice').is_disabled() and not page.locator('#practice').is_checked())
    page.locator('[data-mode=reflex]').click();page.locator('#start').click()
    for _ in range(5):
        page.locator('#signal').click();page.clock.run_for(700)
    check('Ranked play still records score',page.evaluate('records.length')==4)
    page.on('dialog',lambda d:d.accept());page.locator('#clear').click();page.locator('#export-json').click()
    check('Empty export handled without download', 'No completed' in page.locator('#export-note').inner_text())
    check('No JavaScript errors',not errors)
    browser.close()
print(f'{passed}/{passed} v1.2 checks passed.')

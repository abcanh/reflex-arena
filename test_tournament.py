"""Chromium tournament regression checks, deterministic random/clock and storage stub."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
html=(ROOT/'index.html').read_text()
checks=[]
def check(name, ok):
    assert ok, name
    checks.append(name)
    print('PASS:',name,flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':900})
    errors=[]
    def load(saved=None):
        page.on('pageerror',lambda e:errors.append(str(e)))
        bootstrap='<script>Math.random=()=>0.25; const store='+json.dumps(saved or {})+'; Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v}},configurable:true});</script>'
        page.set_content(html.replace('<script>',bootstrap+'<script>',1))
        page.clock.install()
    load()
    def start_tournament():
        page.locator('[data-mode=tournament]').click()
        page.locator('#player').fill('Tournament Tester')
        page.locator('#start').click()
    def complete_reflex():
        for _ in range(5):
            page.clock.run_for(1100)
            page.clock.run_for(100)
            page.locator('#signal').press('Enter')
            page.clock.run_for(700)
    def complete_memory():
        for r in range(1,5):
            page.clock.run_for(350+(r+2)*650)
            for _ in range(r+2): page.keyboard.press('2')
            page.clock.run_for(900)
    start_tournament()
    check('Tournament stage 1, player locked', 'Stage 1/3' in page.locator('#mode-title').inner_text() and page.locator('#player').is_disabled())
    check('Normalization floors and caps',page.evaluate("normalizeStage('reflex',5000)===1000 && normalizeStage('memory',2600)===1000 && normalizeStage('precision',9999)===1000 && normalizeStage('precision',-50)===0"))
    complete_reflex()
    first=int(page.evaluate('tournament.scores[0]'))
    check('Reflex stage transitions without submission',0<first<=1000 and page.locator('#start').inner_text()=='Start stage 2' and page.evaluate('records.length')==0)
    page.clock.run_for(30000)
    check('Between-stage wait does not run stale timers',page.locator('#start').inner_text()=='Start stage 2' and page.evaluate('tournament.scores.length')==1)
    page.locator('#start').click()
    complete_memory()
    check('Memory stage awards exact 1000 points',page.evaluate('tournament.scores[1]')==1000 and page.locator('#start').inner_text()=='Start stage 3')
    page.locator('#start').click()
    for _ in range(10):page.locator('.target').click()
    page.clock.run_for(20000)
    total=first+1000+500
    check('Precision stage adds 500 normalized points',page.evaluate('tournament.scores[2]')==500)
    check('Tournament total and final display',page.locator('#score').inner_text()==str(total) and 'Tournament complete' in page.locator('#arena').inner_text())
    check('Only aggregate tournament score recorded',page.evaluate('records.length===1 && records[0].mode==="tournament"') and str(total) in page.locator('#leader').inner_text())
    check('Tournament completion unlocks player field',page.locator('#player').is_enabled())
    page.screenshot(path=str(ROOT/'tournament-preview.png'),full_page=True)
    saved=page.evaluate('({...store})')
    page.locator('#start').click()
    check('Play again resets stage totals',page.evaluate('tournament.index===0 && tournament.scores.length===0') and 'Total: 0 / 3000' in page.locator('#tournament-total').inner_text())
    page.locator('#reset').click();page.clock.run_for(30000)
    check('Reset cancels tournament without saving partial score',page.evaluate('tournament===null && records.length===1') and page.locator('#player').is_enabled())
    page.locator('#start').click();page.locator('[data-mode=memory]').click();page.clock.run_for(30000)
    check('Mode switch cancels tournament and stale callbacks',page.evaluate('tournament===null && records.length===1') and page.locator('#tournament').is_hidden() and page.locator('#mode-title').inner_text()=='Memory Challenge')
    page2=browser.new_page(viewport={'width':390,'height':844});page=page2;load(saved)
    page.locator('[data-mode=tournament]').click()
    check('Tournament leaderboard restores from storage stub',str(total) in page.locator('#leader').inner_text())
    check('Mobile tournament layout fits viewport',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    check('No JavaScript errors',not errors)
    browser.close()
print(f'{len(checks)}/{len(checks)} tournament checks passed.')

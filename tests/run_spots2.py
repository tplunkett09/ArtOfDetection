import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_spots2.js').read()
async def trial(p, url):
    if True:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/paper.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto(url)
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(2):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 3.4): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        print('status:', await pg.inner_text('#status'), '| button:', await pg.inner_text('#manual'))
        print('candidates:', await pg.evaluate("candidates.map(c => c.cls === 'spot' ? 'spot(' + c.label + ')' : c.cls)"))
        await pg.click('#manual'); await pg.wait_for_selector('#goCase')
        print('hidden:', await pg.evaluate("Object.entries(state.cast).map(([k,v]) => k + ' -> ' + (v.cls === 'spot' ? 'spot ' + v.label : v.cls) + ' @area' + (v.area+1))"))
        await pg.click('#goCase')
        print('landmarks in stand area:', await pg.evaluate("state.areas[state.cast.stand.area].lm.length"), '| whole-view ones:', await pg.evaluate("state.areas[state.cast.stand.area].lm.filter(l=>l.s).length"))
        pid='stand'
        await pg.evaluate(f"window.__mode='hunt'; state.step = CASE.steps.findIndex(s => s.prop === '{pid}'); save(); startStep();")
        found=None
        for k in range(40):
            await pg.wait_for_timeout(250)
            if await pg.evaluate(f'document.getElementById("prop-{pid}").classList.contains("on") || state.step !== CASE.steps.findIndex(s => s.prop === "{pid}")'): found=(k+1)*.25; break
        held=0
        if found:
            await pg.evaluate("if(typeof closeSheet==='function') closeSheet()")
            for k in range(32):
                await pg.wait_for_timeout(250); held += await pg.evaluate('flow.stand.on ? 1 : 0')
        print(f'stand found after {found}s | stayed locked {held}/32 checks over 8s | last event: {await pg.evaluate("(typeof devView!==\"undefined\"?devView:dbg).events.slice(0,3).join(\" / \")")}')
        print('errors', errs); await b.close()
async def main():
    async with async_playwright() as p:
        for name, url in [('BEFORE', 'http://localhost:8766/index.html'), ('AFTER', 'http://localhost:8765/index.html')]:
            print('==', name); await trial(p, url)
asyncio.run(main())

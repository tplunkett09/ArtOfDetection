import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_nocup.js').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/paper.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/@mediapipe/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto('http://localhost:8765/index.html')
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(2):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 3.4): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        print('status:', await pg.inner_text('#status'))
        print('button:', await pg.inner_text('#manual'))
        await pg.click('#manual'); await pg.wait_for_selector('.pointimg')
        img = (await pg.query_selector_all('.pointimg'))[0]; bb = await img.bounding_box()
        await img.scroll_into_view_if_needed(); bb = await img.bounding_box()
        await pg.mouse.click(bb['x'] + bb['width']*505/640, bb['y'] + bb['height']*258/360)
        await pg.wait_for_timeout(1500)
        print('after pointing, button:', await pg.inner_text('#manual'))
        await pg.click('#manual'); await pg.wait_for_selector('#goCase')
        print('mug hidden in:', await pg.evaluate('state.cast.mug.cls + (state.cast.mug.manual ? " (pointed out)" : "") + " · feature sets: " + (state.cast.mug.feat||[]).map(s=>s.ctx?"surroundings":"item").join(",")'))
        await pg.click('#goCase')
        await pg.evaluate("window.__mode='hunt'; state.step = CASE.steps.findIndex(s => s.prop === 'mug'); save(); startStep();")
        found=False
        while not (0.2 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 0.6): await pg.wait_for_timeout(50)
        for k in range(12):
            await pg.wait_for_timeout(300)
            if await pg.evaluate('document.getElementById("prop-mug").classList.contains("on")'): found=True; break
        print('orb:', await pg.evaluate('JSON.stringify(dbg.orb)'), '| area:', await pg.evaluate('JSON.stringify(dbg.area && {seen:dbg.area.seen,total:dbg.area.total,ok:dbg.area.ok})'))
        print('mug found during hunt:', found, '| via', await pg.evaluate('flow.mug.viaOrb ? "features" : "detector"'), '| events', await pg.evaluate('dbg.events.slice(0,3)'))
        print('errors', errs); await b.close()
asyncio.run(main())

import asyncio, sys
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_paper.js').read(); URL=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/paper.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto(URL)
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(2):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 3.5): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        await pg.click('#manual'); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
        print('mug hidden in:', await pg.evaluate('state.cast.mug.cls'))
        await pg.evaluate("state.step = CASE.steps.findIndex(s => s.prop === 'mug'); save(); startStep();")
        # hunt only while the cup is GONE (second half of each loop)
        wrong=0; right=0; n=0
        for k in range(110):
            await pg.wait_for_timeout(200)
            t=await pg.evaluate('document.getElementById("video").currentTime % 8')
            vis=await pg.evaluate('document.getElementById("prop-mug").classList.contains("on") || flow.mug.on')
            if 7.3<t<7.95: n+=1; wrong+= 1 if vis else 0
            if 0.6<t<3.6 and vis: right+=1
        print(f'mug still shown 3+ s after the cup was GONE: {wrong}/{n} checks | shown while the cup was there: {right}')
        print('errors', errs); await b.close()
asyncio.run(main())

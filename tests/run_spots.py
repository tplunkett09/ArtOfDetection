import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_spots.js').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/paper.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto('http://localhost:8765/index.html')
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(2):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 3.4): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        print('status:', await pg.inner_text('#status'), '| button:', await pg.inner_text('#manual'))
        print('candidates:', await pg.evaluate("candidates.map(c => c.cls === 'spot' ? 'spot(' + c.label + ')' : c.cls)"))
        await pg.click('#manual'); await pg.wait_for_selector('#goCase')
        print('hidden:', await pg.evaluate("Object.entries(state.cast).map(([k,v]) => k + ' -> ' + (v.cls === 'spot' ? 'spot ' + v.label : v.cls) + ' @area' + (v.area+1))"))
        await pg.click('#goCase')
        for pid in ['mug', 'stand']:
            await pg.evaluate(f"window.__mode='hunt'; state.step = CASE.steps.findIndex(s => s.prop === '{pid}'); save(); startStep();")
            while not (0.2 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 0.6): await pg.wait_for_timeout(50)
            found=False
            for k in range(12):
                await pg.wait_for_timeout(300)
                if await pg.evaluate(f'document.getElementById("prop-{pid}").classList.contains("on")'): found=True; break
            img = await pg.evaluate(f'document.querySelector("#prop-{pid} img").getAttribute("src")')
            print(f'{pid}: found {found} | showing {img} | {await pg.evaluate("devView.events[0]")}')
            if pid=='mug' and found: await pg.wait_for_timeout(600); await pg.screenshot(path='/tmp/trk/spot_found.png')
        print('errors', errs); await b.close()
asyncio.run(main())

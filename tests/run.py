import asyncio, json
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub.js').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto('http://localhost:8765/index.html')
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(3):
            await pg.wait_for_timeout(1200); await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        await pg.wait_for_timeout(600)
        await pg.click('#manual'); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
        print('cast window =', await pg.evaluate('state.cast.window.cls'))
        log=[]
        for k in range(55):
            await pg.wait_for_timeout(300)
            info = await pg.evaluate('({on:flow.window.on, n:flow.window.n, vis:document.getElementById("prop-window").classList.contains("on"), ratio:window.__ratio, why:window.__why, t:document.getElementById("video").currentTime})')
            log.append(info)
            await pg.screenshot(path=f'/tmp/trk/s{k:02d}.png')
        for k,i in enumerate(log): print(k, i)
        print('errors', errs); await b.close()
asyncio.run(main())

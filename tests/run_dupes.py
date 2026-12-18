import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub.js').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page()
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto('http://localhost:8765/index.html')
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(3):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 2.5): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        print('candidates:', await pg.evaluate('candidates.map(c=>c.cls+"@area"+(c.area+1))'))
        await pg.click('#manual'); await pg.wait_for_selector('#goCase')
        print('cast:', await pg.evaluate('Object.entries(state.cast).map(([k,v])=>k+" <- "+v.cls+"@area"+(v.area+1))'))
        await b.close()
asyncio.run(main())
